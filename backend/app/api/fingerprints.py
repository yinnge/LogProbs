"""
指纹 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Model, Fingerprint, Probe
from app.schemas import (
    FingerprintListResponse,
    VerifyFingerprintRequest,
    VerifyFingerprintResponse,
    ExtractMultiVendorRequest,
    ExtractMultiVendorResponse,
    SaveBaselineFingerprintRequest,
    SaveBaselineFingerprintResponse,
    CheckLogProbsRequest,
    CheckLogProbsResponse,
)
from app.services.fingerprint_service import (
    verify_fingerprint,
    extract_multi_vendor_fingerprints,
    check_logprobs_support,
)

router = APIRouter()


@router.get("/base", response_model=List[FingerprintListResponse])
async def get_baseline_fingerprints(db: Session = Depends(get_db)):
    """
    获取基准指纹列表
    展示所有已保存的基准指纹
    """
    models = db.query(Model).all()

    result = []
    for model in models:
        # 统计该模型的指纹数量
        fingerprint_count = db.query(Fingerprint).filter_by(model_id=model.id).count()

        result.append({
            "id": model.id,
            "model_name": model.model_name,
            "model_id": model.model_id,
            "vendor": model.vendor,
            "version": model.version,
            "probe_count": fingerprint_count,
            "created_at": model.created_at
        })

    return result


@router.get("/{fingerprint_id}")
async def get_fingerprint_detail(
    fingerprint_id: int,
    db: Session = Depends(get_db)
):
    """
    获取指纹详情
    """
    model = db.query(Model).filter_by(id=fingerprint_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="指纹不存在")

    # 获取该模型的所有指纹数据
    fingerprints = db.query(Fingerprint).filter_by(model_id=model.id).all()

    fingerprint_data = []
    for fp in fingerprints:
        probe = db.query(Probe).filter_by(id=fp.probe_id).first()
        fingerprint_data.append({
            "probe_id": probe.probe_id if probe else "unknown",
            "probe_category": probe.category if probe else "unknown",
            "response": fp.response,
            "token_count": fp.token_count,
            "tokens": fp.tokens,  # JSONB 数据
        })

    return {
        "model": {
            "id": model.id,
            "model_name": model.model_name,
            "model_id": model.model_id,
            "vendor": model.vendor,
            "endpoint": model.endpoint,
            "version": model.version,
            "created_at": model.created_at,
        },
        "fingerprints": fingerprint_data
    }


@router.post("/verify", response_model=VerifyFingerprintResponse)
async def verify_model_fingerprint(
    request: VerifyFingerprintRequest,
    db: Session = Depends(get_db)
):
    """
    验证模型指纹（场景1：验证模型）

    流程：
    1. 加载基准指纹
    2. 调用待验证模型的API（10个标准探针）
    3. 计算JS散度
    4. 统计费用
    """
    test_config = {
        "model_name": request.model_name,
        "url": request.url,
        "api_key": request.api_key
    }

    result = await verify_fingerprint(
        db=db,
        base_fingerprint_id=request.fingerprint_id,
        test_config=test_config
    )

    return result


@router.post("/extract-multi", response_model=ExtractMultiVendorResponse)
async def extract_multi_vendor(
    request: ExtractMultiVendorRequest,
    db: Session = Depends(get_db)
):
    """
    多厂商提取指纹（场景2：新增指纹）

    流程：
    1. 串行提取所有厂商的指纹
    2. 两两对比JS散度
    3. 判断是否全部一致
    """
    vendors = [v.dict() for v in request.vendors]

    result = await extract_multi_vendor_fingerprints(
        db=db,
        vendors=vendors
    )

    return result


@router.post("/check-logprobs", response_model=CheckLogProbsResponse)
async def check_logprobs(request: CheckLogProbsRequest):
    """
    检测指定厂商/模型是否支持 logprobs

    流程：
    1. 发送一个简单探针（如 "2+2="）
    2. 检查响应中是否包含 logprobs 数据
    3. 返回支持状态和详情
    """
    config = {
        "model_name": request.model_name,
        "url": request.url,
        "api_key": request.api_key
    }

    result = await check_logprobs_support(config)
    return result


@router.post("/save-baseline", response_model=SaveBaselineFingerprintResponse)
async def save_baseline_fingerprint(
    request: SaveBaselineFingerprintRequest,
    db: Session = Depends(get_db)
):
    """
    保存基准指纹

    将多厂商对比后选定的基准厂商指纹保存到数据库
    """
    try:
        # 1. 创建模型记录
        model = Model(
            model_name=request.model_name,
            model_id=request.model_id,
            vendor=request.vendor_name,
            endpoint=request.url,
            version=request.version
        )
        db.add(model)
        db.flush()

        # 2. 保存所有探针的指纹
        fingerprints_data = request.fingerprint_data.get("fingerprints", [])

        for fp_data in fingerprints_data:
            probe_id_str = fp_data.get("probe_id")

            # 查找或创建探针
            probe = db.query(Probe).filter_by(probe_id=probe_id_str).first()
            if not probe:
                # 如果探针不存在，创建一个基本的探针记录
                probe = Probe(
                    probe_id=probe_id_str,
                    category="unknown",
                    prompt="Standard probe"
                )
                db.add(probe)
                db.flush()

            # 创建指纹记录
            fingerprint = Fingerprint(
                model_id=model.id,
                probe_id=probe.id,
                response=fp_data["fingerprint"].get("response", ""),
                token_count=fp_data["fingerprint"].get("token_count", 0),
                tokens=fp_data["fingerprint"].get("tokens", []),
                success=fp_data["fingerprint"].get("success", True)
            )
            db.add(fingerprint)

        db.commit()

        return {
            "success": True,
            "fingerprint_id": model.id,
            "message": "基准指纹已保存"
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"保存失败: {str(e)}")
