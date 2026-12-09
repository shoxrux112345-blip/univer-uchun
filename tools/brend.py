"""Kanal brendi: logotip (YouTube, Instagram, Telegram), YouTube banneri va video suv belgisi.

python3 tools/brend.py                        # "Nega va Qanday" uchun, assets/brend/ ga
python3 tools/brend.py "Boshqa nom" "Shior"   # boshqa nom bilan

Ranglar slaydlar bilan bir xil: to'q ko'k fon, sariq urg'u, moviy "neyron" nuqtalar.
O'lchamlar platforma talablari bo'yicha:
  logotip     800x800    YouTube (98x98 da ko'rinadi), Instagram va Telegram (doira bo'lib kesiladi)
  banner      2560x1440  YouTube; hamma qurilmada ko'rinadigan xavfsiz hudud markazdagi 1546x423
  suv belgisi 150x150    YouTube videolarining burchagida, bosilsa obuna taklif qilinadi
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ILDIZ = os.path.join(os.path.dirname(__file__), "..")
F = "/usr/share/fonts/opentype/inter/"
NAVY, NAVY2 = (15, 39, 71), (6, 16, 34)
SARIQ, MOVIY, OQ, KULRANG = (255, 200, 61), (64, 214, 230), (245, 245, 245), (156, 172, 196)


def font(nom, o):
    return ImageFont.truetype(F + nom, o)


def gradient(w, h, a=NAVY, b=NAVY2, radial=False):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    if radial:
        cx, cy, r = w / 2, h * 0.42, math.hypot(w, h) * 0.62
        for i in range(int(r), 0, -4):
            t = i / r
            d.ellipse([cx - i, cy - i, cx + i, cy + i], fill=tuple(int(a[k] * (1 - t) + b[k] * t) for k in range(3)))
    else:
        for y in range(h):
            t = y / h
            d.line([(0, y), (w, y)], fill=tuple(int(a[k] * (1 - t) + b[k] * t) for k in range(3)))
    return img


def yulduzlar(img, n, urug=7, maks=3):
    rng = random.Random(urug)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y, r = rng.uniform(0, img.width), rng.uniform(0, img.height), rng.uniform(0.8, maks)
        a = rng.randint(60, 170)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 220, 255, a) if img.mode == "RGBA" else (90, 120, 160))


def belgi(o):
    """Asosiy belgi: sariq "?" va uning nuqtasi o'rnida moviy "atom" (orbitali nuqta). Shaffof kvadrat."""
    k = o / 800
    img = Image.new("RGBA", (o, o), (0, 0, 0, 0))
    f = font("Inter-Black.otf", round(640 * k))
    # "?" ning yuqori qismi: nuqtasini keyin o'zimiz chizamiz. Kesish chizig'i: nuqta bilan
    # tayoqcha orasidagi bo'sh qatorlar o'rtasi (shrift o'lchamiga bog'liq emas)
    q = Image.new("RGBA", (o, o), (0, 0, 0, 0))
    ImageDraw.Draw(q).text((o / 2, o * 0.47), "?", font=f, fill=SARIQ, anchor="mm")
    alfa = q.getchannel("A")
    bor = [alfa.crop((0, y, o, y + 1)).getbbox() is not None for y in range(o)]
    y = max(i for i, v in enumerate(bor) if v)          # nuqtaning pasti
    while y > 0 and bor[y]:
        y -= 1                                          # nuqtaning tepasi
    bosh = y
    while y > 0 and not bor[y]:
        y -= 1                                          # tayoqchaning pasti
    chiziq = (y + bosh) / 2
    kesik = Image.new("L", (o, o), 0)
    ImageDraw.Draw(kesik).rectangle([0, 0, o, chiziq], fill=255)
    img.paste(q, (0, 0), Image.composite(q.getchannel("A"), Image.new("L", (o, o), 0), kesik))
    # Atom: markaz + orbitalar
    cx, cy, r = o / 2, o * 0.775, 46 * k
    nur = Image.new("RGBA", (o, o), (0, 0, 0, 0))
    ImageDraw.Draw(nur).ellipse([cx - r * 2.2, cy - r * 2.2, cx + r * 2.2, cy + r * 2.2], fill=MOVIY + (90,))
    img = Image.alpha_composite(img, nur.filter(ImageFilter.GaussianBlur(28 * k)))
    orb = Image.new("RGBA", (o * 2, o * 2), (0, 0, 0, 0))   # 2x chizib kichraytiramiz: silliq chiziq
    for burchak in (0, 60, 120):
        e = Image.new("RGBA", (o * 2, o * 2), (0, 0, 0, 0))
        ImageDraw.Draw(e).ellipse([cx * 2 - r * 5.2, cy * 2 - r * 1.9, cx * 2 + r * 5.2, cy * 2 + r * 1.9],
                                  outline=MOVIY + (235,), width=max(2, round(14 * k)))
        orb = Image.alpha_composite(orb, e.rotate(burchak, center=(cx * 2, cy * 2), resample=Image.BICUBIC))
    img = Image.alpha_composite(img, orb.resize((o, o), Image.LANCZOS))
    ImageDraw.Draw(img).ellipse([cx - r, cy - r, cx + r, cy + r], fill=OQ)
    return img


def logotip(yol, o=800):
    fon = gradient(o, o, (24, 58, 102), NAVY2, radial=True).convert("RGBA")
    yulduzlar(fon, 40, maks=2.5 * o / 800)
    b = belgi(round(o * 0.86))
    fon.alpha_composite(b, ((o - b.width) // 2, (o - b.height) // 2 + round(o * 0.01)))
    fon.convert("RGB").save(yol)
    return yol


def suv_belgisi(yol, o=150):
    img = Image.new("RGBA", (o, o), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse([2, 2, o - 3, o - 3], fill=NAVY + (235,))
    b = belgi(round(o * 0.9))
    img.alpha_composite(b, ((o - b.width) // 2, (o - b.height) // 2))
    img.save(yol)
    return yol


def banner(yol, nom, shior, izoh):
    W, H = 2560, 1440
    img = gradient(W, H).convert("RGBA")
    yulduzlar(img, 260, maks=3.2)
    # Yon tomonlarda kanal illyustratsiyalari (televizor va kompyuterda ko'rinadi, telefonda kesiladi)
    YW = 760
    for nom_r, x, aks in (("V1.jpg", 0, True), ("V3.jpg", W - YW, False)):
        p = os.path.join(ILDIZ, "assets/01/rasmlar", nom_r)
        if not os.path.exists(p):
            continue
        r = Image.open(p).convert("RGB")
        if aks:
            r = r.transpose(Image.FLIP_LEFT_RIGHT)
        k = H / r.height
        r = r.resize((round(r.width * k), H), Image.LANCZOS)
        r = r.crop(((r.width - YW) // 2, 0, (r.width - YW) // 2 + YW, H)).convert("RGBA")
        maska = Image.new("L", (YW, H), 0)
        md = ImageDraw.Draw(maska)
        for i in range(YW):
            t = i / (YW - 1) if aks else 1 - i / (YW - 1)   # t: tashqi chetdan masofa; markazga qarab yo'qoladi
            md.line([(i, 0), (i, H)], fill=int(190 * (1 - t) ** 1.8))
        img.paste(r, (x, 0), maska)
    # Xavfsiz hudud (1546x423) markazda: belgi + nom + shior
    sx, sy, sw, sh = (W - 1546) // 2, (H - 423) // 2, 1546, 423
    b = belgi(380)
    d = ImageDraw.Draw(img)
    f_nom, f_sh, f_iz = font("Inter-Black.otf", 132), font("Inter-SemiBold.otf", 52), font("Inter-Bold.otf", 40)
    nw = d.textlength(nom, font=f_nom)
    blok = b.width - 40 + nw
    x0 = sx + (sw - blok) / 2
    img.alpha_composite(b, (round(x0 - 30), sy + (sh - b.height) // 2 + 6))
    tx = x0 + b.width - 40
    soya = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(soya).text((tx + 4, sy + 70), nom, font=f_nom, fill=(0, 0, 0, 200))
    img = Image.alpha_composite(img, soya.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.text((tx, sy + 64), nom, font=f_nom, fill=OQ)
    d.text((tx + 6, sy + 238), shior, font=f_sh, fill=KULRANG)
    iw = d.textlength(izoh, font=f_iz)
    d.rounded_rectangle([tx, sy + 322, tx + iw + 48, sy + 388], radius=33, fill=SARIQ)
    d.text((tx + 24, sy + 355), izoh, font=f_iz, fill=NAVY2, anchor="lm")
    img.convert("RGB").save(yol, quality=92)
    return yol


def main():
    nom = sys.argv[1] if len(sys.argv) > 1 else "Nega va Qanday"
    shior = sys.argv[2] if len(sys.argv) > 2 else "Ilm-fan va texnologiya o‘zbek tilida"
    izoh = sys.argv[3] if len(sys.argv) > 3 else "Har hafta yangi video"
    papka = os.path.join(ILDIZ, "assets", "brend")
    os.makedirs(papka, exist_ok=True)
    print(logotip(os.path.join(papka, "logotip-800.png")))
    print(suv_belgisi(os.path.join(papka, "suv-belgisi-150.png")))
    print(banner(os.path.join(papka, "youtube-banner-2560x1440.jpg"), nom, shior, izoh))


if __name__ == "__main__":
    main()
