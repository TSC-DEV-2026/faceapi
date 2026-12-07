from app.core.security import constant_time_equals, generate_api_key, hash_api_key


def test_generate_api_key_prefix():
    key = generate_api_key()
    assert key.startswith("fid_")
    assert len(key) > 20


def test_hash_deterministic():
    key = "fid_test_key"
    assert hash_api_key(key) == hash_api_key(key)
    assert hash_api_key(key) != hash_api_key(key + "x")


def test_constant_time_equals():
    assert constant_time_equals("abc", "abc")
    assert not constant_time_equals("abc", "abd")
