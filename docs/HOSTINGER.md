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
git remote set-url origin https://github.com/TSC-DEV-2026/faceapi.git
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

Host público: `faceapi.zioncor.com.br` (o hífen em `face-api` saiu). O domínio ainda aponta o host inteiro para a API. Com o site em `faceapi-web`, o bloco passa a separar a página dos caminhos da API. Não aplique isto antes da imagem `faceapi-web` existir na rede:

```
faceapi.zioncor.com.br {
        encode gzip

        handle /api/* {
                reverse_proxy faceapi:8000
        }

        handle /docs* {
                reverse_proxy faceapi:8000
        }

        handle /redoc* {
                reverse_proxy faceapi:8000
        }

        handle /openapi.json {
                reverse_proxy faceapi:8000
        }

        handle {
                reverse_proxy faceapi-web:80
        }
}
```

Enquanto esse bloco não estiver no ar, `https://faceapi.zioncor.com.br/` continua na API (`faceapi:8000`). O container da API mantém o nome `faceapi`.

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

## Troca do clone `luizrfurt/faceapi` para `TSC-DEV-2026/faceapi`

O diretório `/opt/faceapi` no VPS ainda tem `origin` em `git@github.com:luizrfurt/faceapi.git`. Esse histórico não é o do repositório novo. `git pull` depois de trocar a URL não encaixa. O caminho é clonar de novo.

Isto fica. Não apagar:

| O quê | Onde |
|---|---|
| Pessoas, embeddings, clientes | Postgres externo, o host que já está em `DATABASE_URL`. Não criar outro banco e não apontar a API para um Postgres novo |
| `.env` | `/opt/faceapi/.env`. É a única cópia das chaves e da URL |
| Modelos buffalo_l | Volume `faceapi_insightface_models`, montado em `/root/.insightface`. A imagem `faceapi-faceapi` pode ser reconstruída. O volume não |

Não rodar `docker compose down -v`, `docker volume rm faceapi_insightface_models` nem mexer em `sistemaponto_insightface` ou `clockup_insightface_models`.

```bash
cp -a /opt/faceapi/.env /root/faceapi.env
cd /opt/faceapi
docker compose down
cd /opt
mv /opt/faceapi /opt/faceapi.old
git clone git@github.com:TSC-DEV-2026/faceapi.git /opt/faceapi
cp /root/faceapi.env /opt/faceapi/.env
chmod 600 /opt/faceapi/.env
cd /opt/faceapi
docker compose up -d --build
docker inspect faceapi --format '{{range .Mounts}}{{.Name}} {{.Destination}}{{"\n"}}{{end}}'
docker port faceapi-db-tunnel
```

O inspect precisa mostrar `faceapi_insightface_models /root/.insightface`. A porta do túnel precisa ser `127.0.0.1:5436->5432/tcp`.

Só então atualize o Caddy com o bloco da seção 4 e confira:

```bash
curl -s https://faceapi.zioncor.com.br/api/v1/health
curl -sI https://faceapi.zioncor.com.br
```

`/opt/faceapi.old` sai depois dessas duas conferências. O `.env` novo já está no clone. O volume não está dentro da pasta.

## Postgres pelo túnel `5436`

A API continua usando `DATABASE_URL` direto na nuvem. O container `faceapi-db-tunnel` escuta só em `127.0.0.1:5436` no VPS e encaminha o TCP para o mesmo host e a mesma porta dessa URL. Não há usuário, senha nem database novos.

Na máquina de desenvolvimento, `.\tunel-banco.ps1` abre o SSH até essa porta. No DBeaver: host `127.0.0.1`, porta `5436`, database e usuário os da `DATABASE_URL`, túnel SSH para o VPS (usuário `root`, porta `22`). SSL conforme a URL (hoje a URL de produção não pede `sslmode`).

## Instalação nova

```bash
mkdir -p /opt/faceapi
cd /opt/faceapi
git clone https://github.com/TSC-DEV-2026/faceapi.git .
cp .env.example .env
nano .env
chmod 600 .env
docker compose up -d --build
```

Caddy: o bloco de `faceapi.zioncor.com.br` da seção 4 (página em `faceapi-web:80`, API em `faceapi:8000`).

## Atualizar depois

```bash
cd /opt/faceapi
chmod +x deploy.sh   # só na primeira vez
./deploy.sh
```

O `deploy.sh` faz `git pull && docker compose up -d --build`. Nunca `down -v`.

## Notas

- Postgres do Zioncor **não** é o banco desta API. O banco desta API é o host de `DATABASE_URL`. A porta `5436` no VPS só encaminha até ele e não fica aberta na internet.
- Porta 8000 só via Caddy, não no host.
- Modelos de reconhecimento: volume `faceapi_insightface_models`. Reconstruir a imagem não baixa de novo enquanto o volume estiver montado.
- Se o Caddy não achar o container: `docker network inspect zioncor-prod_zioncor | grep faceapi`
