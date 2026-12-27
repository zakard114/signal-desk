"""Crop Ops overlay card and normalize PNGs for README table cells."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OPS = ROOT / "docs" / "images" / "ops"
TARGET_W = 1080
NAMES = ("ops-inspector.png", "ops-log.png", "ops-api.png", "ops-grafana.png")


def content_bbox(im: Image.Image, pad: int = 10) -> tuple[int, int, int, int]:
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    min_x, min_y = w, h
    max_x, max_y = 0, 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r > 28 or g > 30 or b > 34:
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, y)
                max_y = max(max_y, y)
    if max_x <= min_x:
        return 0, 0, w, h
    return (
        max(0, min_x - pad),
        max(0, min_y - pad),
        min(w, max_x + pad + 1),
        min(h, max_y + pad + 1),
    )


def normalize(path: Path) -> None:
    im = Image.open(path).convert("RGB")
    box = content_bbox(im)
    cropped = im.crop(box)
    cw, ch = cropped.size
    if cw > TARGET_W:
        nh = max(1, int(ch * TARGET_W / cw))
        cropped = cropped.resize((TARGET_W, nh), Image.Resampling.LANCZOS)
    cropped.save(path, format="PNG", optimize=True, compress_level=6)
    print(f"{path.name} crop {box} -> {cropped.size[0]}x{cropped.size[1]}")


def main() -> None:
    for name in NAMES:
        path = OPS / name
        if not path.exists():
            print(f"skip missing {path}")
            continue
        normalize(path)


if __name__ == "__main__":
    main()