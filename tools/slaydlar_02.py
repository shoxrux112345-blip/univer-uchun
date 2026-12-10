"""2-video ("SI rasmni qanday chizadi") slaydlari, 1920x1080. Rasmlar: tools/diffuziya.py natijalari.

  python3 tools/slaydlar_02.py --manba assets/02/diffuziya --irbis irbis-s7 --chiqish 04-skriptlar/02-slaydlar
"""
import argparse
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from slayd_asos import (AXIS, CARD, CYAN, DEJAVU, GREEN, HILITE, MONO, RED, TEXT, TEXT2, W, fon, font,  # noqa: E402
                        joylash, matn_qatorlari, sarlavha, strelka, yorliq)

M = None          # manba papkasi
IRBIS = None      # asosiy irbis vazifasi nomi (masalan irbis-s7)


def rasm(nom):
    return Image.open(os.path.join(M, nom + ".png")).convert("RGB")


def qadam(nom, i):
    fayllar = sorted(glob.glob(os.path.join(M, nom + "-qadamlar", "*.png")))
    return Image.open(fayllar[i]).convert("RGB")


def qadamlar_soni(nom):
    return len(glob.glob(os.path.join(M, nom + "-qadamlar", "*.png")))


# ---------- V2: bugungi tajriba ----------

def v2_tajriba(yol):
    img, d = fon()
    sarlavha(d, "Bugungi tajriba", y=100)
    joylash(img, rasm(IRBIS), 110, 200, 940, 529)   # yaqin planda (≈1,1x) ham chetlar kesilmaydi
    qatorlar = [("Model", "Stable Diffusion 1.5 · ochiq"), ("Kompyuter", "oddiy protsessor, videokartasiz"),
                ("Qadamlar", "25"), ("Vaqt", "≈ 3 daqiqa bitta rasmga"), ("O‘lcham", "768 × 432 piksel")]
    x, y = 1110, 200
    for nom, qiymat in qatorlar:
        d.ellipse([x, y + 14, x + 18, y + 32], fill=HILITE)
        d.text((x + 40, y), nom, font=font("Inter-SemiBold.otf", 32), fill=TEXT2)
        d.text((x + 40, y + 42), qiymat, font=font("Inter-Bold.otf", 40), fill=TEXT)
        y += 112
    img.save(yol)


# ---------- V3: rasm + izoh juftliklari ----------

def v3_juftliklar(yol):
    img, d = fon()
    sarlavha(d, "Rasm + izoh", "model shunday juftliklardan o‘rganadi", y=88)
    plitkalar = [(IRBIS, "a snow leopard on a mountain peak", "tog‘dagi irbis"),
                 ("olma", "a red apple on a wooden table", "stoldagi olma"),
                 ("kechki-shahar", "a city street at night after rain", "kechki shahar"),
                 ("registon-en", "an old hall with blue tiled arches", "ko‘k koshinli ravoqlar"),
                 ("choy-non", "a round flatbread on a green plate", "yashil likopchadagi non"),
                 ("robot", "a robot painting on an easel", "rasm chizayotgan robot")]
    tw, th, gx = 540, 214, 50
    x0 = (W - 3 * tw - 2 * gx) // 2
    fm, fu = ImageFont.truetype(MONO, 23), font("Inter-SemiBold.otf", 27)
    for i, (nom, en, uz) in enumerate(plitkalar):
        x, y = x0 + (i % 3) * (tw + gx), 205 + (i // 3) * 318
        joylash(img, rasm(nom), x, y, tw, th, r=18)
        d.text((x + 4, y + th + 14), "“" + en + "”", font=fm, fill=TEXT)
        d.text((x + 4, y + th + 50), uz, font=fu, fill=TEXT2)
    img.save(yol)


# ---------- V5: bir qadam sxemasi ----------

def v5_sxema(yol):
    """Yuqorida: shovqinli rasm + so'rov -> model -> taxmin qilingan shovqin.
    Pastda: shovqinli rasm - shovqin (bir qismi) = tozaroq rasm. Farq ko'rinsin deb 3 marta kuchaytirilgan."""
    img, d = fon()
    sarlavha(d, "Har bir qadamda nima bo‘ladi?", y=95)
    a_i, b_i = 13, 14   # rasm aynan shu qadamlarda shakllanadi: farq ko'rinarli
    a, b = qadam(IRBIS, a_i), qadam(IRBIS, b_i)
    fark = np.asarray(a, dtype=np.float32) - np.asarray(b, dtype=np.float32)
    fark = Image.fromarray(np.clip(128 + fark * 3.0, 0, 255).astype(np.uint8))
    tw, th = 336, 189
    fb, fo = font("Inter-Bold.otf", 32), ImageFont.truetype(DEJAVU, 80)
    # 1-qator
    y1 = 215
    xs1 = [250, 1334]
    joylash(img, a, xs1[0], y1, tw, th, r=18)
    d.text((xs1[0] + tw // 2, y1 + th + 30), "Shovqinli rasm", font=fb, fill=TEXT, anchor="mm")
    yorliq(d, xs1[0] + tw // 2, y1 - 66, "+ “tog‘dagi irbis”", font("Inter-Bold.otf", 28), (16, 24, 40), HILITE, anchor="ma")
    mx, mw, mh = 722, 476, 230
    my = y1 + th // 2 - mh // 2
    d.rounded_rectangle([mx, my, mx + mw, my + mh], radius=30, fill=CARD, outline=CYAN, width=4)
    qatlam = [3, 5, 5, 3]
    nuq = []
    for qi, n in enumerate(qatlam):
        cx = mx + mw // 2 - 128 + qi * 85
        nuq.append([(cx, my + 36 + j * (120 / (n - 1))) for j in range(n)])
    for q1, q2 in zip(nuq, nuq[1:]):
        for p1 in q1:
            for p2 in q2:
                d.line([p1, p2], fill=(70, 110, 160), width=2)
    for q in nuq:
        for (cx, cy) in q:
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=CYAN)
    d.text((mx + mw // 2, my + mh - 32), "Model shovqinni taxmin qiladi", font=font("Inter-Bold.otf", 28), fill=TEXT, anchor="mm")
    joylash(img, fark, xs1[1], y1, tw, th, r=18)
    d.text((xs1[1] + tw // 2, y1 + th + 30), "Taxmin qilingan shovqin", font=fb, fill=TEXT, anchor="mm")
    ay = y1 + th // 2
    strelka(d, [(xs1[0] + tw + 14, ay), (mx - 30, ay)], TEXT2, qalinlik=8, uch=22)
    strelka(d, [(mx + mw + 14, ay), (xs1[1] - 30, ay)], TEXT2, qalinlik=8, uch=22)
    # 2-qator: tenglama
    y2 = 500
    g = 120
    x0 = (W - 3 * tw - 2 * g) // 2
    for j, (im, nom, rang) in enumerate(((a, "Shovqinli rasm", TEXT), (fark, "shovqinning bir qismi", TEXT),
                                         (b, "Tozaroq rasm", HILITE))):
        x = x0 + j * (tw + g)
        joylash(img, im, x, y2, tw, th, r=18, chegara=HILITE if j == 2 else None)
        d.text((x + tw // 2, y2 + th + 30), nom, font=fb, fill=rang, anchor="mm")
    for j, belgi in enumerate(("−", "=")):
        d.text((x0 + tw + g // 2 + j * (tw + g), y2 + th // 2 - 4), belgi, font=fo, fill=HILITE, anchor="mm")
    d.text((W // 2, 802), "↻  25 marta takrorlanadi", font=ImageFont.truetype(DEJAVU, 44), fill=HILITE, anchor="mm")
    img.save(yol)


# ---------- V6: qadamlar qatori ----------

def v6_qadamlar(yol):
    img, d = fon()
    n = qadamlar_soni(IRBIS) - 1
    sarlavha(d, "Shovqindan rasmgacha", f"haqiqiy qadamlar, jami {n} ta", y=100)
    tanlov = [0, 10, 13, 16, n]   # Karras jadvali: rasm 10-17-qadamlarda paydo bo'ladi
    tw, th, g = 320, 180, 22          # jami 1688 px: yaqin planda ham chetlar ko'rinadi
    x0 = (W - 5 * tw - 4 * g) // 2
    for j, i in enumerate(tanlov):
        x = x0 + j * (tw + g)
        joylash(img, qadam(IRBIS, i), x, 320, tw, th, r=16, chegara=HILITE if i == n else None)
        d.text((x + tw // 2, 320 + th + 38), f"{i}-qadam", font=font("Inter-Bold.otf", 36),
               fill=HILITE if i == n else TEXT, anchor="mm")
    d.text((W // 2, 720), "Avval ranglar  →  keyin shakllar  →  oxirida tafsilotlar",
           font=font("Inter-Bold.otf", 46), fill=HILITE, anchor="mm")
    img.save(yol)


# ---------- V8: to'rt xil shovqin ----------

def v8_urug(yol, nomlar):
    img, d = fon()
    sarlavha(d, "Bir xil so‘rov, to‘rt xil shovqin", y=95)
    tw, th, g = 410, 231, 36
    x0 = (W - 4 * tw - 3 * g) // 2
    for j, nom in enumerate(nomlar):
        x = x0 + j * (tw + g)
        joylash(img, qadam(nom, 0), x, 185, tw, th, r=16)
        strelka(d, [(x + tw // 2, 185 + th + 14), (x + tw // 2, 185 + th + 62)], TEXT2, qalinlik=7, uch=20)
        joylash(img, rasm(nom), x, 185 + th + 92, tw, th, r=16)
        d.text((x + tw // 2, 185 + 2 * th + 128), f"{j + 1}-irbis", font=font("Inter-Bold.otf", 34), fill=TEXT, anchor="mm")
    img.save(yol)


# ---------- V9: so'zlar sonlarga ----------

def v9_kompas(yol, sonlar):
    """sonlar: [(so'z, [uchta haqiqiy son]), ...] matn kodlovchidan olingan."""
    img, d = fon()
    sarlavha(d, "So‘zlar → sonlar", "matn modelga sonlar ko‘rinishida beriladi", y=95)
    fs, fm = font("Inter-Bold.otf", 40), ImageFont.truetype(MONO, 32)
    y = 250
    for soz, v in sonlar:
        yorliq(d, 120, y, soz, fs, (16, 24, 40), HILITE)
        strelka(d, [(430, y + 32), (520, y + 32)], TEXT2, qalinlik=6, uch=18)
        d.text((550, y + 10), "[" + ", ".join(f"{x:+.2f}" for x in v) + ", … ]", font=fm, fill=TEXT)
        y += 96
    d.text((550, y + 6), "har so‘z uchun 768 ta son", font=font("Inter-SemiBold.otf", 32), fill=TEXT2)
    # kompas
    cx, cy, r = 1560, 470, 200
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CARD, outline=CYAN, width=8)
    import math
    for k in range(12):
        a = k * math.pi / 6
        d.line([(cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a)), (cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a))],
               fill=AXIS, width=4)
    d.polygon([(cx, cy - r + 40), (cx + 28, cy), (cx, cy + 20), (cx - 28, cy)], fill=HILITE)
    d.polygon([(cx, cy + r - 40), (cx + 28, cy), (cx, cy - 20), (cx - 28, cy)], fill=(120, 140, 170))
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=TEXT)
    d.text((cx, cy + r + 50), "Kompas: har qadamda", font=font("Inter-Bold.otf", 38), fill=TEXT, anchor="mm")
    d.text((cx, cy + r + 98), "yo‘nalish beradi", font=font("Inter-Bold.otf", 38), fill=TEXT, anchor="mm")
    img.save(yol)


# ---------- V10: uslub ----------

def v10_uslub(yol):
    img, d = fon()
    sarlavha(d, "Shovqin bir xil, so‘rov boshqa", y=100)
    plitkalar = [(IRBIS, "fotosurat", "“… wildlife photography”"),
                 (IRBIS.replace("irbis-", "irbis-akvarel-"), "akvarel", "“a watercolor painting of …”"),
                 (IRBIS.replace("irbis-", "irbis-multfilm-"), "multfilm", "“a cute cartoon illustration of …”")]
    tw, th, g = 570, 321, 45
    x0 = (W - 3 * tw - 2 * g) // 2
    for j, (nom, uslub, prompt) in enumerate(plitkalar):
        x = x0 + j * (tw + g)
        joylash(img, rasm(nom), x, 220, tw, th, r=18)
        d.text((x + tw // 2, 220 + th + 46), uslub, font=font("Inter-Black.otf", 50), fill=HILITE, anchor="mm")
        d.text((x + tw // 2, 220 + th + 104), prompt, font=ImageFont.truetype(MONO, 24), fill=TEXT2, anchor="mm")
    img.save(yol)


# ---------- V11: ikki til ----------

def v11_til(yol, prompt_en, prompt_uz):
    img, d = fon()
    sarlavha(d, "Bir xil shovqin, ikki xil til", y=95)
    tw, th, g = 820, 461, 60
    x0 = (W - 2 * tw - g) // 2
    for j, (nom, til, prompt, rang) in enumerate(((IRBIS, "Inglizcha so‘rov", prompt_en, GREEN),
                                                 (IRBIS.replace("irbis-", "irbis-uz-"), "O‘zbekcha so‘rov", prompt_uz, RED))):
        x = x0 + j * (tw + g)
        joylash(img, rasm(nom), x, 190, tw, th, r=20, chegara=rang)
        yorliq(d, x + 20, 190 + 20, til, font("Inter-Bold.otf", 34), (255, 255, 255), rang)
        y = 190 + th + 22
        for q in matn_qatorlari(d, "“" + prompt + "”", ImageFont.truetype(MONO, 25), tw)[:3]:
            d.text((x, y), q, font=ImageFont.truetype(MONO, 25), fill=TEXT2)
            y += 34
    img.save(yol)


# ---------- V16: model qaysi tildagi izohlarda o'qigan ----------

def v16_til_ulushi(yol):
    """LAION-5B tarkibi (5,85 mlrd juftlik, shundan 2,32 mlrd inglizcha): bitta qism-butun chizig'i.
    Ranglar: dataviz palitrasi (navy fonda tekshirilgan), matnlar esa matn ranglarida."""
    AMBER, BLUE = (210, 142, 5), (51, 140, 237)
    img, d = fon()
    sarlavha(d, "Model nimada o‘qigan?", "LAION-5B to‘plami: 5,85 milliard rasm va izoh", y=100)
    jami, en = 5.85, 2.32
    x0, x1, y, h = 160, 1760, 370, 120
    xe = x0 + (x1 - x0) * en / jami
    d.rounded_rectangle([x0, y, xe - 2, y + h], radius=8, fill=AMBER)
    d.rounded_rectangle([xe + 2, y, x1, y + h], radius=8, fill=BLUE)
    # qavs: inglizcha qism ustida
    by = y - 34
    d.line([(x0 + 4, by + 18), (x0 + 4, by), (xe - 6, by), (xe - 6, by + 18)], fill=HILITE, width=5)
    d.text((x0, by - 40), "Stable Diffusion asosan shu qismda o‘qigan", font=font("Inter-Bold.otf", 36),
           fill=HILITE, anchor="lm")
    # yorliqlar chiziq ostida: rangli belgi + matn ranglarida yozuv
    for x, rang, nom, qiymat in ((x0, AMBER, "Inglizcha izohli", "2,32 mlrd"),
                                 (xe + 24, BLUE, "Boshqa tillarda yoki tili noma’lum", "3,53 mlrd")):
        d.rounded_rectangle([x, y + h + 30, x + 26, y + h + 56], radius=6, fill=rang)
        d.text((x + 42, y + h + 43), nom, font=font("Inter-SemiBold.otf", 34), fill=TEXT2, anchor="lm")
        d.text((x, y + h + 78), qiymat, font=font("Inter-Black.otf", 60), fill=TEXT)
    # model kartasidan iqtibos
    qy = 690
    d.rounded_rectangle([160, qy, 1760, qy + 120], radius=26, fill=CARD)
    d.rounded_rectangle([196, qy + 24, 206, qy + 96], radius=5, fill=HILITE)   # iqtibos chizig'i
    d.text((240, qy + 42), "Inglizcha bo‘lmagan so‘rovlarda natija ancha yomonroq.", font=font("Inter-Bold.otf", 40),
           fill=TEXT, anchor="lm")
    d.text((240, qy + 88), "Stable Diffusion yaratuvchilari, model hujjatida", font=font("Inter-Medium.otf", 30),
           fill=TEXT2, anchor="lm")
    img.save(yol)


# ---------- V12: yozuv ----------

def v12_yozuv(yol):
    img, d = fon()
    sarlavha(d, "So‘radik: “TOSHKENT” yozuvi", y=95)
    joylash(img, rasm("toshkent-yozuv"), 400, 180, 1120, 630, r=22)
    f = font("Inter-Bold.otf", 36)
    w = d.textlength("Natija: o‘qib bo‘lmaydi", font=f)
    yorliq(d, 400 + 1120 - 24 - w - 36, 180 + 24, "Natija: o‘qib bo‘lmaydi", f, (255, 255, 255), RED)
    img.save(yol)


# ---------- V13: maslahatlar ----------

def belgi_koz(d, cx, cy, rang):
    d.ellipse([cx - 64, cy - 30, cx + 64, cy + 30], outline=rang, width=7)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=HILITE)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(16, 24, 40))


def belgi_lupa(d, cx, cy, rang):
    d.ellipse([cx - 48, cy - 52, cx + 28, cy + 24], outline=rang, width=8)
    d.line([(cx + 20, cy + 16), (cx + 60, cy + 56)], fill=HILITE, width=14)


def belgi_qalqon(d, cx, cy, rang):
    d.polygon([(cx, cy - 62), (cx + 56, cy - 40), (cx + 48, cy + 20), (cx, cy + 62), (cx - 48, cy + 20), (cx - 56, cy - 40)],
              outline=rang, width=7)
    d.line([(cx - 22, cy), (cx - 4, cy + 20), (cx + 26, cy - 22)], fill=HILITE, width=9)


def belgi_gazeta(d, cx, cy, rang):
    for k, (dx, dy) in enumerate(((-24, -12), (0, 4), (24, 20))):
        d.rounded_rectangle([cx + dx - 46, cy + dy - 50, cx + dx + 46, cy + dy + 50], radius=8,
                            outline=rang, width=6, fill=(24, 52, 92))
    for j in range(3):
        d.line([(cx + 2, cy + 4 + j * 18), (cx + 58, cy + 4 + j * 18)], fill=HILITE if j == 0 else rang, width=5)


def v13_maslahat(yol):
    img, d = fon()
    sarlavha(d, "Sun’iy rasmni qanday tanish mumkin?", y=100, o=70)
    kartalar = [(belgi_koz, "Tafsilotlarga qarang", "yozuv, barmoq, ko‘z, soya"),
                (belgi_lupa, "Google Lens bilan qidiring", "asl manbasi bormi?"),
                (belgi_qalqon, "Ko‘rinmas belgini tekshiring", "masalan, Gemini ilovasida"),
                (belgi_gazeta, "Bir necha manbadan tekshiring", "shubhali yangilikda")]
    cw, ch, gx, gy = 820, 270, 60, 44
    x0, y0 = (W - 2 * cw - gx) // 2, 210
    for i, (belgi, bosh, izoh) in enumerate(kartalar):
        x, y = x0 + (i % 2) * (cw + gx), y0 + (i // 2) * (ch + gy)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=30, fill=CARD)
        d.ellipse([x + 26, y + 24, x + 84, y + 82], fill=HILITE)
        d.text((x + 55, y + 54), str(i + 1), font=font("Inter-Black.otf", 38), fill=(16, 24, 40), anchor="mm")
        belgi(d, x + 165, y + ch // 2 + 10, TEXT)
        tx, bosh_w = x + 262, cw - 262 - 36
        o = 42
        while d.textlength(bosh, font=font("Inter-Bold.otf", o)) > bosh_w:   # kartochkaga sig'guncha kichraytirish
            o -= 1
        d.text((tx, y + ch // 2 - 30), bosh, font=font("Inter-Bold.otf", o), fill=TEXT, anchor="lm")
        d.text((tx, y + ch // 2 + 32), izoh, font=font("Inter-SemiBold.otf", 34), fill=TEXT2, anchor="lm")
    img.save(yol)


# ---------- V14: xulosa ----------

def v14_xulosa(yol, shovqinli):
    img, d = fon()
    d.text((W // 2, 100), "Qisqacha", font=font("Inter-Bold.otf", 80), fill=TEXT, anchor="mm")
    plitkalar = [(shovqinli, "O‘rganadi", "rasmni buzib, qayta tiklash"),
                 (qadam(IRBIS, 14), "Chizadi", "shovqinni qadamma-qadam tozalash"),
                 (rasm(IRBIS), "Kompas", "siz yozgan gap yo‘l ko‘rsatadi")]
    tw, th, g = 520, 293, 56
    x0 = (W - 3 * tw - 2 * g) // 2
    for i, (im, bosh, izoh) in enumerate(plitkalar):
        x = x0 + i * (tw + g)
        joylash(img, im, x, 190, tw, th, r=20)
        d.text((x + 6, 190 + th + 22), f"{i + 1}", font=font("Inter-Black.otf", 64), fill=HILITE)
        d.text((x + 64, 190 + th + 28), bosh, font=font("Inter-Bold.otf", 44), fill=TEXT)
        d.text((x + 64, 190 + th + 84), izoh, font=font("Inter-SemiBold.otf", 30), fill=TEXT2)
    d.rounded_rectangle([W // 2 - 560, 712, W // 2 + 560, 806], radius=47, fill=CARD)
    d.text((W // 2, 759), "Aniq va batafsil so‘rov = yaxshiroq rasm", font=font("Inter-Bold.otf", 48), fill=HILITE, anchor="mm")
    img.save(yol)


def clip_sonlari(sozlar, prompt):
    """Matn kodlovchining (CLIP ViT-L/14) haqiqiy chiqishidan har so'z uchun birinchi uchta son."""
    import torch
    from transformers import CLIPTextModel, CLIPTokenizer
    from huggingface_hub import constants
    # Model diffuziya.py orqali allaqachon yuklangan: keshdagi nusxa ishlatiladi (tarmoqsiz)
    p = sorted(glob.glob(os.path.join(constants.HF_HUB_CACHE, "models--stable-diffusion-v1-5--stable-diffusion-v1-5",
                                      "snapshots", "*")))[-1]
    tok = CLIPTokenizer.from_pretrained(p, subfolder="tokenizer")
    enc = CLIPTextModel.from_pretrained(p, subfolder="text_encoder", variant="fp16", torch_dtype=torch.float32)
    ids = tok(prompt, return_tensors="pt").input_ids
    with torch.no_grad():
        h = enc(ids).last_hidden_state[0]
    tokenlar = tok.convert_ids_to_tokens(ids[0])
    natija = []
    for s in sozlar:
        for i, t in enumerate(tokenlar):
            if t.replace("</w>", "") == s:
                natija.append((s, h[i, :3].tolist()))
                break
    return natija


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--manba", required=True)
    a.add_argument("--irbis", required=True)
    a.add_argument("--urug-nomlari", nargs=4, required=True)
    a.add_argument("--chiqish", required=True)
    a.add_argument("--prompt-en", required=True)
    a.add_argument("--prompt-uz", required=True)
    a.add_argument("--faqat", nargs="*")
    a = a.parse_args()
    M, IRBIS = a.manba, a.irbis
    os.makedirs(a.chiqish, exist_ok=True)
    o = lambda n: os.path.join(a.chiqish, n)  # noqa: E731

    def shovqinli_rasm():
        import math
        im = np.asarray(rasm(IRBIS), dtype=np.float32) / 127.5 - 1
        eps = np.random.default_rng(5).standard_normal(im.shape).astype(np.float32)
        ab = math.cos(0.55 * math.pi / 2) ** 2
        return Image.fromarray(np.clip((math.sqrt(ab) * im + math.sqrt(1 - ab) * eps + 1) * 127.5, 0, 255).astype(np.uint8))

    ishlar = {
        "V2": lambda: v2_tajriba(o("V2-tajriba.png")),
        "V3": lambda: v3_juftliklar(o("V3-juftliklar.png")),
        "V5": lambda: v5_sxema(o("V5-sxema.png")),
        "V6": lambda: v6_qadamlar(o("V6-qadamlar.png")),
        "V8": lambda: v8_urug(o("V8-urug.png"), a.urug_nomlari),
        "V9": lambda: v9_kompas(o("V9-kompas.png"), clip_sonlari(["snow", "leopard", "mountain", "golden", "sunlight"], a.prompt_en)),
        "V10": lambda: v10_uslub(o("V10-uslub.png")),
        "V11": lambda: v11_til(o("V11-til.png"), a.prompt_en, a.prompt_uz),
        "V12": lambda: v12_yozuv(o("V12-yozuv.png")),
        "V16": lambda: v16_til_ulushi(o("V16-til-ulushi.png")),
        "V13": lambda: v13_maslahat(o("V13-maslahat.png")),
        "V14": lambda: v14_xulosa(o("V14-xulosa.png"), shovqinli_rasm()),
    }
    for kod in a.faqat or list(ishlar):
        ishlar[kod]()
        print("saved", kod, flush=True)
