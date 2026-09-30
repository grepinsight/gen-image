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
