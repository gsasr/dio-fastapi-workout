# Workout API | Desafio FastAPI da DIO

API assíncrona para organizar inscrições de atletas de uma competição de CrossFit. Uma inscrição associa o atleta a uma categoria e a um centro de treinamento. O projeto é uma implementação própria do [desafio da DIO](https://web.dio.me/lab/desenvolvendo-uma-api-assincrona-com-fastapi/learning/492efbc2-d5b5-41bf-b451-e1425bff8154?back=/play), inspirado na [Workout API de referência da DIO](https://github.com/digitalinnovationone/workout_api).

## Executar

Com o Docker Desktop em execução e o Docker Compose v2, rode na pasta do projeto:

```powershell
docker compose up --build --wait
```

O Compose inicializa o PostgreSQL, executa a migração do Alembic e inicia a API. Abra [Swagger UI](http://127.0.0.1:8000/docs) e [health check](http://127.0.0.1:8000/health). Se a porta 8000 estiver ocupada no Windows, configure `$env:WORKOUT_PORT = '8001'` antes de subir o Compose e use a porta 8001 no navegador.

O serviço usa uma senha padrão de laboratório e aceita somente conexões no loopback. Use dados fictícios. O campo `cpf` valida o formato de 11 dígitos, sem validar o dígito verificador.

## Explorar as rotas

| Operação | Rota | Dados |
| --- | --- | --- |
| Criar categoria | `POST /categorias/` | `{"nome":"Iniciante"}` |
| Criar centro | `POST /centros_treinamento/` | `{"nome":"Box Demo","endereco":"Rua Fictícia, 1","proprietario":"Equipe Demo"}` |
| Inscrever atleta | `POST /atletas/` | JSON abaixo |
| Listar atletas | `GET /atletas/?nome=ana&cpf=00000000001&limit=10&offset=0` | Nome parcial sem distinção de maiúsculas e CPF exato. Os filtros podem ser combinados. |
| Consultar atleta | `GET /atletas/{id}` | UUID retornado na inscrição. |

```json
{
  "nome": "Ana Demo",
  "cpf": "00000000001",
  "idade": 29,
  "peso": 71,
  "altura": 1.73,
  "sexo": "F",
  "categoria": {"nome": "Iniciante"},
  "centro_treinamento": {"nome": "Box Demo"}
}
```

A listagem usa `fastapi-pagination` e inclui `items`, `total`, `limit` e `offset`. Cada item contém somente `nome`, `centro_treinamento` e `categoria`. O PostgreSQL garante a unicidade do CPF mesmo quando dois pedidos chegam ao mesmo tempo. A repetição de CPF devolve HTTP `303` com `Já existe um atleta cadastrado com o cpf: 00000000001`, conforme o enunciado. Nomes repetidos em categorias e centros devolvem `409`. Referências inexistentes devolvem `404`.

## Verificar

```powershell
docker compose exec -T api python scripts/verificar.py
```

O roteiro cadastra dados fictícios e verifica por HTTP o filtro combinado, os campos da listagem, a paginação, a validação do payload e o comportamento sob tentativas concorrentes de cadastrar o mesmo CPF. Os dados do teste ficam no volume local do PostgreSQL.

Se a API não subir, rode `docker compose ps -a` e `docker compose logs migrate api`. Use `docker compose down` ao terminar. Os dados persistem no volume entre execuções.

## Aprendizado para o agente de onboarding

O mesmo desenho pode ser aplicado a pedidos de onboarding. Um schema valida o pedido, a persistência mantém seu estado e uma restrição de unicidade permite reconhecer reenvios concorrentes. O fluxo de aprovação humana fica para a evolução do agente.
