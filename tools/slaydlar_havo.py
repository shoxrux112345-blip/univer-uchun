"""Zaxira video (Toshkent havosi) slaydlari, 1920x1080: V2 me'yorlar, V4 o'lcham, V5 nafas yo'li, V8 termometrlar,
V11 manbalar ulushi, V14 tavsiyalar, V15 xulosa.

python3 tools/slaydlar_havo.py 04-skriptlar/zaxira/havo-slaydlar
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
# Subtitr xavfsiz hududi: kuydirilgan subtitr kadrning pastki qismini egallaydi.
# Slayd mazmuni shu chiziqdan yuqorida tugaydi, yaqin rakursda ham to'silmaydi.
PAST = 830
NAVY, NAVY2 = (15, 39, 71), (6, 16, 34)
CARD = (24, 52, 92)
TEXT, TEXT2 = (239, 239, 239), (156, 172, 196)   # matn tokenlari: asosiy va ikkinchi darajali
AXIS = (60, 82, 118)
# Kategorik ranglar (dataviz palitrasi, dark): validator, surface #0F2747: ALL CHECKS PASS
AMBER, BLUE, AQUA = "#d28e05", "#338ced", "#00a888"
HILITE = (255, 200, 61)
ILIQ, SOVUQ = (240, 120, 70), (90, 170, 245)
F = "/usr/share/fonts/opentype/inter/"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RASMLAR = os.path.join(os.path.dirname(__file__), "..", "assets", "havo", "rasmlar")


def font(n, s):
    return ImageFont.truetype(F + n, s)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(h, str) else h


def background():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)))
    return img, d


def sarlavha(d, matn, izoh=None, y=120):
    d.text((W // 2, y), matn, font=font("Inter-Bold.otf", 78), fill=TEXT, anchor="mm")
    if izoh:
        d.text((W // 2, y + 82), izoh, font=font("Inter-Medium.otf", 40), fill=TEXT2, anchor="mm")


def bar(d, x0, y0, length, thick, color, r=12):
    """Asosda to'g'ri burchak, uchida yumaloq."""
    d.rounded_rectangle([x0, y0, x0 + length, y0 + thick], radius=r, fill=color)
    d.rectangle([x0, y0, x0 + min(r, length), y0 + thick], fill=color)


def strelka(d, nuqtalar, rang, qalinlik=10, uch=26):
    d.line(nuqtalar, fill=rang, width=qalinlik, joint="curve")
    (xa, ya), (xb, yb) = nuqtalar[-2], nuqtalar[-1]
    import math
    a = math.atan2(yb - ya, xb - xa)
    p1 = (xb + uch * math.cos(a), yb + uch * math.sin(a))
    p2 = (xb + uch * 0.9 * math.cos(a + 2.4), yb + uch * 0.9 * math.sin(a + 2.4))
    p3 = (xb + uch * 0.9 * math.cos(a - 2.4), yb + uch * 0.9 * math.sin(a - 2.4))
    d.polygon([p1, p2, p3], fill=rang)


# ---------- V2: me'yorlar ----------

def v2_meyor(path):
    img, d = background()
    sarlavha(d, "Bir kub metr havoda qancha PM2.5?", "mikrogramm, bir kunlik o‘rtacha")
    qatorlar = [("JSST tavsiyasi", 15, BLUE), ("O‘zbekiston me’yori", 60, BLUE),
                ("Dekabr boshi, Toshkent", 212, AMBER)]
    base_x, max_len, thick, step, top = 700, 900, 84, 150, 330
    label_f, value_f = font("Inter-SemiBold.otf", 46), font("Inter-Bold.otf", 52)
    d.line([(base_x, top - 34), (base_x, top + step * len(qatorlar) - 50)], fill=AXIS, width=2)
    for i, (nom, qiymat, rang) in enumerate(qatorlar):
        y = top + i * step
        lw = d.textlength(nom, font=label_f)
        d.text((base_x - 36 - lw, y + 16), nom, font=label_f, fill=TEXT)
        uz = max_len * qiymat / 212
        bar(d, base_x + 2, y, uz, thick, rgb(rang))
        d.text((base_x + uz + 28, y + 12), str(qiymat), font=value_f, fill=TEXT)
    # me'yor chizig'i va nisbat
    mx = base_x + 2 + max_len * 60 / 212
    for yy in range(top - 30, top + step * 3 - 40, 22):
        d.line([(mx, yy), (mx, yy + 11)], fill=TEXT2, width=3)
    d.text((W // 2, 790), "Me’yordan qariyb 3,5 baravar ko‘p", font=font("Inter-Bold.otf", 54), fill=HILITE, anchor="mm")
    img.save(path)


# ---------- V4: o'lcham ----------

def v4_olcham(path):
    img, d = background()
    sarlavha(d, "PM2.5 qanchalik mayda?", "bir xil masshtabda")
    k = 6.4                    # piksel / mikrometr
    cx, cy = 560, 470
    r = 70 * k / 2             # soch tolasi kesimi ~70 mkm
    # soch: tolaning ko'ndalang kesimi, ichida tangacha halqalar
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 84, 52))
    for i, kk in enumerate((0.86, 0.68, 0.48)):
        d.ellipse([cx - r * kk, cy - r * kk, cx + r * kk, cy + r * kk], outline=(140, 100, 64), width=6)
    d.ellipse([cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2], fill=(96, 66, 42))
    d.text((cx, cy + r + 50), "Soch tolasi", font=font("Inter-Bold.otf", 50), fill=TEXT, anchor="mm")
    d.text((cx, cy + r + 100), "~70 mkm", font=font("Inter-SemiBold.otf", 42), fill=TEXT2, anchor="mm")

    for x, mkm, nom, rang in ((1130, 10, "PM10", BLUE), (1520, 2.5, "PM2.5", AMBER)):
        rr = mkm * k / 2
        d.ellipse([x - rr, cy + r - 2 * rr, x + rr, cy + r], fill=rgb(rang))
        d.text((x, cy + r + 50), nom, font=font("Inter-Bold.otf", 50), fill=TEXT, anchor="mm")
        d.text((x, cy + r + 100), f"{mkm:g} mkm".replace(".", ","), font=font("Inter-SemiBold.otf", 42),
               fill=TEXT2, anchor="mm")
    # PM2.5 juda kichik: lupa halqasi bilan ko'rsatamiz
    x, rr = 1520, 2.5 * k / 2
    d.ellipse([x - 46, cy + r - rr - 46, x + 46, cy + r - rr + 46], outline=HILITE, width=5)
    strelka(d, [(x + 150, cy + r - 230), (x + 50, cy + r - 60)], HILITE, qalinlik=6, uch=20)
    d.text((x + 160, cy + r - 280), "shu nuqta", font=font("Inter-SemiBold.otf", 40), fill=HILITE, anchor="mm")
    d.line([(160, cy + r + 2), (W - 160, cy + r + 2)], fill=AXIS, width=3)
    d.text((1330, 300), "Sochdan ~30 baravar ingichka", font=font("Inter-Bold.otf", 50), fill=HILITE, anchor="mm")
    img.save(path)


# ---------- V5: nafas yo'li ----------

def v5_nafas(path):
    img, d = background()
    sarlavha(d, "Zarrachalar qayergacha kiradi?", y=110)
    tana = (40, 74, 120)
    cx = 560
    # siluet: bosh, bo'yin, yelkalar, tana (pastki qismi kadr tagida yashirinadi)
    d.ellipse([cx - 92, 200, cx + 92, 400], fill=tana)
    d.polygon([(cx + 88, 300), (cx + 118, 322), (cx + 90, 340)], fill=tana)          # burun (profil)
    d.rectangle([cx - 46, 380, cx + 46, 450], fill=tana)
    d.rounded_rectangle([cx - 260, 440, cx + 260, 1100], radius=120, fill=tana)
    # nafas yo'li: burun bo'shlig'i -> tomoq -> traxeya -> bronxlar
    yo_l = (150, 196, 236)
    d.line([(cx + 70, 318), (cx + 20, 330), (cx + 10, 380), (cx, 470), (cx, 560)], fill=yo_l, width=14, joint="curve")
    o_pka = (178, 98, 116)
    for s in (-1, 1):
        d.rounded_rectangle([cx + s * 30 - (180 if s < 0 else 0), 520, cx + s * 30 + (180 if s > 0 else 0), 820],
                            radius=90, fill=o_pka)
        d.line([(cx, 560), (cx + s * 90, 620), (cx + s * 130, 720)], fill=yo_l, width=10, joint="curve")
        d.line([(cx + s * 90, 620), (cx + s * 160, 640)], fill=yo_l, width=7)
        d.line([(cx + s * 110, 680), (cx + s * 70, 760)], fill=yo_l, width=7)
    # katta zarrachalar burunda, mayda zarrachalar o'pkada
    for x, y in ((cx + 140, 300), (cx + 175, 330), (cx + 128, 342), (cx + 160, 280)):
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=rgb(BLUE))
    for i, (x, y) in enumerate(((cx - 120, 700), (cx - 80, 760), (cx - 150, 760), (cx + 110, 690), (cx + 150, 770),
                                (cx + 70, 740), (cx - 100, 640), (cx + 130, 620))):
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=rgb(AMBER), outline=(60, 30, 20), width=2)

    def yozuv(x, y, belgi_r, rang, bosh, izoh, ux, uy):
        d.ellipse([x - belgi_r, y + 34 - belgi_r, x + belgi_r, y + 34 + belgi_r], fill=rgb(rang))
        d.text((x + 50, y), bosh, font=font("Inter-Bold.otf", 52), fill=TEXT)
        d.text((x + 50, y + 70), izoh, font=font("Inter-SemiBold.otf", 40), fill=TEXT2)
        d.line([(x - 40, y + 34), (ux, uy)], fill=TEXT2, width=3)
        d.ellipse([ux - 7, uy - 7, ux + 7, uy + 7], fill=TEXT2)

    yozuv(1000, 270, 16, BLUE, "Katta zarrachalar (PM10)", "burun va tomoqda ushlanib qoladi", cx + 200, 312)
    yozuv(1000, 560, 8, AMBER, "Mayda zarrachalar (PM2.5)", "o‘pkaning eng chuqur qismigacha boradi", cx + 175, 760)
    img.save(path)


# ---------- V8: ikki termometr ----------

def ustun(img, x, y, w, h, nuqtalar):
    """Vertikal harorat ustuni: nuqtalar [(nisbiy balandlik 0=past, rang), ...]."""
    col = Image.new("RGB", (1, h))
    px = col.load()
    nuqtalar = sorted(nuqtalar)
    for j in range(h):
        u = 1 - j / (h - 1)
        for (u0, c0), (u1, c1) in zip(nuqtalar, nuqtalar[1:]):
            if u0 <= u <= u1:
                k = (u - u0) / (u1 - u0) if u1 > u0 else 0
                px[0, j] = tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
                break
    col = col.resize((w, h))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], radius=24, fill=255)
    img.paste(col, (x, y), mask)


def v8_termometr(path):
    img, d = background()
    sarlavha(d, "Havo harorati balandlik bo‘yicha", y=100)
    pw, ph, gap, py = 780, 640, 80, 180
    x0 = (W - 2 * pw - gap) // 2
    panellar = [("Odatda", [(0, ILIQ), (1, SOVUQ)], False),
                ("Qishki tun: inversiya", [(0, SOVUQ), (0.42, SOVUQ), (0.62, ILIQ), (0.78, ILIQ), (1, SOVUQ)], True)]
    for i, (nom, nuq, inv) in enumerate(panellar):
        x = x0 + i * (pw + gap)
        d.rounded_rectangle([x, py, x + pw, py + ph], radius=30, fill=CARD)
        d.rounded_rectangle([x, py, x + pw, py + 16], radius=8, fill=ILIQ if inv else SOVUQ)
        d.text((x + pw // 2, py + 70), nom, font=font("Inter-Bold.otf", 54), fill=TEXT, anchor="mm")
        ux, uy, uw, uh = x + 70, py + 135, 120, 420
        ustun(img, ux, uy, uw, uh, nuq)
        d = ImageDraw.Draw(img)
        lf = font("Inter-SemiBold.otf", 40)
        # yozuvlar ustun yonida
        if inv:
            d.text((ux + uw + 30, uy + 30), "sovuq", font=lf, fill=TEXT2)
            d.text((ux + uw + 30, uy + uh * 0.28), "iliq qatlam", font=font("Inter-Bold.otf", 42), fill=ILIQ)
            d.text((ux + uw + 30, uy + uh - 70), "sovuq va og‘ir", font=lf, fill=TEXT2)
        else:
            d.text((ux + uw + 30, uy + 30), "sovuq", font=lf, fill=TEXT2)
            d.text((ux + uw + 30, uy + uh - 70), "iliq va yengil", font=lf, fill=TEXT2)
        # tutun yo'li
        sx = x + pw - 150
        tut = (200, 200, 206)
        if inv:
            qy = uy + uh * 0.47
            strelka(d, [(sx, uy + uh - 10), (sx, qy + 30)], tut, qalinlik=12)
            d.line([(sx - 110, qy + 6), (sx + 110, qy + 6)], fill=ILIQ, width=10)
            strelka(d, [(sx - 6, qy + 40), (sx - 90, qy + 60)], tut, qalinlik=8, uch=20)
            strelka(d, [(sx + 6, qy + 40), (sx + 90, qy + 60)], tut, qalinlik=8, uch=20)
            d.text((sx, uy + uh + 10), "tutun qamaladi", font=font("Inter-SemiBold.otf", 36), fill=TEXT, anchor="mt")
        else:
            strelka(d, [(sx, uy + uh - 10), (sx, uy + 40)], tut, qalinlik=12)
            d.text((sx, uy + uh + 10), "tutun ko‘tariladi", font=font("Inter-SemiBold.otf", 36), fill=TEXT, anchor="mt")
    img.save(path)


# ---------- V11: manbalar ulushi ----------

def v11_manbalar(path):
    img, d = background()
    sarlavha(d, "PM2.5 qayerdan keladi?", "Toshkent, dekabr boshidagi laboratoriya tahlili")
    segmentlar = [("~50%", "Tabiiy chang", "cho‘l va tuproqdan", 50, AMBER),
                  ("38% gacha", "Yoqilg‘i yonishi", "zavod, transport, energetika", 38, BLUE),
                  ("~12%", "Qurilish", "maydonlardan", 12, AQUA)]
    x, y, uz, qal, oraliq = 140, 390, W - 280, 150, 4
    jami = sum(s[3] for s in segmentlar)
    for i, (foiz, nom, izoh, ulush, rang) in enumerate(segmentlar):
        w = uz * ulush / jami - (oraliq if i < len(segmentlar) - 1 else 0)
        r = 14
        d.rounded_rectangle([x, y, x + w, y + qal], radius=r, fill=rgb(rang))
        if i > 0:
            d.rectangle([x, y, x + r, y + qal], fill=rgb(rang))
        if i < len(segmentlar) - 1:
            d.rectangle([x + w - r, y, x + w, y + qal], fill=rgb(rang))
        # foiz segment ichida (to'q matn), nomi va izohi segment ostida
        d.text((x + w / 2, y + qal / 2), foiz, font=font("Inter-Black.otf", 64 if w > 400 else 46),
               fill=(16, 24, 40), anchor="mm")
        oxirgi = i == len(segmentlar) - 1
        tx, anc = (x + w, "ra") if oxirgi else (x, "la")
        d.text((tx, y + qal + 40), nom, font=font("Inter-Bold.otf", 50), fill=TEXT, anchor=anc)
        d.text((tx, y + qal + 108), izoh, font=font("Inter-SemiBold.otf", 38), fill=TEXT2, anchor=anc)
        x += w + oraliq
    d.text((W // 2, 790), "Qishda bularga isitish ham qo‘shiladi", font=font("Inter-Bold.otf", 52), fill=HILITE,
           anchor="mm")
    img.save(path)


# ---------- V14: tavsiyalar ----------

def belgi_telefon(d, cx, cy, rang):
    d.rounded_rectangle([cx - 40, cy - 70, cx + 40, cy + 70], radius=14, outline=rang, width=7)
    d.arc([cx - 26, cy - 30, cx + 26, cy + 22], 180, 360, fill=HILITE, width=8)
    d.line([(cx, cy - 4), (cx + 16, cy - 20)], fill=HILITE, width=5)
    d.line([(cx - 14, cy + 48), (cx + 14, cy + 48)], fill=rang, width=6)


def belgi_deraza(d, cx, cy, rang):
    d.ellipse([cx + 22, cy - 76, cx + 66, cy - 32], fill=HILITE)
    d.rectangle([cx - 62, cy - 50, cx + 42, cy + 66], outline=rang, width=7)
    d.line([(cx - 10, cy - 50), (cx - 10, cy + 66)], fill=rang, width=6)
    d.line([(cx - 62, cy + 8), (cx + 42, cy + 8)], fill=rang, width=6)


def belgi_uy(d, cx, cy, rang):
    d.polygon([(cx - 76, cy - 6), (cx, cy - 72), (cx + 76, cy - 6)], outline=rang, width=7)
    d.rectangle([cx - 58, cy - 8, cx + 58, cy + 68], outline=rang, width=7)
    # ichida gantel
    d.line([(cx - 26, cy + 30), (cx + 26, cy + 30)], fill=HILITE, width=8)
    for s in (-1, 1):
        d.rounded_rectangle([cx + s * 34 - 9, cy + 10, cx + s * 34 + 9, cy + 50], radius=4, fill=HILITE)


def belgi_niqob(d, cx, cy, rang):
    d.rounded_rectangle([cx - 58, cy - 36, cx + 58, cy + 40], radius=36, outline=rang, width=7)
    d.line([(cx, cy - 36), (cx, cy + 40)], fill=rang, width=5)
    d.line([(cx - 58, cy - 10), (cx - 84, cy - 30)], fill=rang, width=6)
    d.line([(cx - 58, cy + 18), (cx - 84, cy + 34)], fill=rang, width=6)
    d.line([(cx + 58, cy - 10), (cx + 84, cy - 30)], fill=rang, width=6)
    d.line([(cx + 58, cy + 18), (cx + 84, cy + 34)], fill=rang, width=6)
    d.ellipse([cx + 18, cy - 6, cx + 38, cy + 14], fill=HILITE)


def v14_tavsiyalar(path):
    img, d = background()
    sarlavha(d, "Iflos kunlarda nima qilish kerak?", y=105)
    kartalar = [(belgi_telefon, "Havo sifatini tekshiring", "maxsus ilova yoki xaritada"),
                (belgi_deraza, "Kunduzi shamollating", "ertalab emas, tushga yaqin"),
                (belgi_uy, "Sportni yopiq joyga", "juda iflos kunlarda"),
                (belgi_niqob, "FFP2 yoki N95 niqob", "oddiy niqob yetarli emas")]
    cw, ch, gx, gy = 800, 270, 60, 44
    x0, y0 = (W - 2 * cw - gx) // 2, 215
    for i, (belgi, bosh, izoh) in enumerate(kartalar):
        x, y = x0 + (i % 2) * (cw + gx), y0 + (i // 2) * (ch + gy)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=30, fill=CARD)
        d.ellipse([x + 26, y + 24, x + 84, y + 82], fill=HILITE)
        d.text((x + 55, y + 54), str(i + 1), font=font("Inter-Black.otf", 38), fill=(16, 24, 40), anchor="mm")
        belgi(d, x + 160, y + ch // 2 + 10, TEXT)
        d.text((x + 265, y + ch // 2 - 30), bosh, font=font("Inter-Bold.otf", 44), fill=TEXT, anchor="lm")
        d.text((x + 265, y + ch // 2 + 34), izoh, font=font("Inter-SemiBold.otf", 35), fill=TEXT2, anchor="lm")
    img.save(path)


# ---------- V15: xulosa ----------

def _rasm(nom, quti=None):
    im = Image.open(os.path.join(RASMLAR, nom)).convert("RGB")
    if quti:  # nisbiy (x0, y0, x1, y1)
        w, h = im.size
        im = im.crop((int(quti[0] * w), int(quti[1] * h), int(quti[2] * w), int(quti[3] * h)))
    return im


def _joylash(img, im, x, y, w, h, r=28):
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    ox, oy = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((ox, oy, ox + w, oy + h))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], radius=r, fill=255)
    img.paste(im, (x, y), mask)


def v15_xulosa(path):
    img, d = background()
    d.text((W // 2, 105), "Qisqacha", font=font("Inter-Bold.otf", 84), fill=TEXT, anchor="mm")
    plitkalar = [("V10-manbalar.jpg", (0.25, 0.25, 0.85, 0.85), "Chang va tutun"),
                 ("V7-inversiya.jpg", (0.0, 0.2, 0.6, 0.85), "Iliq “qopqoq”"),
                 ("V9-kesim.jpg", (0.25, 0.3, 1.0, 0.95), "Pastlik va shamolsizlik")]
    tw, th, gap = 520, 360, 60
    x0 = (W - (3 * tw + 2 * gap)) // 2
    for i, (nom, quti, matn) in enumerate(plitkalar):
        x = x0 + i * (tw + gap)
        _joylash(img, _rasm(nom, quti), x, 200, tw, th)
        d.text((x + 18, 590), f"{i + 1}", font=font("Inter-Black.otf", 70), fill=HILITE)
        d.text((x + 78, 608), matn, font=font("Inter-SemiBold.otf", 38), fill=TEXT)
    d.rounded_rectangle([W // 2 - 520, 712, W // 2 + 520, 812], radius=50, fill=CARD)
    d.text((W // 2, 762), "2026, yanvar–oktabr:  PM2.5  −28%", font=font("Inter-Bold.otf", 52), fill=HILITE,
           anchor="mm")
    img.save(path)


SLAYDLAR = {
    "V2": ("V2-meyor.png", v2_meyor),
    "V4": ("V4-olcham.png", v4_olcham),
    "V5": ("V5-nafas.png", v5_nafas),
    "V8": ("V8-termometr.png", v8_termometr),
    "V11": ("V11-manbalar.png", v11_manbalar),
    "V14": ("V14-tavsiyalar.png", v14_tavsiyalar),
    "V15": ("V15-xulosa.png", v15_xulosa),
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for kod in sys.argv[2:] or list(SLAYDLAR):
        nom, f = SLAYDLAR[kod]
        f(os.path.join(out, nom))
        print("saved", nom)
