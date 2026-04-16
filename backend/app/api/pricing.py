"""
价格管理 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import ModelPricing
from app.schemas import (
    ModelPricingCreate,
    ModelPricingUpdate,
    ModelPricingResponse,
)

router = APIRouter()


@router.get("", response_model=List[ModelPricingResponse])
async def get_pricing_list(db: Session = Depends(get_db)):
    """
    获取所有价格配置
    """
    pricing_list = db.query(ModelPricing).order_by(ModelPricing.model_pattern).all()
    return pricing_list


@router.get("/{pricing_id}", response_model=ModelPricingResponse)
async def get_pricing(pricing_id: int, db: Session = Depends(get_db)):
    """
    获取单条价格配置
    """
    pricing = db.query(ModelPricing).filter_by(id=pricing_id).first()
    if not pricing:
        raise HTTPException(status_code=404, detail="价格配置不存在")
    return pricing


@router.post("", response_model=ModelPricingResponse)
async def create_pricing(
    request: ModelPricingCreate,
    db: Session = Depends(get_db)
):
    """
    新增价格配置
    """
    # 检查是否已存在相同 pattern
    existing = db.query(ModelPricing).filter_by(model_pattern=request.model_pattern).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"模式 '{request.model_pattern}' 已存在")

    pricing = ModelPricing(
        model_pattern=request.model_pattern,
        input_price_per_1m=request.input_price_per_1m,
        output_price_per_1m=request.output_price_per_1m,
        currency=request.currency,
        notes=request.notes
    )
    db.add(pricing)
    db.commit()
    db.refresh(pricing)
    return pricing


@router.put("/{pricing_id}", response_model=ModelPricingResponse)
async def update_pricing(
    pricing_id: int,
    request: ModelPricingUpdate,
    db: Session = Depends(get_db)
):
    """
    更新价格配置
    """
    pricing = db.query(ModelPricing).filter_by(id=pricing_id).first()
    if not pricing:
        raise HTTPException(status_code=404, detail="价格配置不存在")

    # 如果更新 model_pattern，检查是否与其他记录冲突
    if request.model_pattern and request.model_pattern != pricing.model_pattern:
        existing = db.query(ModelPricing).filter_by(model_pattern=request.model_pattern).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"模式 '{request.model_pattern}' 已存在")
        pricing.model_pattern = request.model_pattern

    if request.input_price_per_1m is not None:
        pricing.input_price_per_1m = request.input_price_per_1m
    if request.output_price_per_1m is not None:
        pricing.output_price_per_1m = request.output_price_per_1m
    if request.currency is not None:
        pricing.currency = request.currency
    if request.notes is not None:
        pricing.notes = request.notes

    db.commit()
    db.refresh(pricing)
    return pricing


@router.delete("/{pricing_id}")
async def delete_pricing(pricing_id: int, db: Session = Depends(get_db)):
    """
    删除价格配置
    """
    pricing = db.query(ModelPricing).filter_by(id=pricing_id).first()
    if not pricing:
        raise HTTPException(status_code=404, detail="价格配置不存在")

    # 不允许删除 default 价格
    if pricing.model_pattern == "default":
        raise HTTPException(status_code=400, detail="不能删除默认价格配置")

    db.delete(pricing)
    db.commit()
    return {"success": True, "message": "价格配置已删除"}
