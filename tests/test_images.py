import base64

import pytest

from app.core.images import decode_base64_image

# JPEG mínimo 1x1 (válido o suficiente para decode base64 / sniffer)
_JPEG_1X1 = bytes(
    [
        0xFF,
        0xD8,
        0xFF,
        0xE0,
        0x00,
        0x10,
        0x4A,
        0x46,
        0x49,
        0x46,
        0x00,
        0x01,
        0x01,
        0x00,
        0x00,
        0x01,
        0x00,
        0x01,
        0x00,
        0x00,
        0xFF,
        0xD9,
    ]
)


def test_decode_raw_base64_jpeg():
    b64 = base64.b64encode(_JPEG_1X1).decode()
    data, filename, content_type = decode_base64_image(b64)
    assert data == _JPEG_1X1
    assert filename.endswith(".jpg")
    assert content_type == "image/jpeg"


def test_decode_data_url():
    b64 = base64.b64encode(_JPEG_1X1).decode()
    data, filename, content_type = decode_base64_image(f"data:image/jpeg;base64,{b64}")
    assert data == _JPEG_1X1
    assert content_type == "image/jpeg"
    assert filename.endswith(".jpg")


def test_decode_empty_raises():
    with pytest.raises(ValueError):
        decode_base64_image("   ")


def test_decode_invalid_raises():
    with pytest.raises(ValueError):
        decode_base64_image("@@@not-base64@@@")
