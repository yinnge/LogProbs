"""
指纹验证服务
复用现有的指纹提取和JS散度计算逻辑
"""
import sys
import os

# 添加现有代码路径
sys.path.insert(0, '/app/legacy')

from sqlalchemy.orm import Session
from openai import OpenAI
from typing import Dict, List
import time
import math
import numpy as np
from scipy.spatial.distance import jensenshannon

# 导入现有代码
try:
    from standard_probes import STANDARD_PROBES, STANDARD_PARAMS
except ImportError:
    # 如果在本地开发环境，使用相对路径
    STANDARD_PROBES = []
    STANDARD_PARAMS = {
        "temperature": 0,
        "top_p": 1.0,
        "max_tokens": 30,
        "logprobs": True,
        "top_logprobs": 5,
        "stream": False,
        "frequency_penalty": 0,
        "presence_penalty": 0,
    }

from app.models import Fingerprint, Probe, Model
from app.services.cost_service import extract_usage_from_response, calculate_multi_call_cost


async def check_logprobs_support(config: Dict) -> Dict:
    """
    检测模型是否支持 logprobs

    Args:
        config: {"model_name": "", "url": "", "api_key": ""}

    Returns:
        {
            "success": bool,
            "supports_logprobs": bool,
            "message": str,
            "sample_response": str,
            "sample_logprobs": list,
            "error": str
        }
    """
    try:
        client = OpenAI(
            api_key=config["api_key"],
            base_url=config["url"]
        )

        # 发送简单探针请求
        response = client.chat.completions.create(
            model=config["model_name"],
            messages=[{"role": "user", "content": "2+2="}],
            temperature=0,
            max_tokens=10,
            logprobs=True,
            top_logprobs=5,
        )

        choice = response.choices[0]
        content = choice.message.content

        # 检查是否有 logprobs 数据
        if choice.logprobs and choice.logprobs.content:
            # 提取示例 logprobs
            sample_logprobs = []
            for token_data in choice.logprobs.content[:3]:  # 只取前3个token作为示例
                token_info = {
                    "token": token_data.token,
                    "logprob": token_data.logprob,
                    "probability": round(math.exp(token_data.logprob), 4),
                    "top_logprobs": []
                }
                if token_data.top_logprobs:
                    for alt in token_data.top_logprobs[:3]:
                        token_info["top_logprobs"].append({
                            "token": alt.token,
                            "logprob": alt.logprob,
                            "probability": round(math.exp(alt.logprob), 4),
                        })
                sample_logprobs.append(token_info)

            return {
                "success": True,
                "supports_logprobs": True,
                "message": "该模型支持 LogProbs",
                "sample_response": content,
                "sample_logprobs": sample_logprobs,
                "error": None
            }
        else:
            return {
                "success": True,
                "supports_logprobs": False,
                "message": "该模型不支持 LogProbs（响应中无 logprobs 数据）",
                "sample_response": content,
                "sample_logprobs": None,
                "error": None
            }

    except Exception as e:
        error_msg = str(e)
        # 检查是否是因为不支持 logprobs 参数导致的错误
        if "logprobs" in error_msg.lower() or "not supported" in error_msg.lower():
            return {
                "success": True,
                "supports_logprobs": False,
                "message": "该模型不支持 LogProbs 参数",
                "sample_response": None,
                "sample_logprobs": None,
                "error": error_msg
            }
        else:
            return {
                "success": False,
                "supports_logprobs": False,
                "message": "检测失败",
                "sample_response": None,
                "sample_logprobs": None,
                "error": error_msg
            }


def extract_fingerprint_from_response(response) -> Dict:
    """
    从 API Response 中提取指纹数据

    Args:
        response: OpenAI API 响应对象

    Returns:
        指纹数据字典
    """
    choice = response.choices[0]
    content = choice.message.content

    tokens = []

    if choice.logprobs and choice.logprobs.content:
        for token_data in choice.logprobs.content:
            token_info = {
                "token": token_data.token,
                "logprob": token_data.logprob,
                "probability": math.exp(token_data.logprob),
                "top_logprobs": []
            }

            # 提取 top logprobs
            if token_data.top_logprobs:
                for alt in token_data.top_logprobs:
                    token_info["top_logprobs"].append({
                        "token": alt.token,
                        "logprob": alt.logprob,
                        "probability": math.exp(alt.logprob),
                    })

            tokens.append(token_info)

    return {
        "success": True,
        "response": content,
        "token_count": len(tokens),
        "tokens": tokens,
        "error": None
    }


def calculate_js_divergence_for_probe(fingerprint_a: Dict, fingerprint_b: Dict) -> Dict:
    """
    计算单个探针的 JS 散度（复用现有逻辑）

    Args:
        fingerprint_a: 指纹A
        fingerprint_b: 指纹B

    Returns:
        对比结果
    """
    if not fingerprint_a["success"] or not fingerprint_b["success"]:
        return {
            "success": False,
            "js_divergence": None,
            "token_divergences": [],
            "error": "One or both fingerprints failed"
        }

    tokens_a = fingerprint_a["tokens"]
    tokens_b = fingerprint_b["tokens"]

    min_length = min(len(tokens_a), len(tokens_b))

    if min_length == 0:
        return {
            "success": False,
            "js_divergence": None,
            "token_divergences": [],
            "error": "No tokens to compare"
        }

    token_divergences = []

    for i in range(min_length):
        token_a = tokens_a[i]
        token_b = tokens_b[i]

        # 构建概率分布字典
        dist_a_dict = {item["token"]: item["probability"] for item in token_a["top_logprobs"]}
        dist_b_dict = {item["token"]: item["probability"] for item in token_b["top_logprobs"]}

        # 获取所有唯一的 tokens
        all_tokens = sorted(set(dist_a_dict.keys()) | set(dist_b_dict.keys()))

        # 构建概率向量（添加平滑项避免0概率）
        smoothing = 1e-10
        vec_a = np.array([dist_a_dict.get(t, 0) + smoothing for t in all_tokens])
        vec_b = np.array([dist_b_dict.get(t, 0) + smoothing for t in all_tokens])

        # 归一化
        vec_a = vec_a / vec_a.sum()
        vec_b = vec_b / vec_b.sum()

        # 计算 JS 散度
        js = jensenshannon(vec_a, vec_b) ** 2

        token_divergences.append({
            "position": i,
            "token_a": token_a["token"],
            "token_b": token_b["token"],
            "js_divergence": float(js),
        })

    # 计算平均 JS 散度
    avg_js = np.mean([td["js_divergence"] for td in token_divergences])

    return {
        "success": True,
        "js_divergence": float(avg_js),
        "token_divergences": token_divergences,
        "error": None
    }


def classify_similarity(js_divergence: float) -> tuple:
    """
    根据 JS 散度判定相似度等级（复用现有逻辑）

    Args:
        js_divergence: JS 散度值

    Returns:
        (等级, 匹配百分比, 结论)
    """
    if js_divergence < 0.005:
        return "🟢 完全一致", "99%", "同一模型，无篡改"
    elif js_divergence < 0.02:
        return "🟢 高度一致", "95%", "同一模型，微小差异"
    elif js_divergence < 0.08:
        return "🟡 基本一致", "85%", "可能有量化差异"
    elif js_divergence < 0.2:
        return "🟠 差异明显", "70%", "可能做了修改"
    else:
        return "🔴 差异很大", "50%", "可能不是同一模型"


async def verify_fingerprint(
    db: Session,
    base_fingerprint_id: int,
    test_config: Dict
) -> Dict:
    """
    验证模型指纹（场景1：验证模型）

    Args:
        db: 数据库会话
        base_fingerprint_id: 基准指纹ID
        test_config: {"model_name": "", "url": "", "api_key": ""}

    Returns:
        对比结果 + 费用统计
    """
    # 1. 加载基准指纹
    base_model = db.query(Model).filter_by(id=base_fingerprint_id).first()
    if not base_model:
        return {"success": False, "error": "基准指纹不存在"}

    # 加载基准指纹的所有探针数据
    base_fingerprints = db.query(Fingerprint).filter_by(model_id=base_fingerprint_id).all()
    if not base_fingerprints:
        return {"success": False, "error": "基准指纹数据为空"}

    # 将基准指纹按探针ID组织
    base_fp_dict = {}
    for fp in base_fingerprints:
        probe = db.query(Probe).filter_by(id=fp.probe_id).first()
        if probe:
            base_fp_dict[probe.probe_id] = {
                "tokens": fp.tokens,
                "response": fp.response
            }

    # 2. 提取待测试模型的指纹
    client = OpenAI(
        api_key=test_config["api_key"],
        base_url=test_config["url"]
    )

    test_fingerprints = {}
    usage_records = []
    probe_details = []

    for probe_data in STANDARD_PROBES:
        probe_id = probe_data["id"]

        try:
            response = client.chat.completions.create(
                model=test_config.get("model_name", base_model.model_id),
                messages=[{"role": "user", "content": probe_data["prompt"]}],
                **STANDARD_PARAMS
            )

            # 解析指纹
            fp_data = extract_fingerprint_from_response(response)
            test_fingerprints[probe_id] = fp_data

            # 记录 token 使用量
            usage = extract_usage_from_response(response)
            usage_records.append(usage)

            # 计算与基准的 JS 散度
            if probe_id in base_fp_dict:
                comparison = calculate_js_divergence_for_probe(
                    {"success": True, "tokens": base_fp_dict[probe_id]["tokens"]},
                    fp_data
                )

                if comparison["success"]:
                    probe_details.append({
                        "probe_id": probe_id,
                        "probe_category": probe_data.get("category", "unknown"),
                        "js_divergence": comparison["js_divergence"],
                        "first_token_base": base_fp_dict[probe_id]["tokens"][0]["token"] if base_fp_dict[probe_id]["tokens"] else "",
                        "first_token_test": fp_data["tokens"][0]["token"] if fp_data["tokens"] else "",
                        "match": (base_fp_dict[probe_id]["tokens"][0]["token"] == fp_data["tokens"][0]["token"]) if (base_fp_dict[probe_id]["tokens"] and fp_data["tokens"]) else False
                    })

            time.sleep(0.5)  # 避免频率限制

        except Exception as e:
            return {"success": False, "error": f"API调用失败: {str(e)}"}

    # 3. 计算平均 JS 散度
    if probe_details:
        js_scores = [p["js_divergence"] for p in probe_details]
        avg_js = sum(js_scores) / len(js_scores)
        similarity_level, match_pct, conclusion = classify_similarity(avg_js)
    else:
        return {"success": False, "error": "没有成功的对比结果"}

    # 4. 计算费用
    cost_stats = calculate_multi_call_cost(
        db,
        test_config.get("model_name", base_model.model_id),
        usage_records
    )

    return {
        "success": True,
        "comparison": {
            "js_divergence": avg_js,
            "similarity_level": similarity_level,
            "match_percentage": match_pct,
            "conclusion": conclusion
        },
        "cost_stats": cost_stats,
        "probe_details": probe_details
    }


async def extract_multi_vendor_fingerprints(
    db: Session,
    vendors: List[Dict]
) -> Dict:
    """
    多厂商提取指纹（场景2：新增指纹）

    Args:
        db: 数据库会话
        vendors: [{"vendor_name": "", "model_name": "", "url": "", "api_key": ""}, ...]

    Returns:
        所有厂商的指纹 + 对比结果
    """
    all_fingerprints = []
    all_costs = []

    # 1. 串行提取所有厂商的指纹
    for idx, vendor in enumerate(vendors):
        client = OpenAI(
            api_key=vendor["api_key"],
            base_url=vendor["url"]
        )

        vendor_fingerprints = []
        usage_records = []

        for probe_data in STANDARD_PROBES:
            try:
                response = client.chat.completions.create(
                    model=vendor["model_name"],
                    messages=[{"role": "user", "content": probe_data["prompt"]}],
                    **STANDARD_PARAMS
                )

                # 解析指纹
                fp_data = extract_fingerprint_from_response(response)
                vendor_fingerprints.append({
                    "probe_id": probe_data["id"],
                    "fingerprint": fp_data
                })

                # 记录费用
                usage = extract_usage_from_response(response)
                usage_records.append(usage)

                time.sleep(0.5)

            except Exception as e:
                return {"success": False, "error": f"厂商 {vendor['vendor_name']} API调用失败: {str(e)}"}

        # 计算该厂商的费用
        cost = calculate_multi_call_cost(db, vendor["model_name"], usage_records)

        all_fingerprints.append({
            "vendor_index": idx,
            "vendor_name": vendor["vendor_name"],
            "model_name": vendor["model_name"],
            "fingerprints": vendor_fingerprints,
            "cost_stats": cost
        })
        all_costs.append(cost["total_cost_usd"])

    # 2. 如果只有一个厂商，跳过对比
    if len(vendors) == 1:
        return {
            "success": True,
            "fingerprints": all_fingerprints,
            "comparisons": [],
            "all_same": True,
            "total_cost_usd": sum(all_costs)
        }

    # 3. 两两对比
    comparisons = []
    for i in range(len(all_fingerprints)):
        for j in range(i + 1, len(all_fingerprints)):
            fp_i = all_fingerprints[i]
            fp_j = all_fingerprints[j]

            # 对每个探针进行对比
            probe_js_scores = []
            for probe_idx in range(len(STANDARD_PROBES)):
                comparison = calculate_js_divergence_for_probe(
                    fp_i["fingerprints"][probe_idx]["fingerprint"],
                    fp_j["fingerprints"][probe_idx]["fingerprint"]
                )
                if comparison["success"]:
                    probe_js_scores.append(comparison["js_divergence"])

            # 计算平均 JS 散度
            if probe_js_scores:
                avg_js = sum(probe_js_scores) / len(probe_js_scores)
                similarity_level, match_pct, conclusion = classify_similarity(avg_js)

                comparisons.append({
                    "vendor_a": fp_i["vendor_name"],
                    "vendor_b": fp_j["vendor_name"],
                    "js_divergence": avg_js,
                    "similarity_level": similarity_level,
                    "conclusion": conclusion
                })

    # 4. 判断是否全部一致
    all_same = all(c["js_divergence"] < 0.005 for c in comparisons)

    return {
        "success": True,
        "fingerprints": all_fingerprints,
        "comparisons": comparisons,
        "all_same": all_same,
        "total_cost_usd": round(sum(all_costs), 6)
    }
