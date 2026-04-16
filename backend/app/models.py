"""
SQLAlchemy 数据库模型
"""
from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    Index,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base


class Model(Base):
    """模型表"""

    __tablename__ = "models"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(255), nullable=False)  # 如 "DeepSeek-V3"
    model_id = Column(String(255), nullable=False)  # 如 "deepseek-chat"
    vendor = Column(String(255), nullable=False)  # 如 "DeepSeek官方"
    endpoint = Column(Text, nullable=False)  # API URL
    version = Column(String(100))  # 版本号
    description = Column(Text)  # 描述
    api_key_encrypted = Column(Text)  # 加密的 API Key
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    fingerprints = relationship("Fingerprint", back_populates="model", cascade="all, delete-orphan")

    # 唯一约束
    __table_args__ = (
        UniqueConstraint("model_id", "vendor", "version", name="uq_model_vendor_version"),
        Index("idx_models_vendor", "vendor"),
        Index("idx_models_model_id", "model_id"),
    )

    def __repr__(self):
        return f"<Model(id={self.id}, name='{self.model_name}', vendor='{self.vendor}')>"


class Probe(Base):
    """探针表"""

    __tablename__ = "probes"

    id = Column(Integer, primary_key=True, index=True)
    probe_id = Column(String(50), unique=True, nullable=False)  # 如 "FP-001"
    category = Column(String(100))  # 如 "geography"
    prompt = Column(Text, nullable=False)  # 提示词
    expected_answer = Column(Text)  # 预期答案
    expected_first_token = Column(String(100))  # 预期首 token
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    fingerprints = relationship("Fingerprint", back_populates="probe", cascade="all, delete-orphan")

    # 索引
    __table_args__ = (Index("idx_probes_category", "category"),)

    def __repr__(self):
        return f"<Probe(id={self.id}, probe_id='{self.probe_id}', category='{self.category}')>"


class Fingerprint(Base):
    """指纹表（核心）"""

    __tablename__ = "fingerprints"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("models.id", ondelete="CASCADE"), nullable=False)
    probe_id = Column(Integer, ForeignKey("probes.id", ondelete="CASCADE"), nullable=False)

    # 指纹数据
    response = Column(Text)  # 模型返回内容
    token_count = Column(Integer)  # token 数量
    tokens = Column(JSONB, nullable=False)  # LogProbs 完整数据

    # 元数据
    api_params = Column(JSONB)  # API 参数
    fingerprint_hash = Column(String(64))  # SHA-256 哈希
    success = Column(Boolean, default=True)  # 是否成功提取
    error_message = Column(Text)  # 错误信息

    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    model = relationship("Model", back_populates="fingerprints")
    probe = relationship("Probe", back_populates="fingerprints")
    comparisons_as_a = relationship(
        "Comparison",
        foreign_keys="Comparison.fingerprint_a_id",
        back_populates="fingerprint_a",
        cascade="all, delete-orphan",
    )
    comparisons_as_b = relationship(
        "Comparison",
        foreign_keys="Comparison.fingerprint_b_id",
        back_populates="fingerprint_b",
        cascade="all, delete-orphan",
    )

    # 约束和索引
    __table_args__ = (
        UniqueConstraint("model_id", "probe_id", name="uq_fingerprint_model_probe"),
        Index("idx_fingerprints_model", "model_id"),
        Index("idx_fingerprints_probe", "probe_id"),
        Index("idx_fingerprints_hash", "fingerprint_hash"),
        Index("idx_fingerprints_tokens", "tokens", postgresql_using="gin"),  # JSONB GIN 索引
    )

    def __repr__(self):
        return f"<Fingerprint(id={self.id}, model_id={self.model_id}, probe_id={self.probe_id})>"


class ModelPricing(Base):
    """模型价格表"""

    __tablename__ = "model_pricing"

    id = Column(Integer, primary_key=True, index=True)
    model_pattern = Column(String(255), unique=True, nullable=False)  # 如 "deepseek-chat", "qwen3-*"
    input_price_per_1m = Column(Float, nullable=False)   # 输入价格/百万Token (USD)
    output_price_per_1m = Column(Float, nullable=False)  # 输出价格/百万Token (USD)
    currency = Column(String(10), default="USD")
    notes = Column(Text)  # 备注
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<ModelPricing(id={self.id}, pattern='{self.model_pattern}', input={self.input_price_per_1m}, output={self.output_price_per_1m})>"


class Comparison(Base):
    """对比记录表"""

    __tablename__ = "comparisons"

    id = Column(Integer, primary_key=True, index=True)
    fingerprint_a_id = Column(Integer, ForeignKey("fingerprints.id", ondelete="CASCADE"), nullable=False)
    fingerprint_b_id = Column(Integer, ForeignKey("fingerprints.id", ondelete="CASCADE"), nullable=False)

    # 对比结果
    js_divergence = Column(Float)  # 平均 JS 散度
    similarity_level = Column(String(50))  # 如 "🟢 完全一致"
    match_percentage = Column(String(10))  # 如 "99%"
    conclusion = Column(Text)  # 如 "同一模型，无篡改"

    # 详细数据
    token_divergences = Column(JSONB)  # 每个 token 的 JS 散度

    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    fingerprint_a = relationship("Fingerprint", foreign_keys=[fingerprint_a_id], back_populates="comparisons_as_a")
    fingerprint_b = relationship("Fingerprint", foreign_keys=[fingerprint_b_id], back_populates="comparisons_as_b")

    # 约束和索引
    __table_args__ = (
        UniqueConstraint("fingerprint_a_id", "fingerprint_b_id", name="uq_comparison_fingerprints"),
        Index("idx_comparisons_fingerprint_a", "fingerprint_a_id"),
        Index("idx_comparisons_fingerprint_b", "fingerprint_b_id"),
        Index("idx_comparisons_js", "js_divergence"),
    )

    def __repr__(self):
        return f"<Comparison(id={self.id}, js={self.js_divergence:.6f}, level='{self.similarity_level}')>"
