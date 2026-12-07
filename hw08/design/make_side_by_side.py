"""Builds design/side_by_side_growth.png: Assignment 7 Power BI Page 1 next to the Streamlit Growth Overview.

Run from hw08/:  python design/make_side_by_side.py   (needs Pillow; not an app dependency)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
LEFT = HERE / "powerbi_page1_growth_drivers.png"
RIGHT = HERE.parent / "screenshots" / "1_growth_overview.png"
OUT = HERE / "side_by_side_growth.png"
H = 1400                                    # common height of the two panels
PAD, HEAD = 40, 110

imgs = []
for p in (LEFT, RIGHT):
    im = Image.open(p).convert("RGB")
    imgs.append(im.resize((round(im.width * H / im.height), H), Image.LANCZOS))

W = sum(i.width for i in imgs) + PAD * 3
canvas = Image.new("RGB", (W, H + HEAD + PAD), "white")
draw = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype("segoeuib.ttf", 40)
except OSError:
    font = ImageFont.load_default()
x = PAD
for im, title in zip(imgs, ["Assignment 7 · Power BI · Page 1 Growth Drivers",
                            "Assignment 8 · Streamlit · Growth Overview"]):
    draw.text((x, 35), title, fill="#1F5A99", font=font)
    canvas.paste(im, (x, HEAD))
    draw.rectangle([x - 1, HEAD - 1, x + im.width, HEAD + H], outline="#B0B0B0", width=2)
    x += im.width + PAD
canvas.save(OUT, optimize=True)
print(f"wrote {OUT.name}: {canvas.size}")
