"""LLM服务模块"""

import os
from hello_agents import HelloAgentsLLM
from openai import OpenAI
from ..config import get_settings

# 全局LLM实例
_llm_instance = None
_openai_client_instance = None


def _configure_llm_env() -> None:
    """统一整理 LLM 相关环境变量，兼容 HelloAgents 默认读取方式。"""
    llm_api_key = os.getenv("LLM_API_KEY")
    llm_base_url = os.getenv("LLM_BASE_URL")
    llm_model = os.getenv("LLM_MODEL_ID")

    # 当项目显式提供 LLM_* 时，优先覆盖同名 OPENAI_*，
    # 避免 shell / 其他 .env 中的旧值把当前项目配置污染掉。
    if llm_api_key:
        os.environ["OPENAI_API_KEY"] = llm_api_key
    if llm_base_url:
        os.environ["OPENAI_BASE_URL"] = llm_base_url
    if llm_model:
        os.environ["OPENAI_MODEL"] = llm_model


def _validate_llm_env() -> None:
    """在初始化前给出更明确的配置错误。"""
    llm_api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    llm_base_url = os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL")

    if not llm_api_key:
        raise RuntimeError("未配置 LLM_API_KEY 或 OPENAI_API_KEY")

    placeholder_tokens = {"your-api-key-here", "sk-your-key", "your-openai-api-key"}
    if llm_api_key in placeholder_tokens:
        raise RuntimeError("LLM API Key 仍是示例占位值，请在 backend/.env 中替换为有效密钥")

    if llm_base_url in {"your-api-base-url", ""}:
        raise RuntimeError("LLM_BASE_URL 未配置为有效地址，请检查 backend/.env")


def get_llm() -> HelloAgentsLLM:
    """
    获取LLM实例(单例模式)
    
    Returns:
        HelloAgentsLLM实例
    """
    global _llm_instance
    
    if _llm_instance is None:
        settings = get_settings()
        _configure_llm_env()
        _validate_llm_env()
        
        # HelloAgentsLLM会自动从环境变量读取配置
        # 包括OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL等
        _llm_instance = HelloAgentsLLM()
        
        print(f"✅ LLM服务初始化成功")
        print(f"   提供商: {_llm_instance.provider}")
        print(f"   模型: {_llm_instance.model}")
    
    return _llm_instance


def get_openai_client() -> OpenAI:
    """
    获取OpenAI兼容客户端,用于需要精细控制超时/重试的场景。

    Returns:
        OpenAI客户端实例
    """
    global _openai_client_instance

    if _openai_client_instance is None:
        _configure_llm_env()
        _validate_llm_env()

        api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL")
        timeout = float(os.getenv("LLM_TIMEOUT", "60"))

        _openai_client_instance = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=1,
        )

    return _openai_client_instance


def reset_llm():
    """重置LLM实例(用于测试或重新配置)"""
    global _llm_instance, _openai_client_instance
    _llm_instance = None
    _openai_client_instance = None
