from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Categoria(Base):
    __tablename__ = 'categorias'
    __table_args__ = (UniqueConstraint('nome', name='uq_categorias_nome'),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    nome: Mapped[str] = mapped_column(String(80))


class CentroTreinamento(Base):
    __tablename__ = 'centros_treinamento'
    __table_args__ = (UniqueConstraint('nome', name='uq_centros_treinamento_nome'),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    nome: Mapped[str] = mapped_column(String(80))
    endereco: Mapped[str] = mapped_column(String(160))
    proprietario: Mapped[str] = mapped_column(String(100))


class Atleta(Base):
    __tablename__ = 'atletas'
    __table_args__ = (UniqueConstraint('cpf', name='uq_atletas_cpf'),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    nome: Mapped[str] = mapped_column(String(100))
    cpf: Mapped[str] = mapped_column(String(11))
    idade: Mapped[int]
    peso: Mapped[float]
    altura: Mapped[float]
    sexo: Mapped[str] = mapped_column(String(1))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    categoria_id: Mapped[UUID] = mapped_column(ForeignKey('categorias.id'))
    centro_treinamento_id: Mapped[UUID] = mapped_column(ForeignKey('centros_treinamento.id'))
    categoria: Mapped[Categoria] = relationship(lazy='raise')
    centro_treinamento: Mapped[CentroTreinamento] = relationship(lazy='raise')
