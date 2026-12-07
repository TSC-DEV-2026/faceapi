"""API keys: geração e hash SHA-256 (lookup O(1) por hash único)."""

from __future__ import annotations

import hashlib
import hmac
import secrets


def generate_api_key() -> str:
    """Gera uma API key. Prefixo `fid_` (formato já emitido aos clientes)."""
    return f"fid_{secrets.token_urlsafe(32)}"


def hash_api_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))
