from __future__ import annotations

from typing import Any

import numpy as np

from app.face.insightface_app import get_face_app


def run_buffalo_l(image_bgr: np.ndarray) -> list[Any]:
    if image_bgr is None or image_bgr.size == 0:
        return []
    return list(get_face_app().get(image_bgr))


def largest_insight_face(faces: list[Any]) -> Any | None:
    if not faces:
        return None

    def area(f) -> float:
        bb = np.array(f.bbox, dtype=np.float32).ravel()[:4]
        x1, y1, x2, y2 = bb.tolist()
        return float(max(0.0, x2 - x1) * max(0.0, y2 - y1))

    return max(faces, key=area)
