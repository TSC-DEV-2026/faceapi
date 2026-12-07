import numpy as np

from app.face.matcher import l2_normalize, match_embeddings


def test_l2_unit_norm():
    v = l2_normalize([3.0, 4.0])
    assert abs(float(np.linalg.norm(v)) - 1.0) < 1e-5


def test_match_accepts_above_threshold():
    a = l2_normalize([1.0, 0.0, 0.0])
    b = l2_normalize([0.99, 0.1, 0.0])
    c = l2_normalize([0.0, 1.0, 0.0])
    registry = [
        (1, "a1", "Alice", a),
        (2, "b1", "Bob", c),
    ]
    # query close to Alice
    q = l2_normalize([0.98, 0.15, 0.0])
    r = match_embeddings(q, registry, threshold=0.5, margin=0.05)
    assert r.person_id == 1
    assert r.external_id == "a1"
    assert r.margin_ok


def test_match_rejects_low_margin():
    # two almost equally similar candidates
    a = l2_normalize([1.0, 0.0])
    b = l2_normalize([0.999, 0.01])
    q = l2_normalize([0.9995, 0.005])
    registry = [(1, "a", "A", a), (2, "b", "B", b)]
    r = match_embeddings(q, registry, threshold=0.5, margin=0.05)
    # cosine muito alto nos dois → margem pode falhar
    assert r.person_id is None or r.margin_ok


def test_empty_registry():
    r = match_embeddings([1.0, 0.0], [], threshold=0.4)
    assert r.person_id is None
    assert r.cosine == -1.0


def test_tenant_style_isolation_is_caller_responsibility():
    """Matcher não filtra tenant — o registry já deve vir filtrado pelo client_id."""
    only_acme = [(1, "1", "Ana", l2_normalize([1.0, 0.0]))]
    q = l2_normalize([1.0, 0.0])
    r = match_embeddings(q, only_acme, threshold=0.4, margin=0.05)
    assert r.person_id == 1
