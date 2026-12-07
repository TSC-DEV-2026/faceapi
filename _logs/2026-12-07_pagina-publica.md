# Log — página pública e dono do código

**Data:** 2026-12-07  
**Sessão:** site da Face API

---

## ✅ O que foi feito

- Página pública em `frontend/` com os mesmos textos de hoje: Face API, API no ar, identificação por API key, links Documentação e Health
- Sem login e sem menu
- Compose de produção ganha o container `faceapi-web`. A API continua no container `faceapi`
- `CODEOWNERS` e modelo de pull request, para a regra da `main` que exige code owner

## 📁 Arquivos criados

- `frontend/`, `mobile/.gitkeep`, `.github/CODEOWNERS`, `.github/pull_request_template.md`

## ✏️ Arquivos modificados

- `docker-compose.yml`, `README.md`, `docs/HOSTINGER.md`

## 🗑️ Arquivos removidos

- —

## 🔗 Dependências adicionadas

- React, Vite, TypeScript e Tailwind no site

## ⚠️ Decisões tomadas

- A API permanece na raiz do repositório. O container de produção já sobe assim e o Caddy aponta para `faceapi:8000`
- O HTML da raiz da API continua, até o Caddy passar a página para `faceapi-web`
- A página não usa sessão, então não há store de login nem cookie

## 🐛 Problemas encontrados e soluções

- —

## 📌 Pendências / próximos passos

- Depois do aceite, trocar o bloco do Caddy e subir `faceapi-web` no servidor
