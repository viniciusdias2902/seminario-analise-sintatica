"""Monta folhas de contato (6 páginas por folha) a partir de PNGs. Uso: folhas.py pasta"""
import glob, sys
from PIL import Image, ImageDraw
pasta = sys.argv[1]
pgs = sorted(glob.glob(pasta + "/pg-*.png"))
for f in range(0, len(pgs), 6):
    folha = Image.new("RGB", (1604, 1358), "#888")
    for i, p in enumerate(pgs[f:f + 6]):
        im = Image.open(p).convert("RGB").resize((800, 450))
        x, y = (i % 2) * 804, (i // 2) * 454
        folha.paste(im, (x, y))
        dr = ImageDraw.Draw(folha)
        dr.rectangle([x, y, x + 44, y + 16], fill="#ff0")
        dr.text((x + 4, y + 2), str(f + i + 1), fill="#000")
    folha.save(f"{pasta}/folha{f // 6 + 1:02d}.png")
print(len(pgs), "páginas")
