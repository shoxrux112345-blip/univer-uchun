"""Slaydlar va animatsiyalar uchun umumiy uslub: ranglar, shriftlar, fon, rasm joylash (1920x1080).

Subtitr xavfsiz hududi: mazmun PAST (y=830) chizig'idan yuqorida tugaydi.
"""
import math

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
PAST = 830
NAVY, NAVY2 = (15, 39, 71), (6, 16, 34)
CARD = (24, 52, 92)
TEXT, TEXT2 = (239, 239, 239), (156, 172, 196)   # matn tokenlari: asosiy va ikkinchi darajali
AXIS = (60, 82, 118)
HILITE = (255, 200, 61)
CYAN = (64, 214, 230)
GREEN, RED = (10, 172, 35), (235, 98, 99)
F = "/usr/share/fonts/opentype/inter/"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(n, s):
    return ImageFont.truetype(F + n, s)


def fon():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)))
    return img, d


def sarlavha(d, matn, izoh=None, y=110, o=76):
    d.text((W // 2, y), matn, font=font("Inter-Bold.otf", o), fill=TEXT, anchor="mm")
    if izoh:
        d.text((W // 2, y + 76), izoh, font=font("Inter-Medium.otf", 38), fill=TEXT2, anchor="mm")


def strelka(d, nuqtalar, rang, qalinlik=10, uch=26):
    d.line(nuqtalar, fill=rang, width=qalinlik, joint="curve")
    (xa, ya), (xb, yb) = nuqtalar[-2], nuqtalar[-1]
    a = math.atan2(yb - ya, xb - xa)
    p1 = (xb + uch * math.cos(a), yb + uch * math.sin(a))
    p2 = (xb + uch * 0.9 * math.cos(a + 2.4), yb + uch * 0.9 * math.sin(a + 2.4))
    p3 = (xb + uch * 0.9 * math.cos(a - 2.4), yb + uch * 0.9 * math.sin(a - 2.4))
    d.polygon([p1, p2, p3], fill=rang)


def joylash(img, im, x, y, w, h, r=24, soya=True, chegara=None):
    """Rasmni (x, y, w, h) qutiga to'ldirib (cover) joylaydi: yumaloq burchak, ostida yumshoq soya."""
    k = max(w / im.width, h / im.height)
    im = im.convert("RGB").resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    ox, oy = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((ox, oy, ox + w, oy + h))
    if soya:
        s = Image.new("L", img.size, 0)
        ImageDraw.Draw(s).rounded_rectangle([x + 6, y + 14, x + w + 6, y + h + 14], radius=r, fill=150)
        s = s.filter(ImageFilter.GaussianBlur(16))
        img.paste(Image.new("RGB", img.size, (2, 8, 18)), (0, 0), s)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    img.paste(im, (x, y), mask)
    if chegara:
        ImageDraw.Draw(img).rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=r, outline=chegara, width=4)


def matn_qatorlari(d, matn, f, en):
    """Matnni en (px) ga sig'adigan qatorlarga bo'ladi."""
    qatorlar, joriy = [], ""
    for soz in matn.split():
        sinov = (joriy + " " + soz).strip()
        if d.textlength(sinov, font=f) <= en:
            joriy = sinov
        else:
            qatorlar.append(joriy)
            joriy = soz
    if joriy:
        qatorlar.append(joriy)
    return qatorlar


def yorliq(d, x, y, matn, f, rang, fon_rang, pad=(18, 10), anchor="la"):
    """Yumaloq "chip" yorliq. anchor: la (chap-yuqori) yoki ma (markaz-yuqori)."""
    w = d.textlength(matn, font=f)
    b = d.textbbox((0, 0), matn, font=f)
    h = b[3] - b[1]
    if anchor == "ma":
        x -= w / 2 + pad[0]
    d.rounded_rectangle([x, y, x + w + 2 * pad[0], y + h + 2 * pad[1] + 6], radius=(h + 2 * pad[1]) // 2 + 3, fill=fon_rang)
    d.text((x + pad[0], y + pad[1] - b[1] + 3), matn, font=f, fill=rang)
    return x + w + 2 * pad[0]
