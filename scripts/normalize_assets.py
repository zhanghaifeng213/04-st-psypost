"""Normalize downloaded assets: fix extensions and convert webp payloads to the declared format."""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public" / "sites" / "psypost"

FAVICON_SIZES = {
    "favicon-32x32": (32, 32),
    "favicon-192x192": (192, 192),
    "apple-touch-icon-180x180": (180, 180),
}


def convert(path: Path, fmt: str, size=None):
    with Image.open(path) as img:
        img = img.convert("RGB") if fmt == "JPEG" else img.convert("RGBA")
        if size:
            img = img.resize(size, Image.LANCZOS)
        img.save(path, fmt, quality=92, optimize=True) if fmt == "JPEG" else img.save(path, fmt, optimize=True)


def main():
    changed = []
    for path in sorted(PUBLIC.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in (".jpg", ".png"):
            continue
        head = path.read_bytes()[:12]
        is_webp = head[:4] == b"RIFF" and head[8:12] == b"WEBP"
        is_jpeg = head[:3] == b"\xff\xd8\xff"
        is_png = head[:4] == b"\x89PNG"
        if path.suffix.lower() == ".jpg" and not is_jpeg:
            convert(path, "JPEG")
            changed.append(f"{path.name}: -> jpeg bytes")
        elif path.suffix.lower() == ".png" and not is_png:
            size = FAVICON_SIZES.get(path.stem)
            convert(path, "PNG", size)
            changed.append(f"{path.name}: -> png bytes {size or ''}")
    for line in changed:
        print(line)
    print("normalized", len(changed))


main()
