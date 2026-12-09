from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys

W, H = 1280, 720
NAVY = (15, 39, 71)
NAVY2 = (8, 22, 44)
YELLOW = (255, 200, 61)
WHITE = (255, 255, 255)
RED = (227, 38, 54)

F = "/usr/share/fonts/opentype/inter/"
def font(name, size):
    return ImageFont.truetype(F + name, size)

img = Image.new("RGB", (W, H), NAVY)
d = ImageDraw.Draw(img)

# vertical gradient background
for y in range(H):
    t = y / H
    c = tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3))
    d.line([(0, y), (W, y)], fill=c)

# soft yellow glow behind the main word
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([-120, 140, 720, 640], fill=(45, 100, 180, 80))
glow = glow.filter(ImageFilter.GaussianBlur(90))
img = Image.alpha_composite(img.convert("RGBA"), glow)
d = ImageDraw.Draw(img)

# left: headline
d.text((64, 70), "XORIJDA", font=font("Inter-Black.otf", 78), fill=WHITE)
d.text((56, 150), "BEPUL", font=font("Inter-Black.otf", 190), fill=YELLOW)
d.text((60, 345), "O‘QISH", font=font("Inter-Black.otf", 150), fill=WHITE)

# pill
pill_font = font("Inter-ExtraBold.otf", 40)
pill_text = "3 TA TO‘LIQ GRANT • 2027"
tw = d.textlength(pill_text, font=pill_font)
px, py = 64, 548
d.rounded_rectangle([px, py, px + tw + 56, py + 74], radius=37, fill=YELLOW)
d.text((px + 28, py + 13), pill_text, font=pill_font, fill=NAVY)

# right: country cards
cards = [
    ("TURKIYA", "10-yan – 20-fev", (227, 10, 23)),
    ("VENGRIYA", "~15-yanvar", (67, 111, 77)),
    ("KOREYA", "fevral – mart", (0, 71, 160)),
]
cx, cy, cw, ch, gap = 820, 150, 400, 140, 26
for i, (name, date, col) in enumerate(cards):
    y = cy + i * (ch + gap)
    # shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([cx + 6, y + 10, cx + cw + 6, y + ch + 10], radius=22, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx, y, cx + cw, y + ch], radius=22, fill=WHITE)
    d.rounded_rectangle([cx, y, cx + 26, y + ch], radius=22, fill=col)
    d.rectangle([cx + 13, y, cx + 26, y + ch], fill=col)
    d.text((cx + 52, y + 18), name, font=font("Inter-Black.otf", 54), fill=NAVY)
    d.text((cx + 54, y + 86), date, font=font("Inter-Bold.otf", 34), fill=(70, 80, 100))

# red sticker, rotated
st_font = font("Inter-Black.otf", 40)
st_text = "MUDDAT YAQIN!"
stw = int(d.textlength(st_text, font=st_font))
st = Image.new("RGBA", (stw + 60, 84), (0, 0, 0, 0))
sdraw = ImageDraw.Draw(st)
sdraw.rounded_rectangle([0, 0, stw + 59, 83], radius=16, fill=RED)
sdraw.text((30, 16), st_text, font=st_font, fill=WHITE)
st = st.rotate(6, expand=True, resample=Image.BICUBIC)
img.alpha_composite(st, (W - st.width - 34, 40))

out = sys.argv[1]
img.convert("RGB").save(out, quality=95)
print("saved", out)
