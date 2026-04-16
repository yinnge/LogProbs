"""
费用计算服务
从 API Response 中解析 Token 使用量并计算费用
"""
from sqlalchemy.orm import Session
from app.models import ModelPricing
from typing import Dict, List, Optional
import re
import fnmatch


# 缓存价格表（避免频繁查询数据库）
_pricing_cache: Optional[Dict] = None
_cache_db_session: Optional[Session] = None


def _get_pricing_from_db(db: Session) -> Dict:
    """
    从数据库获取价格配置，并转换为字典格式

    Returns:
        {"pattern": {"input": float, "output": float}, ...}
    """
    global _pricing_cache, _cache_db_session

    # 如果缓存有效且 db session 相同，直接返回缓存
    if _pricing_cache is not None and _cache_db_session is db:
        return _pricing_cache

    pricing_list = db.query(ModelPricing).all()

    pricing_dict = {}
    for p in pricing_list:
        pricing_dict[p.model_pattern] = {
            "input": p.input_price_per_1m,
            "output": p.output_price_per_1m
        }

    # 更新缓存
    _pricing_cache = pricing_dict
    _cache_db_session = db

    return pricing_dict


def clear_pricing_cache():
    """清除价格缓存（在价格更新后调用）"""
    global _pricing_cache, _cache_db_session
    _pricing_cache = None
    _cache_db_session = None


def calculate_cost(
    db: Session,
    model_id: str,
    input_tokens: int,
    output_tokens: int
) -> Dict:
    """
    计算 API 调用费用

    Args:
        db: 数据库会话
        model_id: 模型ID，如 "deepseek-chat"
        input_tokens: 输入 token 数量
        output_tokens: 输出 token 数量

    Returns:
        费用详情字典
    """
    # 从数据库获取价格配置
    PRICING_TABLE = _get_pricing_from_db(db)

    # 如果数据库为空，使用硬编码的默认值
    if not PRICING_TABLE:
        PRICING_TABLE = {
            "default": {"input": 0.5, "output": 1.0},
        }

    # 匹配价格配置
    pricing = None

    # 1. 精确匹配
    if model_id in PRICING_TABLE:
        pricing = PRICING_TABLE[model_id]

    # 2. 模式匹配（支持 * 通配符，如 "qwen3-*"）
    if not pricing:
        for pattern, price in PRICING_TABLE.items():
            if pattern != "default" and "*" in pattern:
                if fnmatch.fnmatch(model_id, pattern):
                    pricing = price
                    break

    # 3. 包含匹配（如 pattern 是 model_id 的子串）
    if not pricing:
        for pattern, price in PRICING_TABLE.items():
            if pattern != "default" and "*" not in pattern:
                if pattern in model_id:
                    pricing = price
                    break

    # 4. 使用默认价格
    if not pricing:
        pricing = PRICING_TABLE.get("default", {"input": 0.5, "output": 1.0})

    # 计算费用（单位：USD，每百万 token）
    input_cost = (input_tokens / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]
    total_cost = input_cost + output_cost

    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "input_cost_usd": round(input_cost, 6),
        "output_cost_usd": round(output_cost, 6),
        "total_cost_usd": round(total_cost, 6),
        "model_pricing": {
            "input_price_per_1m": pricing["input"],
            "output_price_per_1m": pricing["output"],
        }
    }


def calculate_multi_call_cost(
    db: Session,
    model_id: str,
    calls: List[Dict]  # [{"input_tokens": 10, "output_tokens": 5}, ...]
) -> Dict:
    """
    计算多次调用的总费用

    Args:
        db: 数据库会话
        model_id: 模型ID
        calls: 调用记录列表

    Returns:
        总费用详情
    """
    total_input = sum(c["input_tokens"] for c in calls)
    total_output = sum(c["output_tokens"] for c in calls)

    cost_detail = calculate_cost(db, model_id, total_input, total_output)

    return {
        **cost_detail,
        "call_count": len(calls),
        "cost_per_call_usd": round(cost_detail["total_cost_usd"] / len(calls), 6) if calls else 0
    }


def extract_usage_from_response(response) -> Dict:
    """
    从 OpenAI API Response 中提取 token 使用量

    Args:
        response: OpenAI API 响应对象

    Returns:
        {"input_tokens": int, "output_tokens": int}
    """
    if hasattr(response, 'usage') and response.usage:
        return {
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens
        }
    else:
        # 如果没有 usage 字段，返回 0
        return {
            "input_tokens": 0,
            "output_tokens": 0
        }
