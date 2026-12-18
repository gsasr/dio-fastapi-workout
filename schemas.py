from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


Nome = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
CPF = Annotated[str, StringConstraints(pattern=r'^[0-9]{11}$')]


class CategoriaIn(BaseModel):
    nome: Nome


class CategoriaOut(CategoriaIn):
    model_config = ConfigDict(from_attributes=True)
    id: UUID


class CentroIn(BaseModel):
    nome: Nome
    endereco: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    proprietario: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class CentroOut(CentroIn):
    model_config = ConfigDict(from_attributes=True)
    id: UUID


class ReferenciaPorNome(BaseModel):
    nome: Nome


class AtletaIn(BaseModel):
    nome: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    cpf: CPF
    idade: Annotated[int, Field(gt=0, le=130)]
    peso: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    altura: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    sexo: Literal['F', 'M', 'X']
    categoria: ReferenciaPorNome
    centro_treinamento: ReferenciaPorNome


class AtletaOut(AtletaIn):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    criado_em: datetime
    categoria: CategoriaOut
    centro_treinamento: CentroOut


class AtletaResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    nome: str
    centro_treinamento: str
    categoria: str
