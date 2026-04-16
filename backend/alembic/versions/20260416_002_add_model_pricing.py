"""Add model_pricing table

Revision ID: 002
Revises: 001
Create Date: 2026-04-16 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 创建 model_pricing 表
    op.create_table(
        'model_pricing',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('model_pattern', sa.String(length=255), nullable=False),
        sa.Column('input_price_per_1m', sa.Float(), nullable=False),
        sa.Column('output_price_per_1m', sa.Float(), nullable=False),
        sa.Column('currency', sa.String(length=10), nullable=True, server_default='USD'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('model_pattern', name='uq_model_pricing_pattern')
    )
    op.create_index(op.f('ix_model_pricing_id'), 'model_pricing', ['id'], unique=False)

    # 插入初始价格数据
    op.execute("""
        INSERT INTO model_pricing (model_pattern, input_price_per_1m, output_price_per_1m, currency, notes, created_at, updated_at)
        VALUES
            ('deepseek-chat', 0.14, 0.28, 'USD', 'DeepSeek-V3 官方价格', NOW(), NOW()),
            ('qwen3-235b-a22b-instruct-2507', 0.071, 0.1, 'USD', 'Qwen3 235B 价格', NOW(), NOW()),
            ('qwen3-max', 1.2, 6.0, 'USD', 'Qwen3 Max 价格', NOW(), NOW()),
            ('qwen3-coder-plus', 0.55, 2.2, 'USD', 'Qwen3 Coder Plus 价格', NOW(), NOW()),
            ('gpt-4', 30.0, 60.0, 'USD', 'GPT-4 价格', NOW(), NOW()),
            ('gpt-4o', 2.5, 10.0, 'USD', 'GPT-4o 价格', NOW(), NOW()),
            ('default', 0.5, 1.0, 'USD', '默认价格（当无法匹配时使用）', NOW(), NOW())
    """)


def downgrade() -> None:
    op.drop_table('model_pricing')
