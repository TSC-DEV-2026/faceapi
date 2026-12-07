# Log — túnel do Postgres na 5436

**Data:** 2026-12-07  
**Sessão:** troca do repositório no servidor

---

## ✅ O que foi feito

- O compose ganha `faceapi-db-tunnel`, escutando só em `127.0.0.1:5436` e encaminhando para o host de `DATABASE_URL`
- Documentada a troca do clone `luizrfurt/faceapi` pelo `TSC-DEV-2026/faceapi` sem apagar o `.env`, o banco externo nem o volume `faceapi_insightface_models`
- `tunel-banco.ps1` abre o SSH dessa porta na máquina de desenvolvimento

## 📁 Arquivos criados

- `deploy/db-tunnel/`, `tunel-banco.ps1`, `.gitattributes`

## ✏️ Arquivos modificados

- `docker-compose.yml`, `.env.example`, `README.md`, `docs/HOSTINGER.md`

## 🗑️ Arquivos removidos

- —

## 🔗 Dependências adicionadas

- Imagem Alpine com `socat`, só no túnel

## ⚠️ Decisões tomadas

- A API continua na `DATABASE_URL`. O túnel não cria Postgres
- Os modelos buffalo_l ficam no volume já montado em `/root/.insightface`. A imagem da API pode ser reconstruída
- O `git pull` no clone antigo não serve: o histórico do GitHub novo é outro. A troca no VPS é um clone novo, depois do aceite

## 🐛 Problemas encontrados e soluções

- —

## 📌 Pendências / próximos passos

- Depois do aceite: guardar o `.env`, `docker compose down` sem `-v`, clonar de novo, subir o compose e o bloco novo do Caddy
