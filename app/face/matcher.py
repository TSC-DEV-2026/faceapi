"""Casamento por cosseno; FAISS opcional se N >= 100."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

FAISS_MIN_REGISTRY_SIZE = 100

try:
    import faiss  # type: ignore

    _FAISS_AVAILABLE = True
except Exception:  # noqa: BLE001
    faiss = None  # type: ignore[assignment]
    _FAISS_AVAILABLE = False


RegistryEntry = tuple[int, str, str, Sequence[float] | np.ndarray]
# (person_id, external_id, name, embedding)


def l2_normalize(vec: Sequence[float] | np.ndarray) -> np.ndarray:
    arr = np.asarray(vec, dtype=np.float32).ravel()
    norm = float(np.linalg.norm(arr))
    if norm <= 1e-12:
        raise ValueError("embedding com norma ~0")
    return arr / norm


@dataclass
class MatchResult:
    person_id: int | None
    external_id: str | None
    name: str | None
    cosine: float
    second_cosine: float | None
    margin_ok: bool


def _stack_normalized(registry: list[RegistryEntry]) -> np.ndarray:
    return np.stack([l2_normalize(emb) for _, _, _, emb in registry])


def _numpy_best(
    query: np.ndarray, registry: list[RegistryEntry]
) -> tuple[int, str, str, float, float | None]:
    q = l2_normalize(query)
    sims = _stack_normalized(registry) @ q
    order = np.argsort(sims)[::-1]
    best_idx = int(order[0])
    best_cosine = float(sims[best_idx])
    person_id, external_id, name, _ = registry[best_idx]
    second = float(sims[int(order[1])]) if len(order) > 1 else None
    return person_id, external_id, name, best_cosine, second


def _faiss_best(
    query: np.ndarray, registry: list[RegistryEntry]
) -> tuple[int, str, str, float, float | None]:
    q = l2_normalize(query).astype(np.float32)
    matrix = _stack_normalized(registry).astype(np.float32)
    index = faiss.IndexFlatIP(matrix.shape[1])
    index.add(matrix)
    k = min(2, len(registry))
    sims, idxs = index.search(q.reshape(1, -1), k)
    sims, idxs = sims[0], idxs[0]
    best_idx = int(idxs[0])
    person_id, external_id, name, _ = registry[best_idx]
    second = float(sims[1]) if k > 1 else None
    return person_id, external_id, name, float(sims[0]), second


def match_embeddings(
    query: Sequence[float] | np.ndarray,
    registry: list[RegistryEntry],
    threshold: float,
    margin: float = 0.05,
) -> MatchResult:
    if not registry:
        return MatchResult(
            person_id=None,
            external_id=None,
            name=None,
            cosine=-1.0,
            second_cosine=None,
            margin_ok=True,
        )

    use_faiss = _FAISS_AVAILABLE and len(registry) >= FAISS_MIN_REGISTRY_SIZE
    try:
        if use_faiss:
            person_id, external_id, name, cosine, second = _faiss_best(np.asarray(query), registry)
        else:
            person_id, external_id, name, cosine, second = _numpy_best(np.asarray(query), registry)
    except Exception:  # noqa: BLE001
        person_id, external_id, name, cosine, second = _numpy_best(np.asarray(query), registry)

    margin_ok = True if second is None else (cosine - second) >= margin
    if cosine < threshold or not margin_ok:
        return MatchResult(
            person_id=None,
            external_id=None,
            name=None,
            cosine=cosine,
            second_cosine=second,
            margin_ok=margin_ok,
        )
    return MatchResult(
        person_id=person_id,
        external_id=external_id,
        name=name,
        cosine=cosine,
        second_cosine=second,
        margin_ok=margin_ok,
    )
