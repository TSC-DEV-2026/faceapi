# Deploy Hostinger — faceapi (Docker + Caddy Zioncor)

Domínio: **https://faceapi.zioncor.com.br/**  
Pasta no VPS: **`/opt/faceapi`**  
Container: **`faceapi`**  
Proxy: Caddy do Zioncor → `reverse_proxy faceapi:8000`

O Caddy **não** lê a pasta `/opt`. Ele resolve o **nome do container** na rede Docker. Renomear a pasta sem mudar `container_name` no Compose deixa o Caddy apontando para o nome antigo.

> Não confundir com outras pastas em `/opt` (`clockup`, `workhub`, `zioncor`).

---

## Dados que não se perde nesta troca de pasta/container

| O quê | Onde | Não fazer |
|--------|------|-----------|
| Pessoas, embeddings, clientes | Postgres na nuvem (`DATABASE_URL`) | Não apague o database. Se renomeou, atualize o `.env` |
| Modelos InsightFace | Volume `faceapi_insightface_models` | Nunca `down -v` / `volume rm`. Não tocar em `clockup_insightface_models` |
| Chaves | `.env` na pasta do projeto | O `mv` da pasta leva o `.env` junto |

---

## Migração `/opt/bufalo_face_api` → `/opt/faceapi` (container parado)

Faça **com o container já em `stop`**. Não use `docker compose start` no nome antigo depois desta troca: o container novo se chama `faceapi`.

### 1) Remover o container antigo (volume fica)

```bash
cd /opt/bufalo_face_api
docker compose down          # SEM -v
docker volume ls | grep insightface
# Na migração inicial: bufalo-face-api_insightface_models
# Hoje: faceapi_insightface_models (não mexer em clockup_insightface_models)
```

### 2) Renomear a pasta

```bash
mv /opt/bufalo_face_api /opt/faceapi
cd /opt/faceapi
ls -la .env docker-compose.yml
```

Se o `origin` ainda for o repo antigo:

```bash
git remote set-url origin https://github.com/luizrfurt/faceapi.git
```

### 3) Compose com container `faceapi` e volume pinado

O `docker-compose.yml` precisa ter `container_name: faceapi` e o volume pinado:

```yaml
name: faceapi

services:
  faceapi:
    container_name: faceapi
    # ... resto igual ...

volumes:
  insightface_models:
    name: faceapi_insightface_models
```

Se o arquivo na VPS ainda disser `bufalo-face-api`, edite agora (`nano docker-compose.yml`) ou puxe o Git depois do push local.

Se você **renomeou o database na nuvem**, atualize `DATABASE_URL` no `.env` **antes** do `up`.

### 4) Caddy — só o reverse_proxy deste host

```bash
nano /opt/zioncor/zioncor-infra/caddy/Caddyfile
```

Host público: `faceapi.zioncor.com.br` (o hífen em `face-api` saiu). O `reverse_proxy` continua no container `faceapi`:

```
faceapi.zioncor.com.br {
        encode gzip
        reverse_proxy faceapi:8000
}
```

Os blocos `{$APP_DOMAIN}` e `{$API_DOMAIN}` não mudam.

```bash
cd /opt/zioncor/zioncor-infra
docker compose -f docker-compose.prod.yml --env-file .env.prod exec caddy caddy reload --config /etc/caddy/Caddyfile
```

Se o reload falhar:

```bash
docker compose -f docker-compose.prod.yml --env-file .env.prod restart caddy
```

### 5) Subir o stack novo (não é `start` no antigo)

```bash
cd /opt/faceapi
docker compose up -d --build
docker compose ps
docker inspect faceapi --format '{{range .Mounts}}{{.Name}} {{.Destination}}{{"\n"}}{{end}}'
# Esperado: faceapi_insightface_models /root/.insightface
```

Health:

```bash
docker exec faceapi python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health').read())"
curl -s https://faceapi.zioncor.com.br/api/v1/health
```

---

## Instalação nova

```bash
mkdir -p /opt/faceapi
cd /opt/faceapi
git clone https://github.com/luizrfurt/faceapi.git .
cp .env.example .env
nano .env
chmod 600 .env
docker compose up -d --build
```

Caddy: `reverse_proxy faceapi:8000`

## Atualizar depois

```bash
cd /opt/faceapi
chmod +x deploy.sh   # só na primeira vez
./deploy.sh
```

O `deploy.sh` faz `git pull && docker compose up -d --build`. Nunca `down -v`.

## Notas

- Postgres do Zioncor **não** é o banco desta API.
- Porta 8000 só via Caddy, não no host.
- Se o Caddy não achar o container: `docker network inspect zioncor-prod_zioncor | grep faceapi`
