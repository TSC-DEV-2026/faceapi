"""Decode de imagens enviadas em base64 (JSON). Não persiste o base64."""

from __future__ import annotations

import base64
import binascii
import re

_DATA_URL_RE = re.compile(
    r"^data:(image/(?:jpeg|jpg|png|webp|bmp));base64,(.+)$",
    re.IGNORECASE | re.DOTALL,
)

_EXT = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/bmp": ".bmp",
}


def decode_base64_image(value: str) -> tuple[bytes, str, str]:
    """
    Retorna (bytes, filename, content_type).

    Aceita:
    - base64 puro
    - data URL: data:image/jpeg;base64,/9j/...
    """
    raw = (value or "").strip()
    if not raw:
        raise ValueError("base64 vazio")

    content_type = "image/jpeg"
    payload = raw
    match = _DATA_URL_RE.match(raw)
    if match:
        content_type = match.group(1).lower()
        if content_type == "image/jpg":
            content_type = "image/jpeg"
        payload = match.group(2).strip()
    elif "," in raw and raw.lower().startswith("data:"):
        raise ValueError("data URL de imagem inválida (use image/jpeg|png|webp|bmp)")

    # remove whitespace/newlines comuns em JSON
    payload = re.sub(r"\s+", "", payload)
    try:
        data = base64.b64decode(payload, validate=False)
    except binascii.Error as exc:
        raise ValueError("base64 inválido") from exc

    if not data:
        raise ValueError("imagem vazia após decode")

    # sniffer simples se veio base64 puro
    if not match:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            content_type = "image/png"
        elif data[:2] == b"\xff\xd8":
            content_type = "image/jpeg"
        elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            content_type = "image/webp"
        elif data[:2] == b"BM":
            content_type = "image/bmp"

    ext = _EXT.get(content_type, ".jpg")
    return data, f"photo{ext}", content_type
