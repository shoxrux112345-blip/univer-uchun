"""2-video animatsiyalari (1920x1080, 30 kadr/s): haqiqiy diffuziya qadamlaridan.

Manba: tools/diffuziya.py yaratgan qadam kadrlari (NOM-qadamlar/000.png ... 025.png) va yakuniy rasm.

  python3 tools/animatsiya_02.py --manba assets/02/diffuziya --nom irbis-s7 --chiqish assets/02/animatsiya
  # faqat bittasi:  ... --faqat V1

V1-jarayon.mp4   kirish: tayyor rasm -> keskin shovqinga qaytish -> 25 qadamda rasm paydo bo'ladi (to'liq ekran)
V4-shovqin.mp4   o'qitish: rasmga bosqichma-bosqich shovqin qo'shiladi (o'ngda shovqin o'lchagichi)
V7-qadamlar.mp4  jarayon: chapda kanvas, o'ngda so'rov matni, qadam hisoblagichi va chiziq
V8-urug.mp4      to'rt xil boshlang'ich shovqin bir vaqtda to'rt xil irbisga aylanadi (--urug-nomlari)
V10-uslub.mp4    bir xil shovqin, uch xil so'rov: fotosurat, akvarel, multfilm
V11-til.mp4      bir xil shovqin: inglizcha va o'zbekcha so'rov yonma-yon, oxirida yashil/qizil baho
Ekranning chap yuqori burchagi (ekran yozuvlari uchun) va pastki qismi (subtitr) bo'sh qoldiriladi.
"""
import argparse
import glob
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from slayd_asos import (AXIS, CARD, GREEN, HILITE, MONO, RED, TEXT, TEXT2, H, W, fon, font, matn_qatorlari)  # noqa: E402

FPS = 30
PROMPT_EN = "a majestic snow leopard sitting on a rocky mountain peak, snowy mountains in the background, golden hour sunlight"
PROMPT_UZ = "tog‘ cho‘qqisida o‘tirgan irbis, orqada qorli tog‘lar, oltin rangli quyosh nuri"
# Modelga aynan berilgan so'rovlar (assets/02/diffuziya/vazifalar.json): V11 da to'liq ko'rsatiladi
PROMPT_EN_TOLIQ = ("a majestic snow leopard sitting on a rocky mountain peak, snowy mountains in the background, "
                   "golden hour sunlight, wildlife photography, highly detailed, sharp focus")
PROMPT_UZ_TOLIQ = ("tog‘ cho‘qqisida o‘tirgan ulug‘vor irbis, orqada qorli tog‘lar, oltin rangli quyosh nuri, "
                   "yovvoyi tabiat fotosurati, juda batafsil, aniq")


def yozuvchi(yol):
    return subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                             "-crf", "16", "-pix_fmt", "yuv420p", yol], stdin=subprocess.PIPE)


def silliq(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def kattalashtir(im, w, h):
    """SD rasmini (768x432) katta o'lchamga: Lanczos + yengil keskinlashtirish."""
    im = im.convert("RGB").resize((w, h), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=60, threshold=2))


def qadamlar(manba, nom, w, h):
    fayllar = sorted(glob.glob(os.path.join(manba, nom + "-qadamlar", "*.png")))
    if not fayllar:
        sys.exit(f"Qadam kadrlari yo'q: {nom}-qadamlar (avval: diffuziya.py kadrlar {nom})")
    return [np.asarray(kattalashtir(Image.open(f), w, h), dtype=np.float32) for f in fayllar]


def aralash(kadrlar, x):
    """x: 0..len-1 orasidagi uzluksiz qadam; ikki qo'shni kadr chiziqli aralashtiriladi."""
    i = int(math.floor(x))
    if i >= len(kadrlar) - 1:
        return kadrlar[-1]
    u = x - i
    return kadrlar[i] * (1 - u) + kadrlar[i + 1] * u


def vaqt_qadam(u, n):
    """Vaqt (0..1) -> qadam (0..n). Karras jadvalida dastlabki qadamlar deyarli bir xil shovqin, rasm
    o'rta qadamlarda paydo bo'ladi: shuning uchun vaqtning yarmi o'rta qismga (36%..72%) beriladi."""
    return float(np.interp(min(1.0, max(0.0, u)), [0, 0.25, 0.75, 1], [0, 0.36 * n, 0.72 * n, n]))


def zoom(arr, z, cx=0.5, cy=0.5):
    """Markaz atrofida z marta kattalashtirish (kesib, qayta o'lchash)."""
    h, w = arr.shape[:2]
    bw, bh = w / z, h / z
    x0, y0 = (w - bw) * cx, (h - bh) * cy
    im = Image.fromarray(arr.astype(np.uint8)).transform((w, h), Image.EXTENT, (x0, y0, x0 + bw, y0 + bh), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)


def hisoblagich(d, x, y, qadam, jami, o=40):
    matn = f"Qadam {qadam} / {jami}"
    f = font("Inter-Bold.otf", o)
    w = d.textlength(matn, font=f)
    d.rounded_rectangle([x - w - 56, y, x, y + o + 34], radius=(o + 34) // 2, fill=(6, 16, 34, 190))
    d.text((x - w - 28, y + 15), matn, font=f, fill=HILITE)


# ---------- V1: kirish ----------

def v1_jarayon(manba, nom, yol, korsat=4.4, kut=2.8, otish=5.0, ushla=4.6):
    """korsat: tayyor rasm; so'ng oq chaqnash bilan shovqinga qaytish; kut: shovqin turadi ("mana shunday edi");
    otish: 25 qadamda rasm paydo bo'ladi; ushla: tayyor rasm, sekin yaqinlashish. Vaqtlar ovozga moslangan."""
    k = qadamlar(manba, nom, W, H)
    n = len(k) - 1
    jami = round((korsat + 0.25 + kut + otish + ushla) * FPS)
    p = yozuvchi(yol)
    for fi in range(jami):
        t = fi / FPS
        if t < korsat:                                   # tayyor rasm, sekin yaqinlashish
            arr = zoom(k[-1], 1.0 + 0.035 * t / korsat)
            qadam = None
        elif t < korsat + 0.25:                          # oq chaqnash va shovqinga qaytish
            u = (t - korsat) / 0.25
            arr = k[0] * u + 255 * (1 - u)
            qadam = 0
        else:
            u = (t - korsat - 0.25 - kut) / otish
            x = vaqt_qadam(u, n)
            arr = aralash(k, x)
            arr = zoom(arr, 1.0 + 0.03 * silliq((t - korsat) / (kut + otish + ushla)))
            qadam = min(n, round(x))
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
        if qadam is not None:
            q = Image.new("RGBA", im.size, (0, 0, 0, 0))
            hisoblagich(ImageDraw.Draw(q), W - 70, 64, qadam, n)
            im = Image.alpha_composite(im, q)
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close()
    p.wait()


# ---------- V4: o'qitish (shovqin qo'shish) ----------

def v4_shovqin(manba, nom, yol, boshi=2.3, bosqich=16, bosqich_s=0.475, kut=1.6, misollar=None, misol_s=1.35, jami_s=25.3):
    """1-qism: irbisga bosqichma-bosqich shovqin qo'shiladi (0% -> 100%).
    2-qism: o'qitishda har misol tasodifiy darajada shovqinlanadi: turli rasmlar turli darajada almashadi,
    o'lchagich ham shunga sakraydi ("milliardlab marta"). misollar: boshqa rasm nomlari."""
    cw, ch, cx, cy = 1200, 675, 110, 150

    def tayyorla(n):
        return np.asarray(_cover(Image.open(os.path.join(manba, n + ".png")), cw, ch), dtype=np.float32) / 127.5 - 1
    asl = tayyorla(nom)
    rng = np.random.default_rng(5)
    eps = rng.standard_normal(asl.shape).astype(np.float32)
    misollar = [tayyorla(m) for m in (misollar or [])]
    darajalar = [0.35, 0.8, 0.55, 0.2, 0.9, 0.45, 0.7, 0.3, 0.6, 0.85, 0.4, 0.65]
    epslar = [rng.standard_normal(asl.shape).astype(np.float32) for _ in range(4)]
    t1 = boshi + bosqich * bosqich_s                      # 1-qism tugashi
    t2 = t1 + kut                                         # 2-qism boshlanishi
    fon_img, _ = fon()
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=24, fill=255)
    jami = round(jami_s * FPS)
    p = yozuvchi(yol)
    for fi in range(jami):
        t = fi / FPS
        if t < t2 or not misollar:
            b = min(bosqich, max(0, math.floor((t - boshi) / bosqich_s) + 1)) if t >= boshi else 0
            b_oldin = max(0, b - 1)
            u = silliq(((t - boshi) - (b - 1) * bosqich_s) / 0.15) if b > 0 else 1
            daraja = (b_oldin + (b - b_oldin) * u) / bosqich
            ab = math.cos(daraja * math.pi / 2) ** 2       # kosinus jadvali: alpha_bar
            x = math.sqrt(ab) * asl + math.sqrt(1 - ab) * eps
        else:
            j = int((t - t2) // misol_s)
            u = silliq(((t - t2) - j * misol_s) / 0.2)
            def holat(jj):
                im = misollar[jj % len(misollar)]
                dr = darajalar[jj % len(darajalar)]
                ab = math.cos(dr * math.pi / 2) ** 2
                return math.sqrt(ab) * im + math.sqrt(1 - ab) * epslar[jj % len(epslar)], dr
            xb, db = holat(j)
            if j == 0:
                xa, da = eps, 1.0                          # to'liq shovqindan boshlanadi
            else:
                xa, da = holat(j - 1)
            x = xa * (1 - u) + xb * u
            daraja = da * (1 - u) + db * u
        kanvas = Image.fromarray(np.clip((x + 1) * 127.5, 0, 255).astype(np.uint8))
        im = fon_img.copy()
        im.paste(kanvas, (cx, cy), mask)
        d = ImageDraw.Draw(im)
        mx, my0, my1 = 1500, 190, 760
        d.text((mx + 110, 150), "Shovqin", font=font("Inter-Bold.otf", 44), fill=TEXT, anchor="mm")
        d.rounded_rectangle([mx + 70, my0, mx + 150, my1], radius=40, fill=CARD)
        bal = (my1 - my0 - 16) * daraja
        if bal > 4:
            d.rounded_rectangle([mx + 78, my1 - 8 - bal, mx + 142, my1 - 8], radius=32, fill=HILITE)
        d.text((mx + 110, my1 + 46), f"{round(daraja * 100)}%", font=font("Inter-Black.otf", 54), fill=HILITE, anchor="mm")
        for j in range(bosqich + 1):
            yy = my1 - 8 - (my1 - my0 - 16) * j / bosqich
            d.line([(mx + 160, yy), (mx + 176, yy)], fill=AXIS, width=3)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()


def _cover(im, w, h):
    """Rasmni w x h ga to'ldirib kesish (cover), so'ng kattalashtirish sifati bilan."""
    im = im.convert("RGB")
    k = max(w / im.width, h / im.height)
    nw, nh = round(im.width * k), round(im.height * k)
    im = kattalashtir(im, nw, nh)
    ox, oy = (nw - w) // 2, (nh - h) // 2
    return im.crop((ox, oy, ox + w, oy + h))


# ---------- V7: qadam hisoblagichi bilan jarayon ----------

def v7_qadamlar(manba, nom, yol, otish=13.0, ushla=8.0):
    cw, ch, cx, cy = 1152, 648, 90, 165
    k = qadamlar(manba, nom, cw, ch)
    n = len(k) - 1
    fon_img, _ = fon()
    d0 = ImageDraw.Draw(fon_img)
    # o'ng panel: so'rov
    px = cx + cw + 60
    pw = W - px - 80
    d0.text((px, 170), "So‘rov (prompt)", font=font("Inter-Bold.otf", 40), fill=TEXT)
    y = 232
    for q in matn_qatorlari(d0, "“" + PROMPT_EN + ", …”", font("Inter-Medium.otf", 31), pw):
        d0.text((px, y), q, font=font("Inter-Medium.otf", 31), fill=TEXT)
        y += 42
    y += 14
    for q in matn_qatorlari(d0, PROMPT_UZ, font("Inter-Medium.otf", 28), pw):
        d0.text((px, y), q, font=font("Inter-Medium.otf", 28), fill=TEXT2)
        y += 38
    y_hisob = max(y + 40, 560)
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=24, fill=255)
    jami = round((0.6 + otish + ushla) * FPS)
    p = yozuvchi(yol)
    for fi in range(jami):
        t = fi / FPS
        u = max(0.0, (t - 0.6) / otish)
        x = vaqt_qadam(u, n)
        arr = aralash(k, x)
        if t > 0.6 + otish:      # tugagach: tafsilotlarga sekin yaqinlashish
            arr = zoom(arr, 1.0 + 0.10 * silliq((t - 0.6 - otish) / ushla), 0.55, 0.45)
        im = fon_img.copy()
        im.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), (cx, cy), mask)
        d = ImageDraw.Draw(im)
        qadam = min(n, math.floor(x + 1e-6))
        d.text((px, y_hisob), "Qadam", font=font("Inter-SemiBold.otf", 36), fill=TEXT2)
        d.text((px, y_hisob + 44), f"{qadam} / {n}", font=font("Inter-Black.otf", 86), fill=HILITE)
        by = y_hisob + 160
        d.rounded_rectangle([px, by, px + pw, by + 22], radius=11, fill=CARD)
        if x > 0.05:
            d.rounded_rectangle([px, by, px + max(22, pw * x / n), by + 22], radius=11, fill=HILITE)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()


# ---------- V8, V10, V11: bir nechta panel parallel ----------

def yumaloq_niqob(w, h, r=20):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def chip(d, cx, y, matn, f, fon_rang, rang):
    w = d.textlength(matn, font=f)
    d.rounded_rectangle([cx - w / 2 - 24, y, cx + w / 2 + 24, y + f.size + 26], radius=(f.size + 26) // 2, fill=fon_rang)
    d.text((cx, y + 13 + f.size / 2), matn, font=f, fill=rang, anchor="mm")


def panellar(manba, yol, sarlavha_matn, panel, oldin=1.6, otish=7.0, ushla=4.0, hisob_y=700, izoh=None):
    """panel: [(nom, x, y, w, h, chizuvchi(d, x, y, w, h, u_yakun)), ...]. Hammasi bir xil vaqt shkalasida
    0-qadamdan oxirgisigacha tozalanadi; pastda umumiy qadam hisoblagichi. u_yakun: oxiridagi ushlab turish
    ulushi (0..1), yakuniy rangli ramka va belgilar shu bilan asta paydo bo'ladi."""
    from slayd_asos import sarlavha
    fon_img, d0 = fon()
    sarlavha(d0, sarlavha_matn, izoh, y=95)
    kadrlar = [(qadamlar(manba, nom, w, h), x, y, w, h, ch) for nom, x, y, w, h, ch in panel]
    n = len(kadrlar[0][0]) - 1
    niqoblar = [yumaloq_niqob(w, h) for _, _, _, w, h, _ in kadrlar]
    jami = round((oldin + otish + ushla) * FPS)
    p = yozuvchi(yol)
    for fi in range(jami):
        t = fi / FPS
        u = max(0.0, (t - oldin) / otish)
        x = vaqt_qadam(u, n)
        u_yakun = silliq((t - oldin - otish) / 0.6)
        im = fon_img.copy()
        d = ImageDraw.Draw(im, "RGBA")
        z = 1.0 + 0.045 * silliq((t - oldin - otish) / max(ushla, 0.1))   # ushlab turishda yengil yaqinlashish
        for (k, px, py, w, h, ch), m in zip(kadrlar, niqoblar):
            arr = aralash(k, x)
            if z > 1.0005:
                arr = zoom(arr, z)
            im.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), (px, py), m)
            ch(d, px, py, w, h, u_yakun)
        qadam = min(n, math.floor(x + 1e-6))
        matn = f"Qadam {qadam} / {n}"
        f = font("Inter-Bold.otf", 38)
        tw = d.textlength(matn, font=f)
        bw = 520
        bx = W // 2 - (tw + 40 + bw) // 2
        d.text((bx, hisob_y), matn, font=f, fill=HILITE, anchor="lm")
        d.rounded_rectangle([bx + tw + 40, hisob_y - 9, bx + tw + 40 + bw, hisob_y + 9], radius=9, fill=CARD)
        if x > 0.05:
            d.rounded_rectangle([bx + tw + 40, hisob_y - 9, bx + tw + 40 + max(18, bw * x / n), hisob_y + 9], radius=9, fill=HILITE)
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close()
    p.wait()


def ramka(d, x, y, w, h, rang, u):
    if u > 0:
        d.rounded_rectangle([x - 5, y - 5, x + w + 5, y + h + 5], radius=24, outline=rang + (round(255 * u),), width=6)


def v8_urug(manba, nomlar, yol):
    tw, th, g = 420, 236, 36
    x0, y = (W - 4 * tw - 3 * g) // 2, 290
    f = font("Inter-Bold.otf", 34)

    def yozuv(j):
        def ch(d, x, yy, w, h, u):
            chip(d, x + w // 2, yy + h + 22, f"{j + 1}-shovqin" if u < 0.5 else f"{j + 1}-irbis", f, CARD + (255,), TEXT)
        return ch
    panel = [(nom, x0 + j * (tw + g), y, tw, th, yozuv(j)) for j, nom in enumerate(nomlar)]
    panellar(manba, yol, "Bir xil so‘rov, to‘rt xil shovqin", panel, oldin=1.5, otish=6.0, ushla=3.3, hisob_y=690)


def v10_uslub(manba, nom, yol):
    tw, th, g = 570, 321, 45
    x0, y = (W - 3 * tw - 2 * g) // 2, 210
    uslublar = [(nom, "fotosurat", "“… wildlife photography”"),
                (nom.replace("irbis-", "irbis-akvarel-"), "akvarel", "“a watercolor painting of …”"),
                (nom.replace("irbis-", "irbis-multfilm-"), "multfilm", "“a cute cartoon illustration of …”")]

    def yozuv(uslub, prompt):
        def ch(d, x, yy, w, h, u):
            d.text((x + w // 2, yy + h + 40), uslub, font=font("Inter-Black.otf", 48), fill=HILITE, anchor="mm")
            d.text((x + w // 2, yy + h + 92), prompt, font=ImageFont.truetype(MONO, 24), fill=TEXT2, anchor="mm")
        return ch
    panel = [(n, x0 + j * (tw + g), y, tw, th, yozuv(us, pr)) for j, (n, us, pr) in enumerate(uslublar)]
    panellar(manba, yol, "Shovqin bir xil, so‘rov boshqa", panel, oldin=3.0, otish=6.5, ushla=3.8, hisob_y=716)


def v11_til(manba, nom, yol):
    tw, th, g = 820, 461, 60
    x0, y = (W - 2 * tw - g) // 2, 175
    f, fm = font("Inter-Bold.otf", 34), ImageFont.truetype(MONO, 22)
    tillar = [(nom, "Inglizcha so‘rov", PROMPT_EN_TOLIQ, GREEN, "✓"),
              (nom.replace("irbis-", "irbis-uz-"), "O‘zbekcha so‘rov", PROMPT_UZ_TOLIQ, RED, "✗")]

    def yozuv(til, prompt, rang, belgi):
        def ch(d, x, yy, w, h, u):
            ramka(d, x, yy, w, h, rang, u)
            fon_rang = tuple(round(CARD[i] * (1 - u) + rang[i] * u) for i in range(3)) + (235,)
            matn = til + (f"  {belgi}" if u > 0.5 else "")
            tw_ = d.textlength(matn, font=f)
            d.rounded_rectangle([x + 18, yy + 18, x + 18 + tw_ + 44, yy + 18 + 60], radius=30, fill=fon_rang)
            d.text((x + 40, yy + 48), matn, font=f, fill=(255, 255, 255), anchor="lm")
            qy = yy + h + 22
            for q in matn_qatorlari(d, "“" + prompt + "”", fm, w)[:4]:
                d.text((x, qy), q, font=fm, fill=TEXT2)
                qy += 29
        return ch
    panel = [(n, x0 + j * (tw + g), y, tw, th, yozuv(til, pr, rg, bg)) for j, (n, til, pr, rg, bg) in enumerate(tillar)]
    panellar(manba, yol, "Bir xil shovqin, ikki xil til", panel, oldin=4.5, otish=4.6, ushla=12.9, hisob_y=810)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--manba", required=True)
    a.add_argument("--nom", required=True)
    a.add_argument("--urug-nomlari", nargs=4, help="V8 uchun to'rtta vazifa nomi")
    a.add_argument("--misollar", nargs="*", help="V4 ikkinchi qismi: boshqa o'quv rasmlari nomlari")
    a.add_argument("--chiqish", required=True)
    a.add_argument("--faqat", nargs="*")
    a = a.parse_args()
    os.makedirs(a.chiqish, exist_ok=True)
    ishlar = {"V1": ("V1-jarayon.mp4", lambda yol: v1_jarayon(a.manba, a.nom, yol)),
              "V4": ("V4-shovqin.mp4", lambda yol: v4_shovqin(a.manba, a.nom, yol, misollar=a.misollar)),
              "V7": ("V7-qadamlar.mp4", lambda yol: v7_qadamlar(a.manba, a.nom, yol)),
              "V8": ("V8-urug.mp4", lambda yol: v8_urug(a.manba, a.urug_nomlari, yol)),
              "V10": ("V10-uslub.mp4", lambda yol: v10_uslub(a.manba, a.nom, yol)),
              "V11": ("V11-til.mp4", lambda yol: v11_til(a.manba, a.nom, yol))}
    for kod in a.faqat or list(ishlar):
        fayl, f = ishlar[kod]
        f(os.path.join(a.chiqish, fayl))
        print("saved", fayl, flush=True)
