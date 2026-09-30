"""Tests for writing generated images, including WebP encoding."""

import base64
import shutil

import pytest

from gen_image.image_io import save_image

# 1x1 red PNG
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="
)


def test_png_path_writes_bytes_unchanged(tmp_path):
    out = save_image(PNG, tmp_path / "a" / "img.png")
    assert out.read_bytes() == PNG


@pytest.mark.skipif(shutil.which("cwebp") is None, reason="cwebp not installed")
def test_webp_path_encodes_webp(tmp_path):
    out = save_image(PNG, tmp_path / "img.webp")
    header = out.read_bytes()[:12]
    assert header[:4] == b"RIFF" and header[8:12] == b"WEBP"


def test_webp_without_cwebp_fails_with_fix(tmp_path, monkeypatch):
    monkeypatch.setattr("gen_image.image_io.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="brew install webp"):
        save_image(PNG, tmp_path / "img.webp")
    assert not (tmp_path / "img.webp").exists()
