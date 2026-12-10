"""Flat-vektor sahnalar uchun chizish bo'laklari (kanal uslubi: to'q ko'k, moviy, sariq).

AI rasm vositasi ishlamaganda yoki aniq ilmiy sxema kerak bo'lganda rasmlar shu bo'laklardan yig'iladi.
Hamma narsa 2 baravar katta chiziladi va oxirida kichraytiriladi: chiziqlar silliq chiqadi.
Koordinatalar yakuniy o'lchamda (sukut 2880x1620) beriladi.
"""
import math
import bisect
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 2880, 1620
SS = 2

NAVY, NAVY2 = (15, 39, 71), (6, 16, 34)
SARIQ, MOVIY, OQ = (255, 200, 61), (64, 214, 230), (240, 244, 250)
ILIQ, SOVUQ = (240, 120, 70), (90, 170, 245)
DERAZA = (255, 214, 120)


def gradient(o, ranglar):
    """Vertikal gradient. ranglar: [(nisbat 0..1, (r,g,b)), ...]."""
    w, h = o
    ustun = Image.new("RGB", (1, h))
    px = ustun.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(ranglar) - 1):
            (t0, c0), (t1, c1) = ranglar[i], ranglar[i + 1]
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                px[0, y] = tuple(int(c0[j] + (c1[j] - c0[j]) * u) for j in range(3))
                break
    return ustun.resize((w, h))


class Tuval:
    def __init__(self, osmon, w=W, h=H, ss=SS):
        self.w, self.h, self.k = w, h, ss
        self.img = gradient((w * ss, h * ss), osmon).convert("RGBA")

    def qatlam(self):
        return Image.new("RGBA", self.img.size, (0, 0, 0, 0))

    def p(self, *v):
        return [round(x * self.k) for x in v]

    def ustiga(self, q, blur=0, alfa=1.0):
        if blur:
            q = q.filter(ImageFilter.GaussianBlur(blur * self.k))
        if alfa < 1:
            q.putalpha(q.getchannel("A").point(lambda a: int(a * alfa)))
        self.img = Image.alpha_composite(self.img, q)

    def saqla(self, yol):
        self.img.resize((self.w, self.h), Image.LANCZOS).convert("RGB").save(yol, quality=94)
        return yol

    def kichik(self):
        return self.img.resize((self.w, self.h), Image.LANCZOS)


# ---------- osmon ----------

def yulduzlar(t, n, y_max, urug=1, yorqinlik=170):
    rng = random.Random(urug)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    for _ in range(n):
        x, y, r = rng.uniform(0, t.w), rng.uniform(0, y_max), rng.uniform(0.8, 2.6)
        a = rng.randint(70, yorqinlik)
        d.ellipse(t.p(x - r, y - r, x + r, y + r), fill=(220, 232, 255, a))
    t.ustiga(q)


def disk(t, x, y, r, rang, nur=1.0, nur_r=3.2):
    q = t.qatlam()
    ImageDraw.Draw(q).ellipse(t.p(x - r * nur_r, y - r * nur_r, x + r * nur_r, y + r * nur_r), fill=rang + (int(70 * nur),))
    t.ustiga(q, blur=r * 1.1)
    q = t.qatlam()
    ImageDraw.Draw(q).ellipse(t.p(x - r, y - r, x + r, y + r), fill=rang + (255,))
    t.ustiga(q)


def bulut(t, x, y, w, rang, alfa=255, urug=3, blur=0):
    rng = random.Random(urug)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    h = w * 0.32
    d.rounded_rectangle(t.p(x - w / 2, y - h * 0.35, x + w / 2, y + h * 0.35), radius=h * 0.35 * t.k, fill=rang + (alfa,))
    for i in range(5):
        cx = x - w * 0.32 + i * w * 0.16 + rng.uniform(-w * 0.03, w * 0.03)
        r = h * rng.uniform(0.45, 0.75) * (1.15 if i in (1, 2) else 1)
        d.ellipse(t.p(cx - r, y - r * 0.9 - h * 0.15, cx + r, y + r * 0.9 - h * 0.15), fill=rang + (alfa,))
    t.ustiga(q, blur=blur)


# ---------- relyef ----------

def tizma(w, y_asos, balandlik, urug, qadam=24, silliq=0.55, cho_qqilar=None):
    """Tog' tizmasi nuqtalari (midpoint displacement + ixtiyoriy aniq cho'qqilar)."""
    rng = random.Random(urug)
    n = 2 ** math.ceil(math.log2(w / qadam))
    ys = [0.0] * (n + 1)
    ys[0], ys[n] = rng.uniform(0.2, 0.6), rng.uniform(0.2, 0.6)
    step, amp = n, 1.0
    while step > 1:
        half = step // 2
        for i in range(half, n, step):
            ys[i] = (ys[i - half] + ys[i + half]) / 2 + rng.uniform(-amp, amp) * 0.5
        step, amp = half, amp * silliq
    mn, mx = min(ys), max(ys)
    nuqtalar = []
    for i, v in enumerate(ys):
        x = i * w / n
        u = (v - mn) / (mx - mn + 1e-9)
        if cho_qqilar:
            for cx, ch, cw in cho_qqilar:
                u = max(u, ch * max(0.0, 1 - abs(x - cx) / cw) ** 1.3)
        nuqtalar.append((x, y_asos - u * balandlik))
    return nuqtalar


def toglar(t, y_asos, balandlik, rang, urug=5, qor=None, cho_qqilar=None, x0=0, x1=None, blur=0, alfa=255):
    x1 = t.w if x1 is None else x1
    nuq = [(x0 + x, y) for x, y in tizma(x1 - x0, y_asos, balandlik, urug, cho_qqilar=cho_qqilar)]
    poly = nuq + [(x1, t.h), (x0, t.h)]
    q = t.qatlam()
    ImageDraw.Draw(q).polygon([tuple(t.p(*xy)) for xy in poly], fill=rang + (alfa,))
    if qor:
        qor_rang, qor_y = qor
        rng = random.Random(urug + 99)
        maska = Image.new("L", q.size, 0)
        ImageDraw.Draw(maska).polygon([tuple(t.p(*xy)) for xy in poly], fill=255)
        # Qor chizig'i tizma shaklini kuzatadi: cho'qqi qancha baland bo'lsa, qor shuncha chuqur,
        # lekin hech qachon qor_y dan pastga tushmaydi; orada tik "jilg'a"lar bor.
        xs = [x for x, _ in nuq]
        ys = [y for _, y in nuq]

        def tizma_y(x):
            i = max(1, min(len(xs) - 1, bisect.bisect_left(xs, x)))
            xa, xb, ya, yb = xs[i - 1], xs[i], ys[i - 1], ys[i]
            return ya if xb == xa else ya + (yb - ya) * (x - xa) / (xb - xa)

        chiziq = [(x0, tizma_y(x0))]
        x = x0
        while x < x1:
            x += rng.uniform(14, 30)
            yr = tizma_y(x)
            if yr >= qor_y:
                chiziq.append((x, yr - 4))
                continue
            chuqur = (qor_y - yr) * rng.uniform(0.38, 0.62)
            if rng.random() < 0.22:
                chuqur *= rng.uniform(1.25, 1.6)
            chiziq.append((x, min(qor_y, yr + chuqur)))
        qm = Image.new("L", q.size, 0)
        ImageDraw.Draw(qm).polygon([tuple(t.p(*xy)) for xy in chiziq + [(x1, 0), (x0, 0)]], fill=255)
        qm = ImageChops.multiply(qm, maska)
        qq = Image.new("RGBA", q.size, qor_rang + (0,))
        qq.putalpha(qm.point(lambda a: int(a * alfa / 255)))
        q = Image.alpha_composite(q, qq)
    t.ustiga(q, blur=blur)
    return nuq


# ---------- shahar ----------

def tv_minora(t, cx, y0, bal, rang, chiroq=None):
    """Toshkent teleminorasiga o'xshash siluet: uch oyoqli asos, ingichka ustun, kuzatuv "tarelkasi", shpil."""
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    k = bal / 1000
    oyoq_y = y0 - 260 * k
    for dx in (-110, 0, 110):
        d.polygon([tuple(t.p(cx + dx * k - 9 * k, y0)), tuple(t.p(cx + dx * k + 9 * k, y0)),
                   tuple(t.p(cx + 8 * k, oyoq_y)), tuple(t.p(cx - 8 * k, oyoq_y))], fill=rang + (255,))
    for yy, ww in ((y0 - 90 * k, 75), (y0 - 175 * k, 40)):
        d.rectangle(t.p(cx - ww * k, yy - 5 * k, cx + ww * k, yy + 5 * k), fill=rang + (255,))
    d.polygon([tuple(t.p(cx - 20 * k, oyoq_y)), tuple(t.p(cx + 20 * k, oyoq_y)),
               tuple(t.p(cx + 12 * k, y0 - 700 * k)), tuple(t.p(cx - 12 * k, y0 - 700 * k))], fill=rang + (255,))
    d.ellipse(t.p(cx - 48 * k, y0 - 625 * k, cx + 48 * k, y0 - 600 * k), fill=rang + (255,))
    d.ellipse(t.p(cx - 72 * k, y0 - 712 * k, cx + 72 * k, y0 - 668 * k), fill=rang + (255,))
    d.rectangle(t.p(cx - 58 * k, y0 - 735 * k, cx + 58 * k, y0 - 700 * k), fill=rang + (255,))
    d.polygon([tuple(t.p(cx - 9 * k, y0 - 735 * k)), tuple(t.p(cx + 9 * k, y0 - 735 * k)),
               tuple(t.p(cx + 4 * k, y0 - 880 * k)), tuple(t.p(cx - 4 * k, y0 - 880 * k))], fill=rang + (255,))
    d.rectangle(t.p(cx - 2.5 * k, y0 - 1000 * k, cx + 2.5 * k, y0 - 880 * k), fill=rang + (255,))
    if chiroq:
        for i in range(-3, 4):
            d.ellipse(t.p(cx + i * 17 * k - 4 * k, y0 - 694 * k, cx + i * 17 * k + 4 * k, y0 - 686 * k), fill=chiroq + (255,))
    t.ustiga(q)
    if chiroq:
        disk(t, cx, y0 - 1000 * k, 7 * k, (255, 90, 80), nur=0.8)


def gumbaz(t, cx, y0, w, rang, gumbaz_rang):
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    h = w * 0.55
    d.rectangle(t.p(cx - w / 2, y0 - h, cx + w / 2, y0), fill=rang + (255,))
    d.rectangle(t.p(cx - w * 0.2, y0 - h * 0.62, cx + w * 0.2, y0), fill=tuple(max(0, c - 12) for c in rang) + (255,))
    d.pieslice(t.p(cx - w * 0.3, y0 - h - w * 0.32, cx + w * 0.3, y0 - h + w * 0.28), 180, 360, fill=gumbaz_rang + (255,))
    for s in (-1, 1):
        mx = cx + s * (w / 2 + w * 0.06)
        d.rectangle(t.p(mx - w * 0.045, y0 - h * 1.75, mx + w * 0.045, y0), fill=rang + (255,))
        d.pieslice(t.p(mx - w * 0.06, y0 - h * 1.75 - w * 0.07, mx + w * 0.06, y0 - h * 1.75 + w * 0.05), 180, 360, fill=gumbaz_rang + (255,))
    t.ustiga(q)


def binolar(t, y0, rang, deraza=DERAZA, yoqilgan=0.35, urug=11, x0=0, x1=None, bo_sh=(), bal=(150, 460), deraza_alfa=255):
    """Ko'p qavatli uylar qatori. bo_sh: [(x_a, x_b)] binolar qo'yilmaydigan oraliqlar."""
    x1 = t.w if x1 is None else x1
    rng = random.Random(urug)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    x = x0 - 20
    while x < x1:
        w = rng.choice([90, 110, 130, 150, 180])
        if any(a - w < x < b for a, b in bo_sh):
            x += 40
            continue
        h = rng.uniform(*bal)
        tus = tuple(min(255, max(0, c + rng.randint(-8, 8))) for c in rang)
        d.rectangle(t.p(x, y0 - h, x + w, y0), fill=tus + (255,))
        if rng.random() < 0.3:
            d.rectangle(t.p(x + w * 0.3, y0 - h - 18, x + w * 0.45, y0 - h), fill=tus + (255,))
        for yy in range(int(y0 - h + 22), int(y0 - 20), 34):
            for xx in range(int(x + 14), int(x + w - 20), 26):
                if rng.random() < yoqilgan:
                    d.rectangle(t.p(xx, yy, xx + 11, yy + 15), fill=deraza + (deraza_alfa,))
        x += w + rng.choice([0, 6, 14, 24])
    t.ustiga(q)


def yer(t, y0, rang, rang2=None):
    q = t.qatlam()
    ImageDraw.Draw(q).rectangle(t.p(0, y0, t.w, t.h), fill=rang + (255,))
    if rang2:
        ImageDraw.Draw(q).rectangle(t.p(0, y0 + 70, t.w, y0 + 110), fill=rang2 + (255,))
        for x in range(0, t.w, 120):
            ImageDraw.Draw(q).rectangle(t.p(x, y0 + 88, x + 60, y0 + 92), fill=(220, 220, 220, 150))
    t.ustiga(q)


def daraxtlar(t, y0, rang, urug=4, x0=0, x1=None, zichlik=60):
    x1 = t.w if x1 is None else x1
    rng = random.Random(urug)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    x = x0
    while x < x1:
        r = rng.uniform(18, 30)
        d.rectangle(t.p(x - 3, y0 - r, x + 3, y0), fill=rang + (255,))
        d.ellipse(t.p(x - r * 0.7, y0 - r * 2.6, x + r * 0.7, y0 - r * 0.6), fill=rang + (255,))
        x += rng.uniform(zichlik * 0.6, zichlik * 1.4)
    t.ustiga(q)


# ---------- havo ----------

def tuman(t, y_tepa, y_past, rang, alfa=200, urug=8, blob=True, x0=0, x1=None, chet=0):
    """Pastga qarab quyuqlashadigan tuman qatlami (yuqori cheti yumshoq)."""
    x1 = t.w if x1 is None else x1
    g = Image.new("L", (1, t.h * t.k))
    px = g.load()
    for y in range(t.h * t.k):
        yy = y / t.k
        if yy < y_tepa:
            a = 0
        elif yy > y_past:
            a = alfa
        else:
            u = (yy - y_tepa) / (y_past - y_tepa)
            a = int(alfa * (u * u * (3 - 2 * u)))
        px[0, y] = a
    maska = g.resize((round((x1 - x0) * t.k), t.h * t.k))
    if chet:
        # chap/o'ng chetlari yumshoq o'tadi (to'rtburchak chegarasi ko'rinmasin)
        gx = Image.new("L", (maska.width, 1))
        pxx = gx.load()
        for x in range(maska.width):
            u = min(x, maska.width - 1 - x) / (chet * t.k)
            u = max(0.0, min(1.0, u))
            pxx[x, 0] = int(255 * u * u * (3 - 2 * u))
        maska = ImageChops.multiply(maska, gx.resize(maska.size))
    q = t.qatlam()
    tum = Image.new("RGBA", maska.size, rang + (0,))
    tum.putalpha(maska)
    q.paste(tum, (round(x0 * t.k), 0))
    t.ustiga(q)
    if blob:
        rng = random.Random(urug)
        q = t.qatlam()
        d = ImageDraw.Draw(q)
        for _ in range(int((x1 - x0) / 60)):
            x = rng.uniform(x0, x1)
            y = rng.uniform(y_tepa + (y_past - y_tepa) * 0.25, y_past)
            r = rng.uniform(80, 220)
            d.ellipse(t.p(x - r * 1.8, y - r * 0.5, x + r * 1.8, y + r * 0.5), fill=rang + (int(alfa * 0.25),))
        t.ustiga(q, blur=40)


def tutun(t, x, y, rejim="yuqori", chegara=None, rang=(170, 170, 175), alfa=150, urug=2, uzunlik=1.0, shamol=0.0):
    """Mo'ri tutuni. rejim: "yuqori" (ko'tarilib tarqaladi) yoki "yoyiq" (chegarada to'xtab yon tomonga yoyiladi)."""
    rng = random.Random(urug)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    cx, cy, r = x, y, 10
    yo_nalish = rng.choice([-1, 1])
    for i in range(int(42 * uzunlik)):
        if rejim == "yoyiq" and chegara is not None and cy <= chegara + 10:
            cx += yo_nalish * rng.uniform(14, 26)
            cy = chegara + 10 + rng.uniform(-6, 12)
            r = min(r + 1.2, 46)
        else:
            cy -= rng.uniform(12, 20)
            cx += shamol * 8 + rng.uniform(-5, 6)
            r += rng.uniform(1.0, 2.6)
        a = int(alfa * max(0.0, 1 - i / (42 * uzunlik)) ** (0.6 if rejim == "yoyiq" else 1.0))
        d.ellipse(t.p(cx - r, cy - r, cx + r, cy + r), fill=rang + (a,))
    t.ustiga(q, blur=7)


def iliq_qatlam(t, y, qalinlik, rang=ILIQ, alfa=110, x0=0, x1=None):
    """Inversiya qatlami: yuqori va pastki chetlari yumshoq, iliq rangli polosa, ustida ingichka yaltiroq chiziq."""
    x1 = t.w if x1 is None else x1
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    d.rounded_rectangle(t.p(x0 - 40, y - qalinlik / 2, x1 + 40, y + qalinlik / 2), radius=qalinlik / 2 * t.k, fill=rang + (alfa,))
    t.ustiga(q, blur=qalinlik * 0.28)
    q = t.qatlam()
    ImageDraw.Draw(q).line(t.p(x0, y + qalinlik * 0.42, x1, y + qalinlik * 0.42), fill=(255, 190, 120, 150), width=3 * t.k)
    t.ustiga(q, blur=1.2)


def bezier(nuqtalar, n=60):
    natija = []
    for i in range(n + 1):
        u = i / n
        pts = list(nuqtalar)
        while len(pts) > 1:
            pts = [((1 - u) * a[0] + u * b[0], (1 - u) * a[1] + u * b[1]) for a, b in zip(pts, pts[1:])]
        natija.append(pts[0])
    return natija


def strelka(t, nazorat, rang, qalinlik=14, alfa=235, uch=True, uzuq=False, blur=0):
    yo_l = bezier(nazorat)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    oxir = len(yo_l) - (6 if uch else 0)
    for i in range(oxir - 1):
        if uzuq and (i // 4) % 2:
            continue
        d.line([tuple(t.p(*yo_l[i])), tuple(t.p(*yo_l[i + 1]))], fill=rang + (alfa,), width=round(qalinlik * t.k))
        d.ellipse(t.p(yo_l[i][0] - qalinlik / 2, yo_l[i][1] - qalinlik / 2, yo_l[i][0] + qalinlik / 2, yo_l[i][1] + qalinlik / 2), fill=rang + (alfa,))
    if uch:
        (ax, ay), (bx, by) = yo_l[-8], yo_l[-1]
        a = math.atan2(by - ay, bx - ax)
        L, Wd = qalinlik * 3.0, qalinlik * 2.4
        p1 = (bx, by)
        p2 = (bx - L * math.cos(a) + Wd * math.sin(a), by - L * math.sin(a) - Wd * math.cos(a))
        p3 = (bx - L * math.cos(a) - Wd * math.sin(a), by - L * math.sin(a) + Wd * math.cos(a))
        d.polygon([tuple(t.p(*p1)), tuple(t.p(*p2)), tuple(t.p(*p3))], fill=rang + (alfa,))
    t.ustiga(q, blur=blur)


def termometr(t, x, y, bal, rang, daraja=0.75):
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    w = bal * 0.16
    d.rounded_rectangle(t.p(x - w / 2, y - bal, x + w / 2, y), radius=w / 2 * t.k, fill=(235, 242, 250, 240))
    d.ellipse(t.p(x - w * 0.95, y - w * 0.6, x + w * 0.95, y + w * 1.3), fill=(235, 242, 250, 240))
    d.ellipse(t.p(x - w * 0.7, y - w * 0.35, x + w * 0.7, y + w * 1.05), fill=rang + (255,))
    d.rounded_rectangle(t.p(x - w * 0.22, y - bal * daraja, x + w * 0.22, y), radius=w * 0.22 * t.k, fill=rang + (255,))
    for i in range(1, 5):
        yy = y - bal * i / 5
        d.line(t.p(x + w * 0.1, yy, x + w * 0.42, yy), fill=(120, 140, 170, 255), width=2 * t.k)
    t.ustiga(q)


def uy(t, x, y0, w, h, devor, tom, deraza=DERAZA, mo_ri=True, yoqilgan=True):
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    d.rectangle(t.p(x, y0 - h, x + w, y0), fill=devor + (255,))
    d.polygon([tuple(t.p(x - w * 0.08, y0 - h)), tuple(t.p(x + w * 1.08, y0 - h)), tuple(t.p(x + w / 2, y0 - h - w * 0.42))], fill=tom + (255,))
    mx, my = x + w * 0.72, y0 - h - w * 0.36
    if mo_ri:
        d.rectangle(t.p(mx - w * 0.06, my - w * 0.18, mx + w * 0.06, my + w * 0.2), fill=tom + (255,))
    if yoqilgan:
        for i in range(2):
            xx = x + w * (0.18 + i * 0.42)
            d.rectangle(t.p(xx, y0 - h * 0.7, xx + w * 0.22, y0 - h * 0.35), fill=deraza + (255,))
    t.ustiga(q)
    return mx, my - w * 0.18


def mashina(t, x, y0, w, rang, chiroq=True, yo_nalish=1):
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    h = w * 0.28
    d.rounded_rectangle(t.p(x, y0 - h - w * 0.08, x + w, y0 - w * 0.08), radius=h * 0.35 * t.k, fill=rang + (255,))
    d.rounded_rectangle(t.p(x + w * 0.22, y0 - h * 1.75 - w * 0.08, x + w * 0.74, y0 - h * 0.8 - w * 0.08), radius=h * 0.35 * t.k, fill=rang + (255,))
    d.rectangle(t.p(x + w * 0.28, y0 - h * 1.6 - w * 0.08, x + w * 0.68, y0 - h * 1.0 - w * 0.08), fill=(150, 200, 235, 255))
    for cx in (x + w * 0.24, x + w * 0.76):
        d.ellipse(t.p(cx - w * 0.1, y0 - w * 0.2, cx + w * 0.1, y0), fill=(25, 30, 40, 255))
    t.ustiga(q)
    if chiroq:
        fx = x + w if yo_nalish > 0 else x
        disk(t, fx, y0 - h * 0.7 - w * 0.08, w * 0.035, (255, 236, 170), nur=0.7, nur_r=2.5)
    return (x if yo_nalish > 0 else x + w), y0 - w * 0.12


def kran(t, x, y0, bal, rang):
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    w = 26
    d.rectangle(t.p(x - w / 2, y0 - bal, x + w / 2, y0), outline=rang + (255,), width=4 * t.k)
    for yy in range(int(y0 - bal), int(y0), 30):
        d.line(t.p(x - w / 2, yy, x + w / 2, yy + 30), fill=rang + (255,), width=3 * t.k)
    d.rectangle(t.p(x - 120, y0 - bal - 16, x + 380, y0 - bal), fill=rang + (255,))
    d.line(t.p(x, y0 - bal - 70, x + 360, y0 - bal - 16), fill=rang + (255,), width=4 * t.k)
    d.line(t.p(x, y0 - bal - 70, x - 110, y0 - bal - 16), fill=rang + (255,), width=4 * t.k)
    d.rectangle(t.p(x - 8, y0 - bal - 80, x + 8, y0 - bal), fill=rang + (255,))
    d.rectangle(t.p(x - 120, y0 - bal - 10, x - 70, y0 - bal + 40), fill=rang + (255,))
    d.line(t.p(x + 290, y0 - bal, x + 290, y0 - bal * 0.45), fill=rang + (255,), width=3 * t.k)
    d.rectangle(t.p(x + 270, y0 - bal * 0.45, x + 310, y0 - bal * 0.45 + 26), fill=SARIQ + (255,))
    t.ustiga(q)


def karkas(t, x, y0, w, qavat, rang):
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    for i in range(qavat + 1):
        yy = y0 - i * 60
        d.line(t.p(x, yy, x + w, yy), fill=rang + (255,), width=5 * t.k)
    for xx in range(int(x), int(x + w) + 1, int(w / 4)):
        d.line(t.p(xx, y0, xx, y0 - qavat * 60), fill=rang + (255,), width=5 * t.k)
    t.ustiga(q)


def issiqxona(t, x, y0, w, h, nur=(255, 150, 200)):
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    d.pieslice(t.p(x, y0 - h, x + w, y0 + h), 180, 360, fill=nur + (150,), outline=(235, 240, 250, 220), width=3 * t.k)
    for i in range(1, 6):
        xx = x + w * i / 6
        dy = h * math.sqrt(max(0.0, 1 - ((xx - x - w / 2) / (w / 2)) ** 2))
        d.line(t.p(xx, y0, xx, y0 - dy), fill=(235, 240, 250, 160), width=2 * t.k)
    t.ustiga(q)
    q = t.qatlam()
    ImageDraw.Draw(q).ellipse(t.p(x - w * 0.1, y0 - h * 1.4, x + w * 1.1, y0 + h * 0.2), fill=nur + (60,))
    t.ustiga(q, blur=30)


def yomgir(t, x0, x1, y0, y1, n=400, rang=(170, 205, 240), urug=6, qiyalik=0.25):
    rng = random.Random(urug)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        L = rng.uniform(30, 60)
        d.line(t.p(x, y, x - L * qiyalik, y + L), fill=rang + (rng.randint(120, 200),), width=3 * t.k)
    t.ustiga(q)


def zarrachalar(t, x0, x1, y0, y1, n, rang, r=(2, 5), urug=12, alfa=(90, 200)):
    rng = random.Random(urug)
    q = t.qatlam()
    d = ImageDraw.Draw(q)
    for _ in range(n):
        x, y, rr = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(*r)
        d.ellipse(t.p(x - rr, y - rr, x + rr, y + rr), fill=rang + (rng.randint(*alfa),))
    t.ustiga(q)
