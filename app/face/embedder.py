from __future__ import annotations

import numpy as np

from app.face.pipeline import largest_insight_face, run_buffalo_l


def _l2_normalize(vec: np.ndarray) -> np.ndarray:
    n = float(np.linalg.norm(vec))
    if n <= 1e-12:
        raise ValueError("embedding com norma ~0")
    return (vec / n).astype(np.float32)


def embedding_from_bgr(image_bgr: np.ndarray) -> np.ndarray:
    faces = run_buffalo_l(image_bgr)
    face = largest_insight_face(faces)
    if face is None:
        raise ValueError("nenhum rosto detectado")

    emb = getattr(face, "normed_embedding", None)
    if emb is None:
        emb = np.array(face.embedding, dtype=np.float32).ravel()
    else:
        emb = np.array(emb, dtype=np.float32).ravel()
    return _l2_normalize(emb)


def embedding_from_bytes(photo_bytes: bytes) -> np.ndarray:
    import cv2

    buf = np.frombuffer(photo_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError("imagem inválida")
    return embedding_from_bgr(bgr)
