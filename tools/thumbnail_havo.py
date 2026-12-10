"""Zaxira video (Toshkent havosi) thumbnaillari (1280x720): A "qopqoq" va B "ikki kun".

python3 tools/thumbnail_havo.py    # 04-skriptlar/zaxira/havo-thumbnail.png va havo-thumbnail-b.png

Qoidalar 1-video bilan bir xil: 2-3 so'z, katta harf, telefon ekranida ham o'qiladi, yuqori kontrast.
YouTube "Test & Compare" bilan A va B sinaladi.
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
F = "/usr/share/fonts/opentype/inter/"
YELLOW, WHITE, RED, NAVY2 = (255, 200, 61), (255, 255, 255), (227, 38, 54), (6, 16, 34)
ILDIZ = os.path.join(os.path.dirname(__file__), "..")
RASMLAR = os.path.join(ILDIZ, "assets", "havo", "rasmlar")


def font(n, s):
    return ImageFont.truetype(F + n, s)


def soyali_matn(img, xy, matn, f, rang, soya=8, anchor="la"):
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).text((xy[0] + 4, xy[1] + 6), matn, font=f, fill=(0, 0, 0, 210), anchor=anchor)
    img = Image.alpha_composite(img, s.filter(ImageFilter.GaussianBlur(soya)))
    ImageDraw.Draw(img).text(xy, matn, font=f, fill=rang, anchor=anchor)
    return img


def sariq_quti(img, cx, y, matn, f):
    """Markazlangan sariq fon ustidagi to'q matn: ko'z birinchi shu yerga tushadi."""
    d = ImageDraw.Draw(img)
    b = d.textbbox((0, 0), matn, font=f)
    w, h = b[2] - b[0], b[3] - b[1]
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle([cx - w / 2 - 22, y + 6, cx + w / 2 + 30, y + h + 44], radius=18,
                                        fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img, s.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - w / 2 - 26, y, cx + w / 2 + 26, y + h + 36], radius=18, fill=YELLOW)
    d.text((cx - w / 2 - b[0], y + 18 - b[1]), matn, font=f, fill=NAVY2)
    return img


def stiker(img, xy, matn, burchak=-6, o=48):
    f = font("Inter-Black.otf", o)
    b = ImageDraw.Draw(img).textbbox((0, 0), matn, font=f)
    w, h = b[2] - b[0] + 56, b[3] - b[1] + 44
    st = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=RED)
    sd.text((w / 2, h / 2), matn, font=f, fill=WHITE, anchor="mm")
    st = st.rotate(burchak, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(st, xy)
    return img


def thumbnail_a(chiqish):
    """Tunda tuman ostidagi shahar, ustida qopqoq; tepada savol."""
    import random
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from rasmlar_havo import v3_qopqoq
    fon = v3_qopqoq(None, oy=False).kichik().convert("RGB").resize((W, H), Image.LANCZOS)
    # Rasm pastga suriladi: tepada matn uchun yulduzli osmon qo'shiladi, pastdagi yo'l kesiladi
    sur = 170
    img = Image.new("RGB", (W, H), fon.getpixel((W // 2, 1)))
    d = ImageDraw.Draw(img)
    rng = random.Random(5)
    for _ in range(70):
        x, y, r = rng.uniform(0, W), rng.uniform(0, sur), rng.choice((0.6, 0.9, 1.2))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 210, 230))
    img.paste(fon.crop((0, 0, W, H - sur)), (0, sur))
    img = img.convert("RGBA")
    # tepadan pastga qorong'i gradient (matn kontrasti)
    q = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    qd = ImageDraw.Draw(q)
    for y in range(300):
        qd.line([(0, y), (W, y)], fill=NAVY2 + (int(150 * (1 - y / 300) ** 1.5),))
    img = Image.alpha_composite(img, q)
    img = soyali_matn(img, (W // 2, 40), "SHAHAR USTIDA", font("Inter-Black.otf", 104), WHITE, anchor="ma")
    img = sariq_quti(img, W // 2, 172, "QOPQOQ?", font("Inter-Black.otf", 104))
    img = stiker(img, (980, 560), "PM2.5", burchak=8, o=46)
    img.convert("RGB").save(chiqish)
    return chiqish


def thumbnail_b(chiqish):
    """Bir shahar ikki holatda: chapda tiniq, o'ngda tuman; savol va stiker."""
    fon = Image.open(os.path.join(RASMLAR, "V1-ikki-kun.jpg")).convert("RGB")
    # Pastdagi bo'sh yo'lni biroz kesib, shahar kattaroq ko'rinsin
    k = 1.12
    fon = fon.resize((round(W * k), round(H * k)), Image.LANCZOS)
    x0 = (fon.width - W) // 2
    img = fon.crop((x0, 30, x0 + W, 30 + H)).convert("RGBA")
    q = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    qd = ImageDraw.Draw(q)
    for y in range(300):
        qd.line([(0, y), (W, y)], fill=NAVY2 + (int(205 * (1 - y / 300) ** 1.3),))
    img = Image.alpha_composite(img, q)
    img = soyali_matn(img, (W // 2, 34), "NEGA QISHDA?", font("Inter-Black.otf", 122), WHITE, anchor="ma")
    # yorliqlar: YOZ / QISH
    for cx, matn, rang, yozuv in ((W // 4, "YOZ", WHITE, NAVY2), (3 * W // 4, "QISH", YELLOW, NAVY2)):
        f = font("Inter-Black.otf", 54)
        d = ImageDraw.Draw(img)
        b = d.textbbox((0, 0), matn, font=f)
        w = b[2] - b[0]
        d.rounded_rectangle([cx - w / 2 - 28, 590, cx + w / 2 + 28, 676], radius=43, fill=rang)
        d.text((cx, 633), matn, font=f, fill=yozuv, anchor="mm")
    img = stiker(img, (930, 250), "3× ME’YOR", burchak=-7, o=46)
    img.convert("RGB").save(chiqish)
    return chiqish


if __name__ == "__main__":
    print("saved", thumbnail_a(os.path.join(ILDIZ, "04-skriptlar", "zaxira", "havo-thumbnail.png")))
    print("saved", thumbnail_b(os.path.join(ILDIZ, "04-skriptlar", "zaxira", "havo-thumbnail-b.png")))
