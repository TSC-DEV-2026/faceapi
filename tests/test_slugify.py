from app.services.client_service import _slugify


def test_slugify_basic():
    assert _slugify("Acme RH") == "acme-rh"


def test_slugify_accents():
    assert _slugify("Empresa São Paulo") == "empresa-sao-paulo"


def test_slugify_emptyish():
    assert _slugify("!!!") == "client"
