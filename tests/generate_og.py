"""Genera og-image.png (1200x630) con la identidad visual de KBFit.

Requiere Pillow:  pip install pillow
Uso:              python tests/generate_og.py og-image.png
"""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
PAPER = (243, 240, 233)
INK = (23, 22, 20)
MUTED = (106, 101, 92)
ACCENT = (185, 63, 38)
GREEN = (30, 81, 72)
RULE = (213, 206, 191)

FONT_CANDIDATES = {
    "display": ["georgiab.ttf", "georgia.ttf", "palab.ttf", "pala.ttf"],
    "mono": ["consolab.ttf", "consola.ttf", "courbd.ttf"],
    "sans": ["segoeui.ttf", "seguisb.ttf", "arial.ttf"],
}
FONT_DIR = "C:/Windows/Fonts"


def font(kind, size):
    for name in FONT_CANDIDATES[kind]:
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_arrow(draw, xy):
    x, y = xy
    draw.line((x, y, x + 46, y), fill=MUTED, width=3)
    draw.polygon([(x + 46, y), (x + 36, y - 7), (x + 36, y + 7)], fill=MUTED)


def generate(path):
    random.seed(7)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # grano de papel muy sutil
    px = img.load()
    for _ in range(9000):
        x, y = random.randrange(W), random.randrange(H)
        r, g, b = px[x, y]
        delta = random.choice((-3, -2, -1, 1, 2))
        px[x, y] = (max(0, min(255, r + delta)), max(0, min(255, g + delta)), max(0, min(255, b + delta)))

    sans = font("sans", 25)
    mono = font("mono", 17)
    mono_sm = font("mono", 15)
    display = font("display", 64)
    display_sm = font("display", 42)

    d.rectangle((70, 74, 160, 80), fill=ACCENT)
    d.text((70, 100), "HERRAMIENTA 01 — COMPRESIÓN", font=mono, fill=MUTED)

    d.text((66, 150), "La foto pesa 4 MB.", font=display, fill=INK)
    d.text((66, 228), "El formulario pide", font=display, fill=INK)
    d.text((66, 306), "50 KB.", font=display, fill=ACCENT)
    d.line((68, 378, 292, 378), fill=ACCENT, width=3)

    d.text((70, 414), "Comprime imágenes a un tamaño exacto en KB", font=sans, fill=INK)
    d.text((70, 452), "Todo en tu navegador. Sin subidas, sin registros.", font=sans, fill=MUTED)

    # ficha de ejemplo, a la derecha
    bx, by, bw, bh = 760, 120, 370, 380
    d.rectangle((bx, by, bx + bw, by + bh), fill=(251, 249, 244), outline=INK, width=2)
    d.rectangle((bx, by, bx + bw, by + 8), fill=ACCENT)
    d.text((bx + 24, by + 30), "FIG. 1 — CASO TÍPICO", font=mono_sm, fill=MUTED)
    d.text((bx + 220, by + 30), "PORTAL · 50 KB", font=mono_sm, fill=ACCENT)
    d.line((bx + 24, by + 62, bx + bw - 24, by + 62), fill=RULE, width=1)

    d.text((bx + 24, by + 92), "ANTES", font=mono_sm, fill=MUTED)
    d.text((bx + 24, by + 116), "4,0 MB", font=display_sm, fill=MUTED)
    draw_arrow(d, (bx + 192, by + 166))
    d.text((bx + 225, by + 92), "DESPUÉS", font=mono_sm, fill=MUTED)
    d.text((bx + 222, by + 116), "50 KB", font=display_sm, fill=ACCENT)

    d.line((bx + 24, by + 196, bx + bw - 24, by + 196), fill=RULE, width=1)
    specs = [("RESOLUCIÓN", "1400 × 900 px"), ("FORMATO", "JPG · sin marca"), ("PRIVACIDAD", "0 archivos enviados")]
    for i, (label, value) in enumerate(specs):
        y = by + 220 + i * 34
        d.text((bx + 24, y), label, font=mono_sm, fill=MUTED)
        d.text((bx + 190, y), value, font=mono_sm, fill=INK)
    d.line((bx + 24, by + 330, bx + bw - 24, by + 330), fill=RULE, width=1)
    d.text((bx + 24, by + 344), "Mismo encuadre. Menos peso.", font=font("display", 20), fill=MUTED)

    d.line((70, 552, 1130, 552), fill=INK, width=2)
    d.text((70, 574), "KBFIT", font=mono, fill=INK)
    d.text((240, 574), "COMPRIMIR IMÁGENES A UN TAMAÑO EXACTO EN KB", font=mono_sm, fill=MUTED)

    img.save(path, "PNG", optimize=True)
    print(f"{path}: {W}x{H}, {os.path.getsize(path):,} bytes")


if __name__ == "__main__":
    generate(sys.argv[1] if len(sys.argv) > 1 else "og-image.png")
