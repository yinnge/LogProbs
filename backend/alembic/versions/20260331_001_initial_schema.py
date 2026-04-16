"""Initial schema

Revision ID: 001
Revises:
Create Date: 2026-03-31 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. 创建 models 表
    op.create_table(
        'models',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('model_name', sa.String(length=255), nullable=False),
        sa.Column('model_id', sa.String(length=255), nullable=False),
        sa.Column('vendor', sa.String(length=255), nullable=False),
        sa.Column('endpoint', sa.Text(), nullable=False),
        sa.Column('version', sa.String(length=100), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('api_key_encrypted', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('model_id', 'vendor', 'version', name='uq_model_vendor_version')
    )
    op.create_index('idx_models_vendor', 'models', ['vendor'], unique=False)
    op.create_index('idx_models_model_id', 'models', ['model_id'], unique=False)
    op.create_index(op.f('ix_models_id'), 'models', ['id'], unique=False)

    # 2. 创建 probes 表
    op.create_table(
        'probes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('probe_id', sa.String(length=50), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('prompt', sa.Text(), nullable=False),
        sa.Column('expected_answer', sa.Text(), nullable=True),
        sa.Column('expected_first_token', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('probe_id')
    )
    op.create_index('idx_probes_category', 'probes', ['category'], unique=False)
    op.create_index(op.f('ix_probes_id'), 'probes', ['id'], unique=False)

    # 3. 创建 fingerprints 表
    op.create_table(
        'fingerprints',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('model_id', sa.Integer(), nullable=False),
        sa.Column('probe_id', sa.Integer(), nullable=False),
        sa.Column('response', sa.Text(), nullable=True),
        sa.Column('token_count', sa.Integer(), nullable=True),
        sa.Column('tokens', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('api_params', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('fingerprint_hash', sa.String(length=64), nullable=True),
        sa.Column('success', sa.Boolean(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['model_id'], ['models.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['probe_id'], ['probes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('model_id', 'probe_id', name='uq_fingerprint_model_probe')
    )
    op.create_index('idx_fingerprints_model', 'fingerprints', ['model_id'], unique=False)
    op.create_index('idx_fingerprints_probe', 'fingerprints', ['probe_id'], unique=False)
    op.create_index('idx_fingerprints_hash', 'fingerprints', ['fingerprint_hash'], unique=False)
    op.create_index('idx_fingerprints_tokens', 'fingerprints', ['tokens'], unique=False, postgresql_using='gin')
    op.create_index(op.f('ix_fingerprints_id'), 'fingerprints', ['id'], unique=False)

    # 4. 创建 comparisons 表
    op.create_table(
        'comparisons',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('fingerprint_a_id', sa.Integer(), nullable=False),
        sa.Column('fingerprint_b_id', sa.Integer(), nullable=False),
        sa.Column('js_divergence', sa.Float(), nullable=True),
        sa.Column('similarity_level', sa.String(length=50), nullable=True),
        sa.Column('match_percentage', sa.String(length=10), nullable=True),
        sa.Column('conclusion', sa.Text(), nullable=True),
        sa.Column('token_divergences', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['fingerprint_a_id'], ['fingerprints.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['fingerprint_b_id'], ['fingerprints.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('fingerprint_a_id', 'fingerprint_b_id', name='uq_comparison_fingerprints')
    )
    op.create_index('idx_comparisons_fingerprint_a', 'comparisons', ['fingerprint_a_id'], unique=False)
    op.create_index('idx_comparisons_fingerprint_b', 'comparisons', ['fingerprint_b_id'], unique=False)
    op.create_index('idx_comparisons_js', 'comparisons', ['js_divergence'], unique=False)
    op.create_index(op.f('ix_comparisons_id'), 'comparisons', ['id'], unique=False)


def downgrade() -> None:
    op.drop_table('comparisons')
    op.drop_table('fingerprints')
    op.drop_table('probes')
    op.drop_table('models')
