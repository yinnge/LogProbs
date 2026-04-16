"""
Pydantic 数据模式
用于 API 请求和响应的数据验证
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ==================== 基础模式 ====================

class ModelBase(BaseModel):
    """模型基础模式"""
    model_name: str
    model_id: str
    vendor: str
    endpoint: str
    version: Optional[str] = None
    description: Optional[str] = None


class ModelCreate(ModelBase):
    """创建模型"""
    pass


class ModelResponse(ModelBase):
    """模型响应"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProbeBase(BaseModel):
    """探针基础模式"""
    probe_id: str
    category: Optional[str] = None
    prompt: str
    expected_answer: Optional[str] = None
    expected_first_token: Optional[str] = None


class ProbeResponse(ProbeBase):
    """探针响应"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 指纹相关 ====================

class FingerprintBase(BaseModel):
    """指纹基础信息"""
    model_name: str
    model_id: str
    vendor: str
    version: Optional[str] = None
    probe_count: int


class FingerprintListResponse(BaseModel):
    """指纹列表响应"""
    id: int
    model_name: str
    model_id: str
    vendor: str
    version: Optional[str] = None
    probe_count: int = 10
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 验证模型 API ====================

class VerifyFingerprintRequest(BaseModel):
    """验证指纹请求"""
    fingerprint_id: int = Field(..., description="基准指纹ID")
    model_name: Optional[str] = Field(None, description="待验证的模型名称（可选）")
    url: str = Field(..., description="API URL")
    api_key: str = Field(..., description="API Key")


class ComparisonResult(BaseModel):
    """对比结果"""
    js_divergence: float
    similarity_level: str
    match_percentage: str
    conclusion: str


class CostStatistics(BaseModel):
    """费用统计"""
    call_count: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    input_cost_usd: float
    output_cost_usd: float
    total_cost_usd: float
    cost_per_call_usd: float
    model_pricing: Dict[str, float]


class ProbeComparisonDetail(BaseModel):
    """探针对比详情"""
    probe_id: str
    probe_category: str
    js_divergence: float
    first_token_base: str
    first_token_test: str
    match: bool


class VerifyFingerprintResponse(BaseModel):
    """验证指纹响应"""
    success: bool
    comparison: Optional[ComparisonResult] = None
    cost_stats: Optional[CostStatistics] = None
    probe_details: Optional[List[ProbeComparisonDetail]] = None
    error: Optional[str] = None


# ==================== 多厂商提取 API ====================

class VendorConfig(BaseModel):
    """厂商配置"""
    vendor_name: str = Field(..., description="厂商名称")
    model_name: str = Field(..., description="模型名称")
    url: str = Field(..., description="API URL")
    api_key: str = Field(..., description="API Key")


class ExtractMultiVendorRequest(BaseModel):
    """多厂商提取请求"""
    vendors: List[VendorConfig] = Field(..., min_length=1, description="厂商配置列表（至少1个）")


class VendorFingerprint(BaseModel):
    """单个厂商的指纹"""
    vendor_index: int
    vendor_name: str
    model_name: str
    fingerprints: List[Dict[str, Any]]
    cost_stats: CostStatistics


class VendorComparison(BaseModel):
    """厂商对比结果"""
    vendor_a: str
    vendor_b: str
    js_divergence: float
    similarity_level: str
    conclusion: str


class ExtractMultiVendorResponse(BaseModel):
    """多厂商提取响应"""
    success: bool
    fingerprints: Optional[List[VendorFingerprint]] = None
    comparisons: Optional[List[VendorComparison]] = None
    all_same: Optional[bool] = None
    total_cost_usd: Optional[float] = None
    error: Optional[str] = None


# ==================== 保存基准指纹 API ====================

class SaveBaselineFingerprintRequest(BaseModel):
    """保存基准指纹请求"""
    vendor_name: str
    model_name: str
    model_id: str
    url: str
    version: Optional[str] = None
    fingerprint_data: Dict[str, Any]  # 从 extract-multi 返回的指纹数据


class SaveBaselineFingerprintResponse(BaseModel):
    """保存基准指纹响应"""
    success: bool
    fingerprint_id: Optional[int] = None
    message: str


# ==================== 价格管理 ====================

class ModelPricingBase(BaseModel):
    """模型价格基础模式"""
    model_pattern: str
    input_price_per_1m: float
    output_price_per_1m: float
    currency: str = "USD"
    notes: Optional[str] = None


class ModelPricingCreate(ModelPricingBase):
    """创建模型价格"""
    pass


class ModelPricingUpdate(BaseModel):
    """更新模型价格"""
    model_pattern: Optional[str] = None
    input_price_per_1m: Optional[float] = None
    output_price_per_1m: Optional[float] = None
    currency: Optional[str] = None
    notes: Optional[str] = None


class ModelPricingResponse(ModelPricingBase):
    """模型价格响应"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== LogProbs 检测 ====================

class CheckLogProbsRequest(BaseModel):
    """检测 LogProbs 支持请求"""
    model_name: str = Field(..., description="模型名称")
    url: str = Field(..., description="API URL")
    api_key: str = Field(..., description="API Key")


class CheckLogProbsResponse(BaseModel):
    """检测 LogProbs 支持响应"""
    success: bool
    supports_logprobs: bool
    message: str
    sample_response: Optional[str] = None
    sample_logprobs: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None


# ==================== 通用响应 ====================

class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    error: str
