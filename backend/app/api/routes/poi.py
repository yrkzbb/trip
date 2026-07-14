"""POI相关API路由"""

import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from ...services.amap_service import get_amap_service
from ...services.unsplash_service import get_unsplash_service
from ...config import get_settings

router = APIRouter(prefix="/poi", tags=["POI"])


def get_amap_photo_url(name: str, city: str = "") -> Optional[str]:
    """从高德POI搜索结果中提取第一张可用图片。"""
    settings = get_settings()
    if not settings.amap_api_key:
        return None

    params = {
        "key": settings.amap_api_key,
        "keywords": name,
        "extensions": "all",
        "offset": 5,
    }
    if city:
        params["city"] = city

    response = requests.get(
        "https://restapi.amap.com/v3/place/text",
        params=params,
        timeout=8,
    )
    response.raise_for_status()
    data = response.json()

    if data.get("status") != "1":
        print(f"⚠️  高德图片查询失败: {data.get('info')} ({data.get('infocode')})")
        return None

    for poi in data.get("pois", []):
        for photo in poi.get("photos") or []:
            url = photo.get("url")
            if url:
                return url

    return None


class POIDetailResponse(BaseModel):
    """POI详情响应"""
    success: bool
    message: str
    data: Optional[dict] = None


@router.get(
    "/detail/{poi_id}",
    response_model=POIDetailResponse,
    summary="获取POI详情",
    description="根据POI ID获取详细信息,包括图片"
)
async def get_poi_detail(poi_id: str):
    """
    获取POI详情
    
    Args:
        poi_id: POI ID
        
    Returns:
        POI详情响应
    """
    try:
        amap_service = get_amap_service()
        
        # 调用高德地图POI详情API
        result = amap_service.get_poi_detail(poi_id)
        
        return POIDetailResponse(
            success=True,
            message="获取POI详情成功",
            data=result
        )
        
    except Exception as e:
        print(f"❌ 获取POI详情失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"获取POI详情失败: {str(e)}"
        )


@router.get(
    "/search",
    summary="搜索POI",
    description="根据关键词搜索POI"
)
async def search_poi(keywords: str, city: str = "北京"):
    """
    搜索POI

    Args:
        keywords: 搜索关键词
        city: 城市名称

    Returns:
        搜索结果
    """
    try:
        amap_service = get_amap_service()
        result = amap_service.search_poi(keywords, city)

        return {
            "success": True,
            "message": "搜索成功",
            "data": result
        }

    except Exception as e:
        print(f"❌ 搜索POI失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"搜索POI失败: {str(e)}"
        )


@router.get(
    "/photo",
    summary="获取景点图片",
    description="根据景点名称获取图片,优先使用高德POI图片,可选使用Unsplash兜底"
)
async def get_attraction_photo(name: str, city: str = ""):
    """
    获取景点图片

    Args:
        name: 景点名称

    Returns:
        图片URL
    """
    try:
        photo_url = get_amap_photo_url(name, city)

        if not photo_url:
            unsplash_service = get_unsplash_service()

            # 搜索景点图片
            photo_url = unsplash_service.get_photo_url(f"{name} China landmark")

            if not photo_url:
                # 如果没找到,尝试只用景点名称搜索
                photo_url = unsplash_service.get_photo_url(name)

        return {
            "success": True,
            "message": "获取图片成功",
            "data": {
                "name": name,
                "photo_url": photo_url
            }
        }

    except Exception as e:
        print(f"❌ 获取景点图片失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"获取景点图片失败: {str(e)}"
        )
