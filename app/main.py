from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.api.routes import api_router
from app.core.config import get_settings
from app.core.handlers import register_exception_handlers
from app.core.logger import configure_logging, get_logger
from app.core.middleware import RequestLoggingMiddleware

settings = get_settings()
configure_logging()
logger = get_logger("app")

_ROOT_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Face API</title>
  <style>
    body { margin: 0; min-height: 100vh; display: grid; place-items: center;
      font-family: system-ui, sans-serif; background: #0f1419; color: #e7ecf1; }
    main { max-width: 28rem; padding: 2rem; border-radius: 12px;
      background: #1a222c; border: 1px solid #2a3542; }
    h1 { margin: 0 0 0.35rem; font-size: 1.35rem; }
    .ok { color: #3dd68c; font-weight: 600; margin: 0 0 1rem; }
    p { margin: 0 0 1rem; color: #9aa7b5; line-height: 1.45; }
    a { color: #6cb6ff; }
  </style>
</head>
<body>
  <main>
    <h1>Face API</h1>
    <p class="ok">API no ar</p>
    <p>Identificação facial por API key.</p>
    <p><a href="/docs">Documentação</a> · <a href="/api/v1/health">Health</a></p>
  </main>
</body>
</html>
"""


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if settings.admin_api_key.startswith("change-me"):
        logger.warning("ADMIN_API_KEY ainda é o valor de exemplo. Troque antes de produção.")
    try:
        from app.face.insightface_app import get_face_app

        get_face_app()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Falha ao carregar motor facial no startup: %s", exc)
    yield


app = FastAPI(
    title="Face API",
    description=(
        "API de identificação facial. "
        "Autenticação por X-API-Key (cliente) ou X-Admin-Key (administração). "
        "Cadastre pessoas com fotos e identifique com uma foto por vez."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    swagger_ui_parameters={"persistAuthorization": True},
)

origins = settings.cors_origin_list
allow_origins = ["*"] if "*" in origins else origins
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=allow_origins != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
register_exception_handlers(app)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def root():
    return _ROOT_HTML
