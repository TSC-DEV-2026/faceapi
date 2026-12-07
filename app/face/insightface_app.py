"""Motor InsightFace buffalo_l — singleton para latência estável."""

from __future__ import annotations

import os
import time
from typing import Any

_face_app: Any | None = None


def _use_cuda() -> bool:
    """CUDA só se BUFALO_USE_CUDA=1 e sem BUFALO_FORCE_CPU. Default = CPU."""
    if os.environ.get("BUFALO_FORCE_CPU", "1").lower() in ("1", "true", "yes"):
        return False
    return os.environ.get("BUFALO_USE_CUDA", "").lower() in ("1", "true", "yes")


def _ctx_id() -> int:
    if not _use_cuda():
        return -1
    return int(os.environ.get("BUFALO_CTX_ID", "0"))


def _det_size() -> tuple[int, int]:
    # 320 usa menos RAM/CPU; 640 é o default do InsightFace (mais preciso).
    raw = int(os.environ.get("BUFALO_DET_SIZE", "320"))
    raw = max(160, min(raw, 640))
    return (raw, raw)


def is_face_app_ready() -> bool:
    return _face_app is not None


def get_face_app():
    global _face_app
    if _face_app is not None:
        return _face_app

    from insightface.app import FaceAnalysis

    ctx = _ctx_id()
    det = _det_size()
    providers = ["CUDAExecutionProvider", "CPUExecutionProvider"] if ctx >= 0 else ["CPUExecutionProvider"]

    from app.core.logger import get_logger

    logger = get_logger("app.face")
    logger.info("carregando buffalo_l providers=%s ctx_id=%s det_size=%s", providers, ctx, det)
    t0 = time.perf_counter()
    app = FaceAnalysis(name="buffalo_l", providers=providers)
    app.prepare(ctx_id=ctx, det_size=det)
    _face_app = app
    logger.info("buffalo_l pronto em %.1fs", time.perf_counter() - t0)
    return _face_app
