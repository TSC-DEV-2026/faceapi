"""
Cria um cliente via API admin (requer servidor no ar).

Uso:
  python scripts/create_client.py --name "Empresa X"

Lê ADMIN_API_KEY do .env automaticamente (mesmo valor que a API usa).
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Garante import do app/ e leitura do .env na raiz do projeto
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import httpx

from app.core.config import get_settings


def main() -> int:
    settings = get_settings()
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--base", default=os.environ.get("API_BASE_URL", "http://127.0.0.1:8004"))
    parser.add_argument(
        "--admin-key",
        default="",
        help="Se omitido, usa ADMIN_API_KEY do .env",
    )
    args = parser.parse_args()

    admin_key = (args.admin_key or settings.admin_api_key).strip()
    if not admin_key:
        print("ADMIN_API_KEY vazia no .env", file=sys.stderr)
        return 1

    r = httpx.post(
        f"{args.base.rstrip('/')}/api/v1/admin/clients",
        headers={"X-Admin-Key": admin_key},
        json={"name": args.name},
        timeout=30.0,
    )
    if r.status_code >= 400:
        print(r.status_code, r.text, file=sys.stderr)
        if r.status_code == 401:
            print(
                "Dica: use o mesmo ADMIN_API_KEY do arquivo .env "
                "(não o texto de exemplo SUA_ADMIN_API_KEY). "
                "Reinicie o uvicorn se alterou o .env com a API já no ar.",
                file=sys.stderr,
            )
        return 1
    data = r.json()
    print("Cliente criado:")
    print(f"  id:     {data['id']}")
    print(f"  slug:   {data['slug']}")
    print(f"  prefix: {data['api_key_prefix']}")
    print(f"  api_key (guarde agora): {data['api_key']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
