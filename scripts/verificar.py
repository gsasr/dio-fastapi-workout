"""Verifica o contrato HTTP usando registros de teste descartáveis."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4


BASE = os.getenv('WORKOUT_TEST_URL', 'http://127.0.0.1:8000').rstrip('/')


class SemRedirecionamento(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def chamar(rota, dados=None):
    request = Request(
        BASE + rota, data=None if dados is None else json.dumps(dados).encode(),
        headers={'Content-Type': 'application/json'},
    )
    try:
        with build_opener(SemRedirecionamento()).open(request, timeout=10) as resposta:
            return resposta.status, json.load(resposta)
    except HTTPError as erro:
        with erro:
            return erro.code, json.load(erro)


def verificar():
    rodada = uuid4().hex[:12]
    nome = f'Atleta demo {rodada}'
    # Prefixo 000000 reserva o restante para identificadores fictícios deste laboratório.
    inicio = (int(rodada, 16) % 33333) * 3
    cpfs = [f'{inicio + indice:011d}' for indice in range(3)]
    categoria = {'nome': f'Categoria demo {rodada}'}
    centro = {'nome': f'Centro demo {rodada}', 'endereco': 'Rua Fictícia, 1', 'proprietario': 'Equipe Demo'}
    atleta = {
        'nome': nome, 'cpf': cpfs[0], 'idade': 29, 'peso': 71, 'altura': 1.73, 'sexo': 'F',
        'categoria': categoria, 'centro_treinamento': {'nome': centro['nome']},
    }

    assert chamar('/health') == (200, {'status': 'ok'})
    for rota, dados in [('/categorias/', categoria), ('/centros_treinamento/', centro)]:
        status, criado = chamar(rota, dados)
        assert status == 201, criado
        assert chamar(rota + criado['id']) == (200, criado)
        assert chamar(rota, dados)[0] == 409

    assert chamar('/atletas/', dict(atleta, categoria={'nome': f'Inexistente {rodada}'}))[0] == 404
    assert chamar('/atletas/', dict(atleta, cpf='invalido'))[0] == 422
    status, criado = chamar('/atletas/', atleta)
    assert status == 201, criado
    assert criado['cpf'] == cpfs[0]
    assert chamar('/atletas/' + criado['id']) == (200, criado)
    assert chamar('/atletas/', atleta) == (303, {'detail': f'Já existe um atleta cadastrado com o cpf: {cpfs[0]}'})

    assert chamar('/atletas/', dict(atleta, nome=f'{nome} B', cpf=cpfs[1]))[0] == 201
    concorrente = dict(atleta, nome=f'{nome} C', cpf=cpfs[2])
    with ThreadPoolExecutor(max_workers=2) as pool:
        a = pool.submit(chamar, '/atletas/', concorrente)
        b = pool.submit(chamar, '/atletas/', concorrente)
        assert sorted([a.result()[0], b.result()[0]]) == [201, 303]

    filtros = urlencode({'nome': nome.upper(), 'limit': 1, 'offset': 1})
    status, pagina = chamar('/atletas/?' + filtros)
    assert status == 200, pagina
    assert (pagina['total'], pagina['limit'], pagina['offset']) == (3, 1, 1)
    assert pagina['items'] == [{'nome': f'{nome} B', 'categoria': categoria['nome'], 'centro_treinamento': centro['nome']}]

    filtros = urlencode({'cpf': cpfs[0], 'nome': rodada})
    assert chamar('/atletas/?' + filtros)[1]['items'][0]['nome'] == nome
    assert chamar('/atletas/?' + urlencode({'cpf': cpfs[0], 'nome': 'sem correspondência'}))[1]['total'] == 0
    assert chamar('/atletas/?' + urlencode({'nome': f'{rodada}_%'}))[1]['total'] == 0
    assert chamar('/atletas/?limit=0')[0] == 422
    assert chamar('/atletas/?offset=-1')[0] == 422
    print('OK: cadastro, filtros combinados, paginação, resumo, validação, duplicidade e concorrência.')


if __name__ == '__main__':
    verificar()
