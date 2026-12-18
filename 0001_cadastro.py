"""Cria o cadastro de categorias, centros e atletas."""

from alembic import op
import sqlalchemy as sa

revision = '0001_cadastro'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'categorias',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('nome', sa.String(80), nullable=False),
        sa.UniqueConstraint('nome', name='uq_categorias_nome'),
    )
    op.create_table(
        'centros_treinamento',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('nome', sa.String(80), nullable=False),
        sa.Column('endereco', sa.String(160), nullable=False),
        sa.Column('proprietario', sa.String(100), nullable=False),
        sa.UniqueConstraint('nome', name='uq_centros_treinamento_nome'),
    )
    op.create_table(
        'atletas',
        sa.Column('id', sa.Uuid(), primary_key=True),
        sa.Column('nome', sa.String(100), nullable=False),
        sa.Column('cpf', sa.String(11), nullable=False),
        sa.Column('idade', sa.Integer(), nullable=False),
        sa.Column('peso', sa.Float(), nullable=False),
        sa.Column('altura', sa.Float(), nullable=False),
        sa.Column('sexo', sa.String(1), nullable=False),
        sa.Column('criado_em', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('categoria_id', sa.Uuid(), sa.ForeignKey('categorias.id'), nullable=False),
        sa.Column('centro_treinamento_id', sa.Uuid(), sa.ForeignKey('centros_treinamento.id'), nullable=False),
        sa.UniqueConstraint('cpf', name='uq_atletas_cpf'),
    )


def downgrade():
    op.drop_table('atletas')
    op.drop_table('centros_treinamento')
    op.drop_table('categorias')
