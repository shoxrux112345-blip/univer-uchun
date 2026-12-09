"""1-video thumbnail: "Sun'iy intellekt qanday o'rganadi?" (1280x720)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random, sys

W, H = 1280, 720
NAVY, NAVY2 = (15, 39, 71), (6, 16, 34)
YELLOW, TEAL, WHITE, RED = (255, 200, 61), (45, 212, 191), (255, 255, 255), (227, 38, 54)
F = "/usr/share/fonts/opentype/inter/"
font = lambda n, s: ImageFont.truetype(F + n, s)
random.seed(7)

img = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)))

# stars
for _ in range(90):
    x, y, r = random.randint(0, W), random.randint(0, H), random.choice([1, 1, 1, 2])
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, random.randint(60, 160)))

# neural network on the right: 4 layers
cx0, layers = 880, [4, 6, 6, 3]
xs = [cx0 + i * 115 for i in range(len(layers))]
nodes = []
for li, n in enumerate(layers):
    top, bottom = 150, 600
    step = (bottom - top) / (n - 1) if n > 1 else 0
    nodes.append([(xs[li], top + j * step + (0 if n > 1 else (bottom - top) / 2)) for j in range(n)])

lines = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(lines)
for a, b in zip(nodes, nodes[1:]):
    for p in a:
        for q in b:
            strong = random.random() < 0.25
            col = YELLOW + (200,) if strong else TEAL + (70,)
            ld.line([p, q], fill=col, width=4 if strong else 2)
glow = lines.filter(ImageFilter.GaussianBlur(6))
img = Image.alpha_composite(img, glow)
img = Image.alpha_composite(img, lines)
d = ImageDraw.Draw(img)

halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(halo)
for layer in nodes:
    for (x, y) in layer:
        hd.ellipse([x - 34, y - 34, x + 34, y + 34], fill=YELLOW + (110,))
halo = halo.filter(ImageFilter.GaussianBlur(14))
img = Image.alpha_composite(img, halo)
d = ImageDraw.Draw(img)
for layer in nodes:
    for (x, y) in layer:
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=WHITE)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=YELLOW)

# left dark panel for text readability
panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pd = ImageDraw.Draw(panel)
for x in range(0, 760):
    a = int(200 * max(0.0, 1 - x / 760) ** 0.6)
    pd.line([(x, 0), (x, H)], fill=NAVY2 + (a,))
img = Image.alpha_composite(img, panel)
d = ImageDraw.Draw(img)

d.text((60, 92), "SUN’IY INTELLEKT", font=font("Inter-Black.otf", 64), fill=TEAL)
d.text((52, 170), "QANDAY", font=font("Inter-Black.otf", 170), fill=YELLOW)
d.text((56, 355), "O‘RGANADI?", font=font("Inter-Black.otf", 124), fill=WHITE)

# sticker
st_font = font("Inter-Black.otf", 46)
st_text = "6 MLRD SO‘Z"
stw = int(d.textlength(st_text, font=st_font))
st = Image.new("RGBA", (stw + 64, 92), (0, 0, 0, 0))
sd = ImageDraw.Draw(st)
sd.rounded_rectangle([0, 0, stw + 63, 91], radius=18, fill=RED)
sd.text((32, 18), st_text, font=st_font, fill=WHITE)
st = st.rotate(-4, expand=True, resample=Image.BICUBIC)
img.alpha_composite(st, (60, 540))

out = sys.argv[1] if len(sys.argv) > 1 else "thumbnail.png"
img.convert("RGB").save(out)
print("saved", out)
