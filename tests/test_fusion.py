import numpy as np
import pytest

from app.face.fusion import fuse_embeddings
from app.face.matcher import l2_normalize


def test_fuse_mean_of_normalized():
    a = l2_normalize([1.0, 0.0, 0.0])
    b = l2_normalize([0.0, 1.0, 0.0])
    fused = fuse_embeddings([a, b])
    assert abs(float(np.linalg.norm(fused)) - 1.0) < 1e-5
    # média normalizada aponta para (~0.707, ~0.707)
    assert fused[0] > 0.5 and fused[1] > 0.5


def test_fuse_empty_raises():
    with pytest.raises(ValueError):
        fuse_embeddings([])
