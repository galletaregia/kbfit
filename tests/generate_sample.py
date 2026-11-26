"""Genera una imagen PNG de prueba (solo standard library, sin dependencias).

Uso:
    python tests/generate_sample.py tests/sample-photo.png
"""
import random
import struct
import sys
import zlib

WIDTH, HEIGHT = 1400, 900


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def generate(path, width=WIDTH, height=HEIGHT):
    random.seed(42)
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filtro "none"
        for x in range(width):
            r = int(45 + 195 * x / width)
            g = int(55 + 165 * y / height) + random.randint(-6, 6)
            b = int(175 - 105 * x / width)
            # Un círculo con borde definido: obliga a la compresión a trabajar
            if (x - width * 0.66) ** 2 + (y - height * 0.38) ** 2 < (height * 0.24) ** 2:
                r, g, b = 238, 214, 92
            raw.extend((max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    print(f"{path}: {width}x{height}, {len(png):,} bytes")


def generate_solid(path, width=200, height=200):
    """Imagen de color plano: se comprime casi a nada (prueba del tamaño mínimo)."""
    row = b"\x00" + bytes((200, 180, 120)) * width
    raw = row * height
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    print(f"{path}: {width}x{height} color plano, {len(png):,} bytes")


if __name__ == "__main__":
    if "--solid" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--solid"]
        generate_solid(args[0] if args else "tests/solid.png")
    else:
        generate(sys.argv[1] if len(sys.argv) > 1 else "tests/sample-photo.png")
