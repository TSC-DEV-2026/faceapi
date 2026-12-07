# API — Face API

Base URL: `/api/v1`  
Formato de imagem: **JSON + base64** (puro ou data URL `data:image/jpeg;base64,...`).

## Headers

| Header | Obrigatório | Descrição |
|--------|-------------|-----------|
| `X-Admin-Key` | Rotas `/admin/*` | Chave de administração |
| `X-API-Key` | Rotas do cliente | Key `fid_…` emitida na criação do cliente |

## Endpoints

### `GET /health`

Verifica se a API está operacional.

**200**

```json
{ "status": "ok", "database": "ok", "vision": "ok" }
```

**503** se o serviço estiver indisponível.

---

### Admin

#### `POST /admin/clients`

Cria um cliente. A `api_key` completa **só aparece nesta resposta**.  
Também cria automaticamente um grupo padrão chamado **Geral**.

```json
{
  "name": "Acme RH"
}
```

O `slug` é gerado a partir do nome (ex.: `acme-rh`). Se já existir, recebe sufixo (`acme-rh-2`, …).  
O limiar de match usa o padrão do servidor (`match_threshold` na resposta vem `null`).

**201** — inclui `api_key`, `api_key_prefix`, `id`, `slug`.  
**401** — admin key inválida.

#### `GET /admin/clients`

Lista os clientes (sem revelar a key).

#### `POST /admin/clients/{id}/deactivate` · `…/activate`

Desativa ou reativa o cliente. Cliente inativo recebe 401 nas rotas com `X-API-Key`.

#### `POST /admin/clients/{id}/rotate-key`

Gera uma nova API key e invalida a anterior.

---

### Grupos (cliente)

#### `GET /groups`

Lista os grupos do cliente autenticado.

**200**

```json
{
  "items": [
    { "id": 1, "client_id": 3, "name": "Geral", "slug": "geral", "created_at": "..." }
  ],
  "total": 1
}
```

#### `POST /groups`

Cria um novo grupo para o cliente.

```json
{
  "name": "Turno Manhã"
}
```

**201** — dados do grupo (`id`, `slug`, …).

---

### Pessoas (cliente)

#### `GET /people`

Lista as pessoas cadastradas neste cliente (inclui `group_id`).

#### `POST /people/enroll/{group_id}`

Cadastra ou atualiza uma pessoa **no grupo** indicado na URL.

```json
{
  "external_id": "MAT-001",
  "name": "Maria Silva",
  "photos": [
    "/9j/4AAQSkZJRgABAQ...",
    "data:image/jpeg;base64,/9j/4AAQ..."
  ]
}
```

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `external_id` | string | ID estável no sistema do cliente (ex.: matrícula) |
| `name` | string | Nome exibido no identify |
| `photos` | string[] | Uma ou mais imagens em base64 (ou data URL) |

A pessoa fica vinculada ao `client_id` da API key **e** ao `group_id` da URL.  
O `external_id` é único **dentro do grupo** (o mesmo id pode existir em grupos diferentes como pessoas distintas).  
Reenviar o mesmo `external_id` **no mesmo grupo** atualiza nome e embedding.

**201** — dados da pessoa (`ready` indica se o cadastro facial está pronto; inclui `group_id`)  
**400** — imagem inválida ou sem rosto utilizável  
**401** — API key inválida  
**404** — grupo inexistente ou de outro cliente

#### `POST /people/identify`

Identifica na **base inteira** do cliente (todos os grupos).

```json
{
  "photo": "/9j/4AAQSkZJRgABAQ..."
}
```

#### `POST /people/identify/groups/{group_id}`

Identifica **somente** entre pessoas ativas do grupo da URL.

Body igual ao identify geral (`photo`).

**200**

```json
{
  "matched": true,
  "person_id": 12,
  "external_id": "MAT-001",
  "name": "Maria Silva",
  "score": 0.62,
  "second_score": 0.31,
  "margin_ok": true,
  "threshold": 0.4,
  "client_id": 3,
  "group_id": 1,
  "base_size": 10
}
```

Em `/people/identify` (todos), `group_id` na resposta vem `null`.  
Se não houver correspondência: `matched: false`, com `person_id` / `external_id` / `name` nulos.

**400** — imagem inválida ou sem rosto utilizável.  
**404** — grupo inexistente ou de outro cliente (rota por grupo).

#### `POST /people/{person_id}/deactivate`

Desativa a pessoa. Ela deixa de ser considerada nas identificações.

#### `POST /people/{person_id}/activate`

Reativa a pessoa. Ela volta a ser considerada nas identificações.

---

### Logs (admin)

#### `GET /admin/logs`

Lista o histórico de **enroll** e **identify** (somente `X-Admin-Key`). Mais recentes primeiro.

Query opcional:

| Param | Descrição |
|-------|-----------|
| `client_id` | Filtrar por cliente |
| `action` | `enroll` ou `identify` |
| `limit` | 1–200 (default 50) |
| `offset` | paginação |

Cada registro traz quem chamou (`client_slug`, `api_key_prefix`), grupo, pessoa envolvida, scores do match (`score`, `second_score`, `margin_ok`, `threshold`, `base_size`) e um `detail` legível.

**200**

```json
{
  "items": [
    {
      "id": 10,
      "client_id": 3,
      "client_slug": "acme-rh",
      "api_key_prefix": "fid_abc12345",
      "action": "identify",
      "group_id": 1,
      "person_id": 12,
      "external_id": "MAT-001",
      "person_name": "Maria Silva",
      "matched": true,
      "score": 0.62,
      "second_score": 0.31,
      "margin_ok": true,
      "threshold": 0.4,
      "base_size": 10,
      "status": "ok",
      "detail": "match Maria Silva score=0.6200",
      "created_at": "..."
    }
  ],
  "total": 1
}
```

**401** — admin key inválida.

---

## Isolamento por cliente e grupo

Cada `X-API-Key` enxerga **somente** as pessoas e grupos daquele cliente.  
A rota `/people/identify/groups/{group_id}` restringe a busca àquele grupo.
