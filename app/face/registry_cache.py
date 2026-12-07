"""Cache em memória do registry por client_id (+ grupo opcional)."""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.face.matcher import RegistryEntry

_lock = threading.Lock()
# (client_id, group_id|None) → (generation, registry)
_cache: dict[tuple[int, int | None], tuple[int, list[RegistryEntry]]] = {}


def invalidate(client_id: int) -> None:
    with _lock:
        for key in [k for k in _cache if k[0] == client_id]:
            _cache.pop(key, None)


def get(
    client_id: int,
    generation: int,
    group_id: int | None = None,
) -> list[RegistryEntry] | None:
    with _lock:
        hit = _cache.get((client_id, group_id))
        if hit is None:
            return None
        gen, registry = hit
        if gen != generation:
            return None
        return registry


def put(
    client_id: int,
    generation: int,
    registry: list[RegistryEntry],
    group_id: int | None = None,
) -> None:
    with _lock:
        _cache[(client_id, group_id)] = (generation, registry)
