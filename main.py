from contextlib import asynccontextmanager
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi_pagination import LimitOffsetPage, LimitOffsetParams, add_pagination
from fastapi_pagination.ext.sqlalchemy import apaginate
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from workout.database import engine, get_session
from workout.models import Atleta, Categoria, CentroTreinamento
from workout.schemas import (
    CPF, AtletaIn, AtletaOut, AtletaResumo, CategoriaIn, CategoriaOut, CentroIn, CentroOut,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(title='Workout API · Desafio DIO', lifespan=lifespan)
Session = Annotated[AsyncSession, Depends(get_session)]


async def salvar(session: AsyncSession, registro, erro_duplicado: HTTPException) -> None:
    session.add(registro)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        sqlstate = getattr(exc.orig, 'sqlstate', None)
        if sqlstate == '23505':
            raise erro_duplicado from exc
        if sqlstate in {'23502', '23503', '23514'}:
            raise HTTPException(409, 'Os dados conflitam com as restrições do cadastro.') from exc
        raise


@app.get('/health', include_in_schema=False)
async def health(session: Session):
    try:
        await session.execute(text('SELECT 1'))
    except SQLAlchemyError as exc:
        raise HTTPException(503, 'Banco indisponível.') from exc
    return {'status': 'ok'}


@app.post('/categorias/', response_model=CategoriaOut, status_code=201, tags=['categorias'])
async def criar_categoria(dados: CategoriaIn, session: Session):
    categoria = Categoria(**dados.model_dump())
    await salvar(session, categoria, HTTPException(409, 'Já existe uma categoria com esse nome.'))
    return categoria


@app.get('/categorias/', response_model=list[CategoriaOut], tags=['categorias'])
async def listar_categorias(session: Session):
    return (await session.scalars(select(Categoria).order_by(Categoria.nome))).all()


@app.get('/categorias/{id}', response_model=CategoriaOut, tags=['categorias'])
async def consultar_categoria(id: UUID, session: Session):
    categoria = await session.get(Categoria, id)
    if categoria is None:
        raise HTTPException(404, 'Categoria não encontrada.')
    return categoria


@app.post('/centros_treinamento/', response_model=CentroOut, status_code=201, tags=['centros'])
async def criar_centro(dados: CentroIn, session: Session):
    centro = CentroTreinamento(**dados.model_dump())
    await salvar(session, centro, HTTPException(409, 'Já existe um centro com esse nome.'))
    return centro


@app.get('/centros_treinamento/', response_model=list[CentroOut], tags=['centros'])
async def listar_centros(session: Session):
    return (await session.scalars(select(CentroTreinamento).order_by(CentroTreinamento.nome))).all()


@app.get('/centros_treinamento/{id}', response_model=CentroOut, tags=['centros'])
async def consultar_centro(id: UUID, session: Session):
    centro = await session.get(CentroTreinamento, id)
    if centro is None:
        raise HTTPException(404, 'Centro de treinamento não encontrado.')
    return centro


@app.post(
    '/atletas/', response_model=AtletaOut, status_code=201, tags=['atletas'],
    responses={303: {'description': 'CPF já cadastrado, conforme o desafio da DIO.'}},
)
async def criar_atleta(dados: AtletaIn, session: Session):
    categoria = await session.scalar(select(Categoria).where(Categoria.nome == dados.categoria.nome))
    if categoria is None:
        raise HTTPException(404, 'Categoria não encontrada.')
    centro = await session.scalar(
        select(CentroTreinamento).where(CentroTreinamento.nome == dados.centro_treinamento.nome)
    )
    if centro is None:
        raise HTTPException(404, 'Centro de treinamento não encontrado.')
    atleta = Atleta(
        **dados.model_dump(exclude={'categoria', 'centro_treinamento'}),
        categoria=categoria,
        centro_treinamento=centro,
    )
    await salvar(session, atleta, HTTPException(303, f'Já existe um atleta cadastrado com o cpf: {dados.cpf}'))
    return atleta


@app.get('/atletas/', response_model=LimitOffsetPage[AtletaResumo], tags=['atletas'])
async def listar_atletas(
    session: Session,
    params: Annotated[LimitOffsetParams, Depends()],
    nome: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    cpf: Annotated[CPF | None, Query()] = None,
):
    consulta = (
        select(Atleta.nome, CentroTreinamento.nome.label('centro_treinamento'), Categoria.nome.label('categoria'))
        .join(Atleta.centro_treinamento)
        .join(Atleta.categoria)
        .order_by(Atleta.nome, Atleta.id)
    )
    if nome is not None:
        consulta = consulta.where(Atleta.nome.icontains(nome, autoescape=True))
    if cpf is not None:
        consulta = consulta.where(Atleta.cpf == cpf)
    return await apaginate(session, consulta, params=params, unwrap_mode='no-unwrap')


@app.get('/atletas/{id}', response_model=AtletaOut, tags=['atletas'])
async def consultar_atleta(id: UUID, session: Session):
    atleta = await session.get(Atleta, id, options=[selectinload(Atleta.categoria), selectinload(Atleta.centro_treinamento)])
    if atleta is None:
        raise HTTPException(404, 'Atleta não encontrado.')
    return atleta


add_pagination(app)
