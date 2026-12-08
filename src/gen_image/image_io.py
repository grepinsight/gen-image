"""Write generated image bytes to disk in the format the output path asks for.

Providers return PNG (or JPEG) bytes. A `.webp` output path is encoded with `cwebp`,
because WebP is ~80% smaller and keeps the Obsidian vault light for Sync.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

WEBP_QUALITY = 82

# Leading bytes that identify what was really written, whatever the file is called.
_SIGNATURES = (
    (b"\x89PNG\r\n\x1a\n", "png"),
    (b"\xff\xd8\xff", "jpeg"),
)


def detect_format(path: Path) -> str:
    """The image format of the bytes on disk: "png", "jpeg", "webp" or "unknown".

    Gemini returns JPEG bytes that are saved under a `.png` name, so the
    extension is not evidence.
    """
    with path.open("rb") as handle:
        head = handle.read(12)
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    return next((name for magic, name in _SIGNATURES if head.startswith(magic)), "unknown")


def save_image(data: bytes, output_path: Path) -> Path:
    """Save provider image bytes to `output_path`, converting to WebP for a .webp path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() != ".webp":
        output_path.write_bytes(data)
        return output_path

    cwebp = shutil.which("cwebp")
    if cwebp is None:
        raise RuntimeError(
            "gen-image: a .webp output needs the `cwebp` encoder. "
            "Install it with `brew install webp`, or pass a .png output path."
        )
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp.write(data)
        src = Path(tmp.name)
    try:
        result = subprocess.run(
            [
                cwebp,
                "-quiet",
                "-q",
                str(WEBP_QUALITY),
                "-metadata",
                "none",
                str(src),
                "-o",
                str(output_path),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0 or not output_path.exists():
            raise RuntimeError(
                f"gen-image: cwebp could not encode {output_path.name}: "
                f"{result.stderr.strip() or 'unknown error'}"
            )
    finally:
        src.unlink(missing_ok=True)
    return output_path
