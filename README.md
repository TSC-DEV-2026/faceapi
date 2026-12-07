# Face API

API FastAPI de **identificação facial multi-tenant** autenticada por **API key por cliente**.

Projeto separado do app mobile/admin: sem login usuário/senha. Foco em:

1. **Enroll** — cliente envia foto(s) do funcionário uma vez (no grupo)  
2. **Identify** — cliente envia **só a foto do ponto** → pessoa | unknown (`/people/identify` ou `/people/identify/groups/{id}`)  

A busca **sempre** fica restrita ao tenant da API key. A rota por grupo restringe ainda mais.

## Banco de dados (nuvem)

Este projeto **não usa Postgres no Docker**. Aponte `DATABASE_URL` no `.env` para o Postgres hospedado. O nome do database na nuvem é o que estiver na URL (não precisa coincidir com o nome da pasta).

Exemplo:

```env
DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:5432/bufalo_face_api?sslmode=require
```

Senhas com `@`, `:`, `/` etc. precisam de **URL-encode**.

No VPS o mesmo `DATABASE_URL` continua sendo a conexão da API. O compose só abre `127.0.0.1:5436` como túnel até esse host, para o DBeaver. Na máquina de desenvolvimento:

```powershell
.\tunel-banco.ps1
```

Aí o banco fica em `127.0.0.1:5436`, com o usuário, a senha e o database da URL. Fechar a janela encerra o túnel.

## Setup

```powershell
cd c:\Dev\faceapi
copy .env.example .env
# edite ADMIN_API_KEY e DATABASE_URL (nuvem)

python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Swagger: http://localhost:8000/docs  
- ReDoc: http://localhost:8000/redoc  
- Health: http://localhost:8000/api/v1/health  

Site (página pública, sem login):

```powershell
cd frontend
npm install
npm run dev
```

Abra http://localhost:5177. O Vite encaminha `/docs`, `/redoc` e `/api` para a API em `localhost:8000`.

## Fluxo Git

A `main` não recebe push direto. A alteração nasce numa branch (`feat/`, `fix/`, `docs/` ou `chore/`), vira pull request e só entra na `main` no squash merge, depois de dois **Approve**: o verificador no código e quem testa no roteiro. O dono do código está em `.github/CODEOWNERS`.

## Autenticação

| Header | Uso |
|--------|-----|
| `X-Admin-Key` | Provisionar clientes (valor de `ADMIN_API_KEY` no `.env`) |
| `X-API-Key` | Todas as operações do tenant (enroll, identify, listar pessoas) |

Não há JWT nem usuário/senha. Uma key por cliente; o hash SHA-256 fica no banco — a key em claro só aparece **na criação**.

```powershell
python scripts\create_client.py --name "Acme RH"
# guarde a api_key impressa
```

## Fluxo do cliente

```
[Admin seu]  POST /admin/clients  →  api_key do tenant (+ grupo "Geral")
                 │
[Sistema cliente]  GET /groups  ·  POST /groups
                 │
[Sistema cliente]  POST /people/enroll/{group_id}
                 │
                 ▼
[App / catraca]   POST /people/identify  ou  POST /people/identify/groups/{group_id}
                 → matched + person_id / external_id  ou  unknown
```

### Exemplos curl

As imagens vão no JSON como **base64** (puro ou `data:image/jpeg;base64,...`).

**Enroll** (use o `group_id` retornado em `GET /groups`)

```powershell
# $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes("C:\fotos\maria.jpg"))
curl -X POST http://127.0.0.1:8000/api/v1/people/enroll/1 `
  -H "X-API-Key: fid_..." `
  -H "Content-Type: application/json" `
  -d "{\"external_id\":\"MAT-001\",\"name\":\"Maria Silva\",\"photos\":[\"$b64\"]}"
```

**Identify** (todos os grupos)

```powershell
curl -X POST http://127.0.0.1:8000/api/v1/people/identify `
  -H "X-API-Key: fid_..." `
  -H "Content-Type: application/json" `
  -d "{\"photo\":\"$b64\"}"
```

**Identify** (só um grupo)

```powershell
curl -X POST http://127.0.0.1:8000/api/v1/people/identify/groups/1 `
  -H "X-API-Key: fid_..." `
  -H "Content-Type: application/json" `
  -d "{\"photo\":\"$b64\"}"
```

No Swagger (`/docs`), use o body JSON dos schemas `EnrollRequest` / `IdentifyRequest`.

## Por que não fica lento com “milhares” de embeddings

- Identify **não** compara com a base global: só com `client_id` da key.  
- Embeddings já estão no Postgres; a request **não** reenvia fotos de perfil.  
- Cache em memória do registry por tenant (`registry_version`).  
- InsightFace carregado **uma vez** (singleton).  
- FAISS opcional se N ≥ 100 no tenant (`faiss-cpu` no requirements, comentado).

## Documentação

- [docs/API.md](docs/API.md) — contratos e códigos de erro  
- [docs/TESTES.md](docs/TESTES.md) — escopo de testes  
- [docs/HOSTINGER.md](docs/HOSTINGER.md) — Docker na Hostinger (`faceapi.zioncor.com.br`)  

## Testes automatizados (unitários, sem GPU/DB)

```powershell
cd c:\Dev\faceapi
.\.venv\Scripts\activate
pytest -q
```

## Estrutura

```
faceapi/
  main.py        # ponto de entrada (reexporta app)
  app/
    api/         # routes + dependencies
    core/        # config, security, logging, handlers
    models/
    schemas/
    services/
    repositories/
    db/
    face/        # InsightFace
  alembic/       # migrações (Postgres da nuvem)
  frontend/      # site público (Vite), porta 5177
  mobile/        # vazio
  docs/
  scripts/
  tests/
  deploy/db-tunnel/  # encaminha 127.0.0.1:5436 ao Postgres da DATABASE_URL
  Dockerfile
  docker-compose.yml  # API faceapi + site faceapi-web + túnel do banco
```

## Relação com ClockUp / bufalo_face_embed

`bufalo_face_embed` / ClockUp é a stack de ponto/web. **Esta** API (`faceapi`) é só identify por API key. No VPS: `/opt/faceapi` vs `/opt/clockup` — não misturar volumes Docker.
