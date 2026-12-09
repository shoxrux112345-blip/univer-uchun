"""1-video thumbnail B (1280x720): Canva rasmi (robot va kitoblar tog'i) + savol.

YouTube "Test & Compare" bilan A variant (01-thumbnail.png) ga qarshi sinash uchun.
Qoidalar: 3-4 so'z, katta harf, telefon ekranida ham o'qiladi, yuqori kontrast.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
F = "/usr/share/fonts/opentype/inter/"
YELLOW, WHITE, RED, NAVY2 = (255, 200, 61), (255, 255, 255), (227, 38, 54), (6, 16, 34)
font = lambda n, s: ImageFont.truetype(F + n, s)
ILDIZ = os.path.join(os.path.dirname(__file__), "..")

fon = Image.open(os.path.join(ILDIZ, "assets/01/rasmlar/V1.jpg")).convert("RGB")
# Rasm ko'zgu kabi aylantiriladi: robot o'ng tomonga o'tadi, chap tomon matn uchun bo'shaydi
fon = fon.transpose(Image.FLIP_LEFT_RIGHT)
k = 1.12 * H / fon.height
fon = fon.resize((round(fon.width * k), round(fon.height * k)), Image.LANCZOS)
x0 = fon.width - W - 40
y0 = (fon.height - H) // 2 - 30
img = fon.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")

# Chap tomonni matn uchun qorong'ilashtirish (gradient)
qatlam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(qatlam)
for x in range(W):
    a = int(235 * max(0, 1 - x / 760) ** 1.3)
    d.line([(x, 0), (x, H)], fill=NAVY2 + (a,))
img = Image.alpha_composite(img, qatlam)


def soyali_matn(img, xy, matn, f, rang, soya=8):
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).text((xy[0] + 4, xy[1] + 6), matn, font=f, fill=(0, 0, 0, 200))
    img = Image.alpha_composite(img, s.filter(ImageFilter.GaussianBlur(soya)))
    ImageDraw.Draw(img).text(xy, matn, font=f, fill=rang)
    return img


f1, f2 = font("Inter-Black.otf", 112), font("Inter-Black.otf", 92)
img = soyali_matn(img, (56, 90), "NEGA", f1, WHITE)
img = soyali_matn(img, (56, 222), "O‘ZBEKCHADA", f2, WHITE)
# "XATO" sariq fon ustida: ko'z birinchi shu yerga tushadi
d = ImageDraw.Draw(img)
xb = d.textbbox((0, 0), "XATO", font=f1)
d.rounded_rectangle([46, 352, 46 + xb[2] + 36, 352 + xb[3] + 26], radius=18, fill=YELLOW)
d.text((64, 356), "XATO", font=f1, fill=NAVY2)
img = soyali_matn(img, (56 + xb[2] + 60, 356), "?", f1, YELLOW)

# Stiker
st = Image.new("RGBA", (360, 120), (0, 0, 0, 0))
sd = ImageDraw.Draw(st)
sd.rounded_rectangle([0, 0, 359, 119], radius=22, fill=RED)
sd.text((180, 60), "6 MLRD SO‘Z", font=font("Inter-Black.otf", 48), fill=WHITE, anchor="mm")
st = st.rotate(-6, expand=True, resample=Image.BICUBIC)
img.alpha_composite(st, (60, 540))

chiqish = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ILDIZ, "04-skriptlar/01-thumbnail-b.png")
img.convert("RGB").save(chiqish)
print("saved", chiqish)
