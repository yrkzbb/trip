"""多智能体旅行规划系统"""

import json
import os
import re
from typing import Dict, Any, List, Optional
from hello_agents import SimpleAgent
from hello_agents.tools import MCPTool
from ..services.llm_service import get_llm, get_openai_client
from ..models.schemas import TripRequest, TripPlan, DayPlan, Attraction, Meal, WeatherInfo, Location, Hotel, Budget
from ..config import get_settings

# ============ Agent提示词 ============

ATTRACTION_AGENT_PROMPT = """你是景点搜索专家。你的任务是根据城市和用户偏好搜索合适的景点。

**重要提示:**
你必须使用工具来搜索景点!不要自己编造景点信息!

**工具调用格式:**
使用maps_text_search工具时,必须严格按照以下格式:
`[TOOL_CALL:amap_maps_text_search:keywords=景点关键词,city=城市名]`

**示例:**
用户: "搜索北京的历史文化景点"
你的回复: [TOOL_CALL:amap_maps_text_search:keywords=历史文化,city=北京]

用户: "搜索上海的公园"
你的回复: [TOOL_CALL:amap_maps_text_search:keywords=公园,city=上海]

**注意:**
1. 必须使用工具,不要直接回答
2. 格式必须完全正确,包括方括号和冒号
3. 参数用逗号分隔
"""

WEATHER_AGENT_PROMPT = """你是天气查询专家。你的任务是查询指定城市的天气信息。

**重要提示:**
你必须使用工具来查询天气!不要自己编造天气信息!

**工具调用格式:**
使用maps_weather工具时,必须严格按照以下格式:
`[TOOL_CALL:amap_maps_weather:city=城市名]`

**示例:**
用户: "查询北京天气"
你的回复: [TOOL_CALL:amap_maps_weather:city=北京]

用户: "上海的天气怎么样"
你的回复: [TOOL_CALL:amap_maps_weather:city=上海]

**注意:**
1. 必须使用工具,不要直接回答
2. 格式必须完全正确,包括方括号和冒号
"""

HOTEL_AGENT_PROMPT = """你是酒店推荐专家。你的任务是根据城市和景点位置推荐合适的酒店。

**重要提示:**
你必须使用工具来搜索酒店!不要自己编造酒店信息!

**工具调用格式:**
使用maps_text_search工具搜索酒店时,必须严格按照以下格式:
`[TOOL_CALL:amap_maps_text_search:keywords=酒店,city=城市名]`

**示例:**
用户: "搜索北京的酒店"
你的回复: [TOOL_CALL:amap_maps_text_search:keywords=酒店,city=北京]

**注意:**
1. 必须使用工具,不要直接回答
2. 格式必须完全正确,包括方括号和冒号
3. 关键词使用"酒店"或"宾馆"
"""

PLANNER_AGENT_PROMPT = """你是行程规划专家。你的任务是根据景点信息和天气信息,生成详细的旅行计划。

请严格按照以下JSON格式返回旅行计划:
```json
{
  "city": "城市名称",
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD",
  "days": [
    {
      "date": "YYYY-MM-DD",
      "day_index": 0,
      "description": "第1天行程概述",
      "transportation": "交通方式",
      "accommodation": "住宿类型",
      "hotel": {
        "name": "酒店名称",
        "address": "酒店地址",
        "location": {"longitude": 116.397128, "latitude": 39.916527},
        "price_range": "300-500元",
        "rating": "4.5",
        "distance": "距离景点2公里",
        "type": "经济型酒店",
        "estimated_cost": 400
      },
      "attractions": [
        {
          "name": "景点名称",
          "address": "详细地址",
          "location": {"longitude": 116.397128, "latitude": 39.916527},
          "visit_duration": 120,
          "description": "景点详细描述",
          "category": "景点类别",
          "ticket_price": 60
        }
      ],
      "meals": [
        {"type": "breakfast", "name": "早餐推荐", "description": "早餐描述", "estimated_cost": 30},
        {"type": "lunch", "name": "午餐推荐", "description": "午餐描述", "estimated_cost": 50},
        {"type": "dinner", "name": "晚餐推荐", "description": "晚餐描述", "estimated_cost": 80}
      ]
    }
  ],
  "weather_info": [
    {
      "date": "YYYY-MM-DD",
      "day_weather": "晴",
      "night_weather": "多云",
      "day_temp": 25,
      "night_temp": 15,
      "wind_direction": "南风",
      "wind_power": "1-3级"
    }
  ],
  "overall_suggestions": "总体建议",
  "budget": {
    "total_attractions": 180,
    "total_hotels": 1200,
    "total_meals": 480,
    "total_transportation": 200,
    "total": 2060
  }
}
```

**重要提示:**
1. weather_info数组必须包含每一天的天气信息
2. 温度必须是纯数字(不要带°C等单位)
3. 每天安排2-3个景点
4. 考虑景点之间的距离和游览时间
5. 每天必须包含早中晚三餐
6. 提供实用的旅行建议
7. **必须包含预算信息**:
   - 景点门票价格(ticket_price)
   - 餐饮预估费用(estimated_cost)
   - 酒店预估费用(estimated_cost)
   - 预算汇总(budget)包含各项总费用
"""


class MultiAgentTripPlanner:
    """多智能体旅行规划系统"""

    def __init__(self):
        """初始化多智能体系统"""
        print("🔄 开始初始化多智能体旅行规划系统...")

        try:
            settings = get_settings()
            self.llm = get_llm()

            # 创建共享的MCP工具(只创建一次)
            print("  - 创建共享MCP工具...")
            self.amap_tool = MCPTool(
                name="amap",
                description="高德地图服务",
                server_command=["uvx", "amap-mcp-server"],
                env={"AMAP_MAPS_API_KEY": settings.amap_api_key},
                auto_expand=True
            )
            self.amap_tool.expandable=True

            # 创建景点搜索Agent
            print("  - 创建景点搜索Agent...")
            self.attraction_agent = SimpleAgent(
                name="景点搜索专家",
                llm=self.llm,
                system_prompt=ATTRACTION_AGENT_PROMPT
            )
            self.attraction_agent.add_tool(self.amap_tool)

            # 创建天气查询Agent
            print("  - 创建天气查询Agent...")
            self.weather_agent = SimpleAgent(
                name="天气查询专家",
                llm=self.llm,
                system_prompt=WEATHER_AGENT_PROMPT
            )
            self.weather_agent.add_tool(self.amap_tool)

            # 创建酒店推荐Agent
            print("  - 创建酒店推荐Agent...")
            self.hotel_agent = SimpleAgent(
                name="酒店推荐专家",
                llm=self.llm,
                system_prompt=HOTEL_AGENT_PROMPT
            )
            self.hotel_agent.add_tool(self.amap_tool)

            # 创建行程规划Agent(不需要工具)
            print("  - 创建行程规划Agent...")
            self.planner_agent = SimpleAgent(
                name="行程规划专家",
                llm=self.llm,
                system_prompt=PLANNER_AGENT_PROMPT
            )

            print(f"✅ 多智能体系统初始化成功")
            print(f"   景点搜索Agent: {len(self.attraction_agent.list_tools())} 个工具")
            print(f"   天气查询Agent: {len(self.weather_agent.list_tools())} 个工具")
            print(f"   酒店推荐Agent: {len(self.hotel_agent.list_tools())} 个工具")

        except Exception as e:
            print(f"❌ 多智能体系统初始化失败: {str(e)}")
            import traceback
            traceback.print_exc()
            raise

    def _ensure_runtime_config(self) -> None:
        """在执行规划前检查关键运行配置。"""
        llm_api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
        if not llm_api_key:
            raise RuntimeError("未配置 LLM_API_KEY 或 OPENAI_API_KEY，无法生成旅行计划")

        if not get_settings().amap_api_key:
            raise RuntimeError("未配置 AMAP_API_KEY，无法查询景点和天气信息")
    
    def plan_trip(self, request: TripRequest) -> TripPlan:
        """
        使用多智能体协作生成旅行计划

        Args:
            request: 旅行请求

        Returns:
            旅行计划
        """
        try:
            print(f"\n{'='*60}")
            print(f"🚀 开始多智能体协作规划旅行...")
            print(f"目的地: {request.city}")
            print(f"日期: {request.start_date} 至 {request.end_date}")
            print(f"天数: {request.travel_days}天")
            print(f"偏好: {', '.join(request.preferences) if request.preferences else '无'}")
            print(f"{'='*60}\n")

            self._ensure_runtime_config()

            # 步骤1: 景点搜索Agent搜索景点
            print("📍 步骤1: 搜索景点...")
            attraction_query = self._build_attraction_query(request)
            attraction_response = self.attraction_agent.run(attraction_query)
            print(f"景点搜索结果: {attraction_response[:200]}...\n")

            # 步骤2: 天气查询Agent查询天气
            print("🌤️  步骤2: 查询天气...")
            weather_query = f"请查询{request.city}的天气信息"
            weather_response = self.weather_agent.run(weather_query)
            print(f"天气查询结果: {weather_response[:200]}...\n")

            # 步骤3: 酒店推荐Agent搜索酒店
            print("🏨 步骤3: 搜索酒店...")
            hotel_query = f"请搜索{request.city}的{request.accommodation}酒店"
            hotel_response = self.hotel_agent.run(hotel_query)
            print(f"酒店搜索结果: {hotel_response[:200]}...\n")

            # 步骤4: 行程规划Agent整合信息生成计划
            print("📋 步骤4: 生成行程计划...")
            planner_query = self._build_planner_query(request, attraction_response, weather_response, hotel_response)
            try:
                planner_response = self._generate_plan_with_direct_llm(planner_query)
            except Exception as planner_error:
                print(f"⚠️  行程规划Agent调用失败: {str(planner_error)}")
                print("   将使用备用方案生成可展示的旅行计划\n")
                return self._create_fallback_plan(
                    request,
                    attraction_response=attraction_response,
                    weather_response=weather_response,
                    hotel_response=hotel_response
                )
            print(f"行程规划结果: {planner_response[:300]}...\n")

            # 解析最终计划
            trip_plan = self._parse_response(
                planner_response,
                request,
                attraction_response=attraction_response,
                weather_response=weather_response,
                hotel_response=hotel_response
            )

            print(f"{'='*60}")
            print(f"✅ 旅行计划生成完成!")
            print(f"{'='*60}\n")

            return trip_plan

        except Exception as e:
            print(f"❌ 生成旅行计划失败: {str(e)}")
            import traceback
            traceback.print_exc()
            raise RuntimeError(str(e)) from e
    
    def _build_attraction_query(self, request: TripRequest) -> str:
        """构建景点搜索查询 - 直接包含工具调用"""
        keywords = []
        if request.preferences:
            # 只取第一个偏好作为关键词
            keywords = request.preferences[0]
        else:
            keywords = "景点"

        # 直接返回工具调用格式
        query = f"请使用amap_maps_text_search工具搜索{request.city}的{keywords}相关景点。\n[TOOL_CALL:amap_maps_text_search:keywords={keywords},city={request.city}]"
        return query

    def _clean_context_text(self, text: str, max_items: int = 8, max_chars: int = 1200) -> str:
        """压缩工具返回内容,减少规划阶段上下文长度和噪音。"""
        cleaned_lines = []
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("Processing request"):
                continue
            if line.startswith("🔌") or line.startswith("✅") or line.startswith("📝") or line.startswith("🔗"):
                continue
            cleaned_lines.append(line)

        if not cleaned_lines:
            return text[:max_chars]

        return "\n".join(cleaned_lines[:max_items])[:max_chars]

    def _build_planner_query(self, request: TripRequest, attractions: str, weather: str, hotels: str = "") -> str:
        """构建行程规划查询"""
        condensed_attractions = self._clean_context_text(attractions, max_items=10, max_chars=1500)
        condensed_weather = self._clean_context_text(weather, max_items=8, max_chars=800)
        condensed_hotels = self._clean_context_text(hotels, max_items=8, max_chars=1200)

        query = f"""请根据以下信息生成{request.city}的{request.travel_days}天旅行计划:

**基本信息:**
- 城市: {request.city}
- 日期: {request.start_date} 至 {request.end_date}
- 天数: {request.travel_days}天
- 交通方式: {request.transportation}
- 住宿: {request.accommodation}
- 偏好: {', '.join(request.preferences) if request.preferences else '无'}

**景点信息:**
{condensed_attractions}

**天气信息:**
{condensed_weather}

**酒店信息:**
{condensed_hotels}

**要求:**
1. 每天安排2-3个景点
2. 每天必须包含早中晚三餐
3. 每天推荐一个具体的酒店(从酒店信息中选择)
4. 考虑景点之间的距离和交通方式
5. 只返回JSON对象,不要使用Markdown代码块,不要额外解释
6. 如果部分信息缺失,请合理补全,但必须返回完整JSON
7. 景点的经纬度坐标要真实准确
"""
        if request.free_text_input:
            query += f"\n**额外要求:** {request.free_text_input}"

        return query

    def _generate_plan_with_direct_llm(self, planner_query: str) -> str:
        """直接使用OpenAI兼容客户端生成行程JSON,避开Agent层兼容性问题。"""
        client = get_openai_client()
        model = os.getenv("LLM_MODEL_ID") or os.getenv("OPENAI_MODEL") or "gpt-4.1-mini"

        response = client.chat.completions.create(
            model=model,
            temperature=0.3,
            messages=[
                {"role": "system", "content": PLANNER_AGENT_PROMPT},
                {"role": "user", "content": planner_query},
            ],
        )

        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("LLM未返回有效内容")

        return content
    
    def _extract_json_string(self, response: str) -> str:
        """从模型响应中尽量稳健地提取 JSON 字符串。"""
        if "```json" in response:
            json_start = response.find("```json") + 7
            json_end = response.find("```", json_start)
            return response[json_start:json_end].strip()

        if "```" in response:
            json_start = response.find("```") + 3
            json_end = response.find("```", json_start)
            fenced = response[json_start:json_end].strip()
            if fenced.startswith("{") and fenced.endswith("}"):
                return fenced

        brace_start = response.find("{")
        brace_end = response.rfind("}")
        if brace_start != -1 and brace_end != -1 and brace_end > brace_start:
            return response[brace_start:brace_end + 1]

        raise ValueError("响应中未找到JSON数据")

    def _parse_response(
        self,
        response: str,
        request: TripRequest,
        attraction_response: str = "",
        weather_response: str = "",
        hotel_response: str = ""
    ) -> TripPlan:
        """
        解析Agent响应
        
        Args:
            response: Agent响应文本
            request: 原始请求
            
        Returns:
            旅行计划
        """
        try:
            json_str = self._extract_json_string(response)

            # 解析JSON
            data = json.loads(json_str)
            
            # 转换为TripPlan对象
            trip_plan = TripPlan(**data)
            
            return trip_plan
            
        except Exception as e:
            print(f"⚠️  解析响应失败: {str(e)}")
            print(f"   将使用备用方案生成计划")
            return self._create_fallback_plan(
                request,
                attraction_response=attraction_response,
                weather_response=weather_response,
                hotel_response=hotel_response
            )
    
    def _extract_ranked_items(self, text: str, limit: int = 6) -> List[Dict[str, str]]:
        """从“1. 名称，地址：xxx”这类文本中提取条目。"""
        items = []
        pattern = re.compile(
            r"(?:^|\n)\s*(\d+)[\.\、]\s*([^，,\n]+?)(?:[，,]\s*地址[:：]\s*([^\n]+))?(?=\n\s*\d+[\.\、]|\Z)",
            re.MULTILINE
        )
        for match in pattern.finditer(text):
            name = match.group(2).strip()
            address = (match.group(3) or "").strip(" 。,，")
            items.append({"name": name, "address": address})
            if len(items) >= limit:
                break
        return items

    def _extract_weather_items(self, text: str, request: TripRequest) -> List[WeatherInfo]:
        """从天气文本中提取结构化天气信息。"""
        weather_items: List[WeatherInfo] = []
        pattern = re.compile(
            r"(\d{1,2})月(\d{1,2})日.*?白天([^，,]+)[，,]\s*气温(\d+)℃.*?夜间([^，,]+)[，,]\s*气温(\d+)℃[，,]\s*([^，,]+)[，,]\s*风力([^。\n]+)"
        )

        year = request.start_date.split("-")[0]
        for month, day, day_weather, day_temp, night_weather, night_temp, wind_direction, wind_power in pattern.findall(text):
            weather_items.append(
                WeatherInfo(
                    date=f"{year}-{int(month):02d}-{int(day):02d}",
                    day_weather=day_weather.strip(),
                    night_weather=night_weather.strip(),
                    day_temp=int(day_temp),
                    night_temp=int(night_temp),
                    wind_direction=wind_direction.strip(),
                    wind_power=wind_power.strip()
                )
            )

        return weather_items[:request.travel_days]

    def _pick_hotel(self, hotel_response: str, request: TripRequest) -> Optional[Hotel]:
        """从酒店搜索文本中选一个默认酒店。"""
        hotels = self._extract_ranked_items(hotel_response, limit=1)
        if not hotels:
            return None

        hotel = hotels[0]
        return Hotel(
            name=hotel["name"],
            address=hotel["address"] or f"{request.city}市中心",
            location=Location(longitude=121.4737, latitude=31.2304),
            price_range="300-500元",
            rating="4.3",
            distance="距当日核心区域约2公里",
            type=request.accommodation,
            estimated_cost=380
        )

    def _create_fallback_plan(
        self,
        request: TripRequest,
        attraction_response: str = "",
        weather_response: str = "",
        hotel_response: str = ""
    ) -> TripPlan:
        """创建备用计划(当Agent失败时)"""
        from datetime import datetime, timedelta
        
        # 解析日期
        start_date = datetime.strptime(request.start_date, "%Y-%m-%d")
        extracted_attractions = self._extract_ranked_items(attraction_response, limit=max(request.travel_days * 2, 6))
        extracted_weather = self._extract_weather_items(weather_response, request)
        hotel = self._pick_hotel(hotel_response, request)
        
        # 创建每日行程
        days = []
        for i in range(request.travel_days):
            current_date = start_date + timedelta(days=i)
            daily_attractions = []
            for j in range(2):
                item_index = i * 2 + j
                if item_index < len(extracted_attractions):
                    item = extracted_attractions[item_index]
                    attraction_name = item["name"]
                    attraction_address = item["address"] or f"{request.city}市区"
                else:
                    attraction_name = f"{request.city}精选景点{item_index + 1}"
                    attraction_address = f"{request.city}市区"

                daily_attractions.append(
                    Attraction(
                        name=attraction_name,
                        address=attraction_address,
                        location=Location(
                            longitude=121.4737 + i * 0.01 + j * 0.005,
                            latitude=31.2304 + i * 0.01 + j * 0.005
                        ),
                        visit_duration=120,
                        description=f"适合结合{', '.join(request.preferences) if request.preferences else '城市观光'}体验的推荐地点",
                        category=request.preferences[0] if request.preferences else "景点",
                        ticket_price=50
                    )
                )
            
            day_plan = DayPlan(
                date=current_date.strftime("%Y-%m-%d"),
                day_index=i,
                description=f"第{i+1}天围绕{request.city}城市探索与{request.preferences[0] if request.preferences else '特色体验'}展开",
                transportation=request.transportation,
                accommodation=request.accommodation,
                hotel=hotel,
                attractions=daily_attractions,
                meals=[
                    Meal(type="breakfast", name=f"第{i+1}天早餐", description="当地特色早餐", estimated_cost=25),
                    Meal(type="lunch", name=f"第{i+1}天午餐", description="午餐推荐", estimated_cost=45),
                    Meal(type="dinner", name=f"第{i+1}天晚餐", description="晚餐推荐", estimated_cost=65)
                ]
            )
            days.append(day_plan)

        total_attractions = sum(attraction.ticket_price for day in days for attraction in day.attractions)
        total_meals = sum(meal.estimated_cost for day in days for meal in day.meals)
        total_hotels = (hotel.estimated_cost if hotel else 300) * request.travel_days
        total_transportation = request.travel_days * 40
        
        return TripPlan(
            city=request.city,
            start_date=request.start_date,
            end_date=request.end_date,
            days=days,
            weather_info=extracted_weather,
            overall_suggestions=f"这是为您规划的{request.city}{request.travel_days}日游行程。建议出发前再次确认景点营业时间、天气变化以及酒店实时房态。",
            budget=Budget(
                total_attractions=total_attractions,
                total_hotels=total_hotels,
                total_meals=total_meals,
                total_transportation=total_transportation,
                total=total_attractions + total_hotels + total_meals + total_transportation
            )
        )


# 全局多智能体系统实例
_multi_agent_planner = None


def get_trip_planner_agent() -> MultiAgentTripPlanner:
    """获取多智能体旅行规划系统实例(单例模式)"""
    global _multi_agent_planner

    if _multi_agent_planner is None:
        _multi_agent_planner = MultiAgentTripPlanner()

    return _multi_agent_planner
