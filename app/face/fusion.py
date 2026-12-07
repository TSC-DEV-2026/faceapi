from __future__ import annotations

from typing import Sequence

import numpy as np

from app.face.matcher import l2_normalize


def fuse_embeddings(vectors: list[Sequence[float] | np.ndarray]) -> np.ndarray:
    if not vectors:
        raise ValueError("nenhum embedding para fundir")
    normalized = [l2_normalize(v) for v in vectors]
    mean = np.mean(np.stack(normalized), axis=0)
    return l2_normalize(mean)
