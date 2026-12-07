# Escopo de testes — Face API

Checklist para validar o serviço antes de liberar para um cliente.  
Marque cada item após executar.

---

## A. Unitários (já no repositório)

Rodar sem Postgres/InsightFace:

```powershell
cd c:\Dev\faceapi
.\.venv\Scripts\activate
pytest -q
```

| ID | Caso | Esperado |
|----|------|----------|
| U1 | `test_api_key` | gera `fid_…`, hash estável, compare digest |
| U2 | `test_fusion` | média L2 unitária; vazio levanta erro |
| U3 | `test_matcher` | aceita acima do threshold; registry vazio → unknown |
| U4 | isolamento no matcher | registry pré-filtrado decide o resultado |

---

## B. Infra / smoke

| ID | Caso | Como | Esperado |
|----|------|------|----------|
| B1 | Postgres nuvem | `DATABASE_URL` no `.env` aponta ao host; database `bufalo_face_api` existe | conexão ok (SSL se exigido) |
| B2 | Migrações | `alembic upgrade head` | tabelas `clients`, `groups`, `people`, `face_embeddings` no banco remoto |
| B3 | API sobe | `uvicorn app.main:app --port 8000` | `/` e `/docs` ok |
| B4 | Health | `GET /api/v1/health` | `database=ok`; `vision=ok` após 1º load |

---

## C. Admin / API key

| ID | Caso | Como | Esperado |
|----|------|------|----------|
| C1 | Admin sem key | `POST /admin/clients` sem header | 401 |
| C2 | Admin key errada | `X-Admin-Key: wrong` | 401 |
| C3 | Criar cliente | `scripts/create_client.py --name "..."` | 201 + `api_key` + `slug` gerado + grupo **Geral** criado |
| C4 | Nome repetido | criar de novo com mesmo name | 201 com slug sufixo (`…-2`) |
| C5 | Listar clientes | `GET /admin/clients` | lista **sem** `api_key` |
| C6 | Desativar cliente | deactivate + identify com a key | 401 |

---

## D. Grupos + Enroll (tenant)

Pré-requisito: `X-API-Key` válida; `GET /groups` para obter o `group_id`; 1–2 fotos com rosto frontal em **base64** no JSON.

| ID | Caso | Esperado |
|----|------|----------|
| D0 | Listar grupos | após criar cliente, `GET /groups` retorna ao menos **Geral** |
| D0b | Criar grupo | `POST /groups` com name → 201 + novo id |
| D1 | Enroll 1 foto | `POST /people/enroll/{id}` → 201; `ready=true` no GET /people |
| D1b | Activate | deactivate → identify unknown; activate → identify matched |
| D2 | Enroll multi-foto | 201; fusão sem erro |
| D3 | Mesmo `external_id` no **mesmo** grupo | atualiza embedding; `registry_version` sobe |
| D3b | Mesmo `external_id` em **outro** grupo | cria pessoa nova (não sobrescreve a do outro grupo) |
| D4 | Foto sem rosto | 400 |
| D5 | Sem `X-API-Key` | 401 |
| D6 | base64 inválido / payload vazio | 400 |
| D7 | `group_id` de outro cliente | 404 |

---

## E. Identify (tenant) — núcleo do produto

| ID | Caso | Esperado |
|----|------|----------|
| E1 | Foto da pessoa enrollada | `matched=true`, `external_id` correto, `base_size` = N do tenant |
| E1b | `POST /people/identify/groups/{id}` | busca só no grupo; `base_size` = N do grupo |
| E1c | `POST /people/identify` | busca na base inteira do cliente |
| E2 | Foto de desconhecido | `matched=false`, ids null |
| E3 | Sem rosto na captura | 400 |
| E4 | Threshold alto artificial | pode virar unknown mesmo com a pessoa certa |
| E5 | Uma única request | não precisa enviar foto de perfil de novo |

---

## F. Isolamento multi-tenant (crítico)

| ID | Caso | Como | Esperado |
|----|------|------|----------|
| F1 | Dois clientes | criar `acme` e `beta`; enroll Ana só em acme | identify com key **beta** → unknown |
| F2 | Identify acme | foto da Ana + key acme | matched Ana |
| F3 | `base_size` | acme com 2 pessoas, beta com 50 | resposta acme mostra `base_size=2` (não 52) |
| F4 | Key de A em enroll de B | impossível — key fixa o `client_id` | pessoa nunca “vaza” de tenant |

---

## G. Performance / não-bloqueio (manual)

| ID | Caso | Esperado |
|----|------|----------|
| G1 | 10 identifies sequenciais no mesmo tenant | sem travar o processo; latência dominada pelo InsightFace |
| G2 | Enroll não exige 2ª chamada “process” | embedding pronto na resposta do enroll |
| G3 | Após enroll, identify imediato | cache invalidado (`registry_version`); vê a pessoa nova |
| G4 | Tenant com 10 vs 500 embeddings | 10 permanece rápido; busca só no próprio N |

---

## H. Regressão de modelo

| ID | Caso | Esperado |
|----|------|----------|
| H1 | Settings | `embedding_dim=512`, `w600k_r50` / `buffalo_l` |
| H2 | Troca de modelo (se um dia mudar) | re-enroll obrigatório documentado |

---

## Ordem sugerida de execução

1. A (pytest)  
2. B1–B4  
3. C1–C5  
4. D1–D3 + E1–E2  
5. F1–F3 (prova do isolamento)  
6. G1–G3  

## Evidências a guardar

- Resposta JSON do identify com `base_size`  
- Print da `api_key` só em ambiente seguro (não commitar)  
- Print do pytest  
- Screenshot ou log do `/health` com `vision=ok`
