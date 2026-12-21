"""Draw public/share.png, the 1200x630 share card, from public/data.json (run after project_data.py)."""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "public", "data.json")
OUT = os.path.join(HERE, "..", "public", "share.png")
SERIF = "/System/Library/Fonts/Supplemental/Iowan Old Style.ttc"
SANS = "/System/Library/Fonts/Avenir Next.ttc"
PAPER, SHEET, INK, MUTED, ACCENT, OCHRE = "#F2F3EF", "#E6E8E2", "#1B1F24", "#555C63", "#1A2133", "#8A5E10"


def main():
    d = json.load(open(DATA))
    img = Image.new("RGB", (1200, 630), PAPER)
    g = ImageDraw.Draw(img)
    title = ImageFont.truetype(SERIF, 64)
    body = ImageFont.truetype(SANS, 28)
    small = ImageFont.truetype(SANS, 22)
    g.rectangle([0, 0, 1200, 12], fill=ACCENT)
    g.text((80, 72), "A ProvenanceGuard", font=title, fill=INK)
    g.text((80, 146), "reproduction study", font=title, fill=INK)
    g.text((80, 246), "Released outputs re-scored: 528 of 528 printed values in Tables 2 and 3 match.", font=body, fill=MUTED)
    g.rounded_rectangle([80, 312, 1120, 560], radius=12, fill=SHEET)
    x0, x1, top = 420, 1080, 352
    scale = lambda v: x0 + (x1 - x0) * v / 0.5
    printed = [float(v.rstrip("%")) / 100 for v in next(c for c in d["claims"] if c["id"] == "C3")["display_values"][1:4]]
    for i, (m, p) in enumerate(zip(d["methods"], printed)):
        y = top + i * 56
        v = d["reproduction"]["asb_average_er"][m["id"]]
        g.text((112, y - 4), m["name"], font=body, fill=INK)
        g.rectangle([x0, y + 4, scale(v), y + 28], fill=INK)
        g.rectangle([scale(p) - 2, y - 2, scale(p) + 2, y + 34], fill=OCHRE)
    g.text((112, 512), "Agent-SafetyBench error rate, 11-backbone average; ochre ticks: printed values", font=small, fill=MUTED)
    img.save(OUT, optimize=True)
    print("wrote", os.path.relpath(OUT, os.path.join(HERE, "..")), os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
