"""Zaxira video (Toshkent havosi) illyustratsiyalari: tools/sahna.py bo'laklaridan, 2880x1620.

python3 tools/rasmlar_havo.py            # hammasi assets/havo/rasmlar/ ga
python3 tools/rasmlar_havo.py V7 V9      # faqat tanlanganlari
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from sahna import (DERAZA, ILIQ, MOVIY, NAVY, NAVY2, OQ, SARIQ, SOVUQ, W, H, Tuval, binolar, bulut, daraxtlar,  # noqa: E402
                   disk, gumbaz, iliq_qatlam, issiqxona, karkas, kran, mashina, strelka, termometr, toglar,
                   tuman, tutun, tv_minora, uy, yer, yomgir, yulduzlar, zarrachalar)

PAPKA = os.path.join(os.path.dirname(__file__), "..", "assets", "havo", "rasmlar")
Y0 = 1300                       # shahar yer chizig'i
MINORA_X, GUMBAZ_X = 1990, 760
CHOQQILAR = [(2350, 1.0, 420), (1700, 0.8, 380), (900, 0.65, 360), (300, 0.55, 300)]

TUNGI_OSMON = [(0, (8, 20, 42)), (0.55, (16, 42, 78)), (1, (28, 62, 104))]
KUNDUZGI_OSMON = [(0, (58, 128, 196)), (0.6, (140, 196, 230)), (1, (186, 220, 238))]
TUMANLI_OSMON = [(0, (112, 110, 104)), (0.55, (160, 150, 130)), (1, (178, 166, 142))]


def shahar(t, kunduz=True, minora_rang=None, bino_rang=None, yoqilgan=None, urug=11, gumbaz_bor=True, minora_bal=1000):
    bino_rang = bino_rang or ((44, 76, 118) if kunduz else (22, 44, 78))
    minora_rang = minora_rang or ((70, 100, 140) if kunduz else (30, 56, 94))
    binolar(t, Y0 - 60, tuple(max(0, c - 10) for c in bino_rang), deraza=(170, 205, 235) if kunduz else DERAZA,
            yoqilgan=0.04 if kunduz else 0.22, urug=urug + 7, bal=(220, 420), deraza_alfa=200)
    tv_minora(t, MINORA_X, Y0 - 10, minora_bal, minora_rang, chiroq=None if kunduz else SARIQ)
    if gumbaz_bor:
        gumbaz(t, GUMBAZ_X, Y0 - 20, 300, bino_rang, (40, 150, 175) if kunduz else (30, 105, 130))
    binolar(t, Y0, bino_rang, deraza=(185, 215, 240) if kunduz else DERAZA,
            yoqilgan=yoqilgan if yoqilgan is not None else (0.06 if kunduz else 0.4),
            urug=urug, bo_sh=[(MINORA_X - 150, MINORA_X + 150), (GUMBAZ_X - 200, GUMBAZ_X + 200)], bal=(140, 380))
    daraxtlar(t, Y0 + 8, (24, 70, 72) if kunduz else (14, 40, 48), urug=urug + 1)
    yer(t, Y0, (28, 48, 78) if kunduz else (12, 26, 48), rang2=(48, 60, 80) if kunduz else (26, 34, 52))


def tog_fon(t, kunduz=True, alfa=255, past=False):
    if past:
        # Uzoqdagi past adirlar: inversiya qatlami ulardan yuqorida aniq ko'rinsin
        toglar(t, 1130, 300, (30, 56, 92), urug=5, cho_qqilar=[(c[0], c[1], c[2] * 0.6) for c in CHOQQILAR], alfa=alfa)
        toglar(t, 1190, 150, (22, 44, 76), urug=9, alfa=alfa)
        return
    if kunduz:
        toglar(t, 1080, 520, (112, 146, 186), urug=5, qor=((236, 243, 250), 760), cho_qqilar=CHOQQILAR, alfa=alfa)
        toglar(t, 1180, 220, (86, 120, 162), urug=9, alfa=alfa)
    else:
        toglar(t, 1080, 520, (30, 56, 92), urug=5, qor=((150, 170, 200), 760), cho_qqilar=CHOQQILAR, alfa=alfa)
        toglar(t, 1180, 220, (22, 44, 76), urug=9, alfa=alfa)


def mo_rilar(t, xlar, bal=260, rang=(60, 80, 110)):
    natija = []
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    for x in xlar:
        d.rectangle(t.p(x - 16, Y0 - bal, x + 16, Y0), fill=rang + (255,))
        d.rectangle(t.p(x - 20, Y0 - bal, x + 20, Y0 - bal + 18), fill=(190, 60, 60, 255))
        natija.append((x, Y0 - bal))
    t.ustiga(q)
    return natija


# ---------- sahnalar ----------

def tiniq_kun():
    t = Tuval(KUNDUZGI_OSMON)
    disk(t, 2480, 300, 78, (255, 230, 150), nur=0.9)
    bulut(t, 700, 300, 420, (245, 248, 252), alfa=210, urug=3)
    bulut(t, 1500, 220, 300, (245, 248, 252), alfa=180, urug=4)
    tog_fon(t, True)
    shahar(t, True)
    return t


def tumanli_kun():
    t = Tuval(TUMANLI_OSMON)
    disk(t, 2480, 300, 70, (238, 214, 170), nur=0.35)
    tog_fon(t, True, alfa=90)
    tuman(t, 500, 1000, (168, 158, 138), alfa=150, blob=False)
    shahar(t, True, bino_rang=(84, 96, 112), minora_rang=(104, 112, 124))
    tuman(t, 650, 1320, (172, 160, 138), alfa=185, urug=9)
    return t


def v1_ikki_kun(yol):
    a, b = tiniq_kun().kichik(), tumanli_kun().kichik()
    maska = Image.new("L", (W, H), 0)
    ImageDraw.Draw(maska).rectangle([W // 2, 0, W, H], fill=255)
    maska = maska.filter(ImageFilter.GaussianBlur(6))
    img = Image.composite(b, a, maska).convert("RGBA")
    q = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(q).rectangle([W // 2 - 4, 0, W // 2 + 4, H], fill=(255, 255, 255, 230))
    img = Image.alpha_composite(img, q)
    img.convert("RGB").save(yol, quality=94)


def v3_qopqoq(yol, oy=True):
    """yol=None bo'lsa saqlamaydi, Tuval qaytaradi (thumbnail uchun)."""
    t = Tuval(TUNGI_OSMON)
    yulduzlar(t, 220, 620, urug=21)
    if oy:
        disk(t, 420, 230, 46, (240, 236, 210), nur=0.6)
    tog_fon(t, False)
    shahar(t, False, minora_bal=470)
    tuman(t, 760, 1330, (120, 100, 82), alfa=175, urug=31)
    tutun(t, 1180, 1130, "yoyiq", chegara=800, rang=(140, 125, 110), alfa=120, urug=4)
    tutun(t, 2400, 1100, "yoyiq", chegara=800, rang=(140, 125, 110), alfa=120, urug=5)
    # Qozon qopqog'i: yassi gumbaz, chetida halqa, tepasida tutqich
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    x0, x1, y_chet, y_tepa = 150, 2730, 790, 470
    d.pieslice(t.p(x0, y_tepa, x1, y_chet + (y_chet - y_tepa)), 180, 360, fill=(250, 170, 110, 70))
    d.arc(t.p(x0, y_tepa, x1, y_chet + (y_chet - y_tepa)), 180, 360, fill=(255, 210, 160, 230), width=9 * t.k)
    d.rounded_rectangle(t.p(x0 - 30, y_chet - 14, x1 + 30, y_chet + 14), radius=14 * t.k, fill=(255, 196, 140, 210))
    cx = (x0 + x1) / 2
    d.rounded_rectangle(t.p(cx - 110, y_tepa - 70, cx + 110, y_tepa - 10), radius=30 * t.k, fill=(255, 200, 150, 230))
    d.rectangle(t.p(cx - 22, y_tepa - 14, cx + 22, y_tepa + 6), fill=(255, 200, 150, 230))
    t.ustiga(q)
    q = t.qatlam()
    ImageDraw.Draw(q).arc(t.p(x0 + 180, y_tepa + 40, x1 - 900, y_chet + (y_chet - y_tepa) - 60), 200, 255,
                          fill=(255, 255, 255, 170), width=14 * t.k)
    t.ustiga(q, blur=4)
    return t.saqla(yol) if yol else t


def v6_oddiy_kun(yol):
    t = Tuval(KUNDUZGI_OSMON)
    disk(t, 2450, 260, 78, (255, 230, 150), nur=0.9)
    tog_fon(t, True)
    shahar(t, True)
    for i, (x, y) in enumerate(mo_rilar(t, [520, 1320, 2560], bal=300)):
        tutun(t, x, y, "yuqori", rang=(205, 205, 210), alfa=170, urug=40 + i, uzunlik=1.5, shamol=0.5)
    for x in (900, 1650, 2250):
        strelka(t, [(x, 980), (x - 60, 760), (x + 40, 520), (x, 330)], (255, 236, 190), qalinlik=12, alfa=200, uzuq=True)
    termometr(t, 150, 560, 230, SOVUQ, daraja=0.3)
    termometr(t, 150, 1200, 230, ILIQ, daraja=0.85)
    t.saqla(yol)


def v7_inversiya(yol):
    t = Tuval(TUNGI_OSMON)
    yulduzlar(t, 260, 560, urug=7)
    disk(t, 2500, 210, 50, (240, 236, 210), nur=0.6)
    tog_fon(t, False, past=True)
    shahar(t, False, minora_bal=760)
    tuman(t, 720, 1330, (118, 98, 80), alfa=170, urug=12)
    for i, (x, y) in enumerate(mo_rilar(t, [520, 1320, 2560], bal=300, rang=(40, 60, 90))):
        tutun(t, x, y, "yoyiq", chegara=720, rang=(160, 145, 130), alfa=150, urug=60 + i, uzunlik=1.6)
    iliq_qatlam(t, 640, 150, alfa=135)
    zarrachalar(t, 0, W, 780, 1280, 380, (205, 185, 155), r=(2.5, 5), urug=3, alfa=(70, 160))
    termometr(t, 150, 520, 230, ILIQ, daraja=0.8)
    termometr(t, 150, 1200, 230, SOVUQ, daraja=0.25)
    t.saqla(yol)


def v9_kesim(yol):
    t = Tuval(TUNGI_OSMON)
    yulduzlar(t, 300, 700, urug=17)
    disk(t, 360, 220, 46, (240, 236, 210), nur=0.6)
    # O'ngda baland tog'lar (sharq), chapda tekislik, o'rtada pastlik
    toglar(t, 1300, 900, (36, 66, 106), urug=23, qor=((190, 205, 228), 640),
           cho_qqilar=[(2500, 1.0, 700), (2050, 0.72, 520)], x0=1450)
    toglar(t, 1320, 700, (26, 52, 88), urug=29, cho_qqilar=[(2650, 0.9, 600), (2200, 0.55, 420)], x0=1600)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    profil = [(0, 1250), (400, 1262), (800, 1300), (1300, 1305), (1600, 1270), (1900, 1180), (2300, 1000), (2880, 820),
              (2880, 1620), (0, 1620)]
    d.polygon([tuple(t.p(*xy)) for xy in profil], fill=(46, 40, 52, 255))
    for k, rang in ((50, (58, 48, 58)), (150, (68, 56, 62))):
        d.polygon([tuple(t.p(x, y + k)) for x, y in profil[:8]] + [tuple(t.p(2880, 1620)), tuple(t.p(0, 1620))], fill=rang + (255,))
    t.ustiga(q)
    binolar(t, 1300, (30, 54, 90), yoqilgan=0.35, urug=5, x0=560, x1=1480, bal=(80, 190))
    tv_minora(t, 1040, 1300, 420, (40, 66, 104), chiroq=SARIQ)
    tuman(t, 840, 1310, (118, 98, 80), alfa=150, blob=True, x0=0, x1=2100, urug=8, chet=320)
    iliq_qatlam(t, 800, 90, x0=80, x1=1980)
    for (a, b, c, d_) in [((2650, 760), (2350, 880), (1900, 1080), (1500, 1220)),
                          ((2500, 560), (2150, 760), (1800, 1000), (1350, 1180)),
                          ((2200, 640), (1900, 860), (1650, 1060), (1250, 1230))]:
        strelka(t, [a, b, c, d_], SOVUQ, qalinlik=13, alfa=225)
    # Shamolsiz: bayroqcha osilib turibdi
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    d.rectangle(t.p(298, 1010, 306, 1258), fill=(200, 210, 225, 255))
    d.polygon([tuple(t.p(306, 1020)), tuple(t.p(330, 1022)), tuple(t.p(318, 1120)), tuple(t.p(306, 1110))], fill=(235, 110, 90, 255))
    t.ustiga(q)
    t.saqla(yol)


def v10_manbalar(yol):
    t = Tuval([(0, (128, 120, 108)), (0.6, (176, 158, 128)), (1, (190, 172, 140))])
    disk(t, 1500, 260, 64, (245, 222, 175), nur=0.4)
    tog_fon(t, True, alfa=70)
    binolar(t, Y0 - 120, (110, 112, 118), yoqilgan=0, urug=3, bal=(160, 340))
    tv_minora(t, 2050, Y0 - 120, 760, (112, 114, 122))
    tuman(t, 600, 1250, (176, 160, 132), alfa=120, blob=False)
    # Chapda cho'l va chang bo'roni
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    for i, (cx, w, h) in enumerate([(120, 700, 150), (420, 640, 110), (60, 500, 80)]):
        d.ellipse(t.p(cx - w / 2, Y0 - h, cx + w / 2, Y0 + h), fill=(206, 172, 112, 255) if i != 1 else (220, 186, 124, 255))
    t.ustiga(q)
    zarrachalar(t, 0, 760, 700, 1250, 1200, (196, 160, 100), r=(2, 6), urug=4, alfa=(80, 200))
    for y in (820, 960, 1100):
        strelka(t, [(40, y + 40), (260, y - 40), (520, y + 30), (760, y - 20)], (214, 176, 112), qalinlik=12, alfa=220)
    # Uylar va mo'rilar
    for i, x in enumerate((860, 1010, 1160)):
        mx, my = uy(t, x, Y0, 120, 110, (196, 176, 150), (150, 70, 60))
        tutun(t, mx, my, "yuqori", rang=(120, 116, 112), alfa=170, urug=80 + i, uzunlik=1.2, shamol=0.3)
    # Zavod
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    d.rectangle(t.p(1700, Y0 - 230, 2080, Y0), fill=(92, 96, 108, 255))
    for i in range(4):
        d.polygon([tuple(t.p(1700 + i * 95, Y0 - 230)), tuple(t.p(1795 + i * 95, Y0 - 230)), tuple(t.p(1795 + i * 95, Y0 - 300))], fill=(92, 96, 108, 255))
    t.ustiga(q)
    for i, x in enumerate((1760, 1880)):
        q = t.qatlam()
        ImageDraw.Draw(q).rectangle(t.p(x - 18, Y0 - 560, x + 18, Y0 - 230), fill=(110, 112, 122, 255))
        ImageDraw.Draw(q).rectangle(t.p(x - 22, Y0 - 560, x + 22, Y0 - 540), fill=(190, 60, 60, 255))
        t.ustiga(q)
        tutun(t, x, Y0 - 560, "yuqori", rang=(110, 106, 104), alfa=190, urug=90 + i, uzunlik=1.6, shamol=0.7)
    # Qurilish
    kran(t, 2380, Y0, 620, (230, 170, 40))
    karkas(t, 2470, Y0, 300, 6, (150, 140, 128))
    zarrachalar(t, 2250, 2880, 1060, 1300, 500, (190, 170, 140), r=(3, 8), urug=9, alfa=(70, 170))
    # Yo'l va mashinalar
    yer(t, Y0, (70, 66, 64), rang2=(56, 56, 60))
    for i, (x, rang) in enumerate(((1250, (60, 150, 190)), (1500, (210, 70, 70)), (2000, (240, 200, 60)))):
        ex, ey = mashina(t, x, Y0 + 104, 190, rang, chiroq=False)
        tutun(t, ex - 10, ey, "yuqori", rang=(150, 146, 140), alfa=140, urug=110 + i, uzunlik=0.45, shamol=-1.6)
    t.saqla(yol)


def v12_isitish(yol):
    t = Tuval(TUNGI_OSMON)
    yulduzlar(t, 200, 520, urug=33)
    disk(t, 2450, 220, 46, (240, 236, 210), nur=0.6)
    tog_fon(t, False)
    binolar(t, Y0 - 80, (22, 44, 78), yoqilgan=0.45, urug=41, bal=(200, 420))
    tv_minora(t, 600, Y0 - 80, 820, (30, 56, 94), chiroq=SARIQ)
    tuman(t, 760, 1330, (110, 92, 78), alfa=150, urug=14)
    yer(t, Y0, (14, 28, 50))
    for i, x in enumerate((140, 330, 520, 710, 900, 1090)):
        mx, my = uy(t, x, Y0 + 40, 150, 130, (64, 72, 96), (40, 30, 40))
        tutun(t, mx, my, "yoyiq", chegara=760, rang=(150, 140, 130), alfa=150, urug=130 + i, uzunlik=1.4)
    for i, x in enumerate((1450, 1850, 2250)):
        issiqxona(t, x, Y0 + 40, 360, 170)
    q = t.qatlam()
    ImageDraw.Draw(q).rectangle(t.p(2700 - 18, Y0 + 40 - 340, 2700 + 18, Y0 + 40), fill=(56, 62, 80, 255))
    t.ustiga(q)
    tutun(t, 2700, Y0 + 40 - 340, "yoyiq", chegara=760, rang=(150, 140, 130), alfa=170, urug=150, uzunlik=1.6)
    iliq_qatlam(t, 700, 100, alfa=80)
    t.saqla(yol)


def v13_yomgir(yol):
    t = Tuval([(0, (44, 66, 96)), (0.5, (96, 140, 182)), (1, (160, 205, 232))])
    # O'ngda osmon tiniqlashmoqda
    q = t.qatlam()
    ImageDraw.Draw(q).rectangle(t.p(1700, 0, W, H), fill=(120, 185, 230, 255))
    t.ustiga(q, blur=260)
    disk(t, 2500, 300, 74, (255, 230, 150), nur=0.9)
    tog_fon(t, True)
    shahar(t, True)
    for i, (x, y, w) in enumerate(((300, 230, 700), (850, 300, 820), (1400, 210, 640), (200, 420, 520), (1100, 470, 600))):
        bulut(t, x, y, w, (70, 86, 110), alfa=245, urug=50 + i)
    yomgir(t, 0, 1800, 380, 1300, n=900, urug=7)
    zarrachalar(t, 0, 1750, 520, 1290, 500, (150, 130, 105), r=(2.5, 5), urug=8, alfa=(120, 220))
    for y in (560, 700, 840):
        strelka(t, [(1300, y), (1700, y - 60), (2150, y + 50), (2700, y - 10)], (240, 248, 255), qalinlik=10, alfa=190)
    t.saqla(yol)


SAHNALAR = {
    "V1": ("V1-ikki-kun.jpg", v1_ikki_kun),
    "V3": ("V3-qopqoq.jpg", v3_qopqoq),
    "V6": ("V6-oddiy-kun.jpg", v6_oddiy_kun),
    "V7": ("V7-inversiya.jpg", v7_inversiya),
    "V9": ("V9-kesim.jpg", v9_kesim),
    "V10": ("V10-manbalar.jpg", v10_manbalar),
    "V12": ("V12-isitish.jpg", v12_isitish),
    "V13": ("V13-yomgir.jpg", v13_yomgir),
}


if __name__ == "__main__":
    os.makedirs(PAPKA, exist_ok=True)
    tanlov = sys.argv[1:] or list(SAHNALAR)
    for kod in tanlov:
        nom, f = SAHNALAR[kod]
        f(os.path.join(PAPKA, nom))
        print("saved", nom)
