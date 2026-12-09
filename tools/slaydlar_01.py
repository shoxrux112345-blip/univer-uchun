"""1-video uchun matnli slaydlar (1920x1080): V6 (keyingi so'zni taxmin qilish), V8 (tillar farqi) va V9 (korpus tarkibi)."""
from PIL import Image, ImageDraw, ImageFont
import os, sys

W, H = 1920, 1080
NAVY, NAVY2 = (15, 39, 71), (6, 16, 34)
TEXT, TEXT2 = (239, 239, 239), (156, 172, 196)   # matn tokenlari: asosiy va ikkinchi darajali
HILITE, SERIES = "#d28e05", "#338ced"             # validator: ALL CHECKS PASS (dark, surface #0F2747)
GREEN, RED = (10, 172, 35), (235, 98, 99)
F = "/usr/share/fonts/opentype/inter/"
font = lambda n, s: ImageFont.truetype(F + n, s)

def background():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)))
    return img, d

def bar(d, x0, y0, length, thick, color, r=12):
    """Asosda to'g'ri burchak, uchida 12px yumaloq (4px x 3 masshtab)."""
    d.rounded_rectangle([x0, y0, x0 + length, y0 + thick], radius=r, fill=color)
    d.rectangle([x0, y0, x0 + r, y0 + thick], fill=color)

def v9_korpus(path):
    img, d = background()
    d.text((120, 90), "6 milliard so‘z qayerdan olingan?", font=font("Inter-Bold.otf", 76), fill=TEXT)
    d.text((122, 190), "O‘zbek tili korpusi tarkibi, milliard so‘z", font=font("Inter-Medium.otf", 40), fill=TEXT2)

    rows = [("Milliy kutubxona", 1.83, True), ("Tahrirchi kitoblari", 1.28, False),
            ("Internet sahifalari", 1.00, False), ("Uzarxiv hujjatlari", 0.889, False),
            ("Boshqa manbalar", 1.06, False)]
    base_x, max_len, thick, step, top = 700, 980, 72, 122, 300
    label_f, value_f = font("Inter-SemiBold.otf", 44), font("Inter-Bold.otf", 46)
    d.line([(base_x, top - 30), (base_x, top + step * len(rows) - 40)], fill=(60, 82, 118), width=2)
    for i, (name, val, hi) in enumerate(rows):
        y = top + i * step
        lw = d.textlength(name, font=label_f)
        d.text((base_x - 36 - lw, y + 10), name, font=label_f, fill=TEXT)
        length = max_len * val / 1.83
        bar(d, base_x + 2, y, length, thick, HILITE if hi else SERIES)
        d.text((base_x + length + 28, y + 9), f"{val:.2f}".replace(".", ","), font=value_f, fill=TEXT)
    d.text((base_x + 2, top + step * len(rows) + 4),
           "Milliy kutubxona: umumiy hajmning 30%", font=font("Inter-SemiBold.otf", 38), fill=TEXT2)
    img.save(path)

def v6_taxmin(path):
    img, d = background()
    big = font("Inter-Bold.otf", 84)
    d.text((W // 2, 250), "Toshkent O‘zbekistonning ____", font=big, fill=TEXT, anchor="mm")
    d.text((W // 2, 350), "Model keyingi so‘zni taxmin qiladi", font=font("Inter-Medium.otf", 44), fill=TEXT2, anchor="mm")
    cards = [("olmasi", "Xato", RED, "✗"), ("poytaxti", "To‘g‘ri", GREEN, "✓")]
    cw, ch, gap = 620, 300, 120
    x0 = (W - (2 * cw + gap)) // 2
    for i, (word, verdict, col, mark) in enumerate(cards):
        x = x0 + i * (cw + gap)
        y = 470
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=28, fill=(24, 52, 92))
        d.rounded_rectangle([x, y, x + cw, y + 18], radius=9, fill=col)
        d.text((x + cw // 2, y + 125), word, font=font("Inter-Black.otf", 92), fill=TEXT, anchor="mm")
        d.text((x + cw // 2, y + 225), f"{mark}  {verdict}", font=font("Inter-Bold.otf", 48), fill=col, anchor="mm")
    d.text((W // 2, 900), "Taxmin → Xato → Tuzatish", font=font("Inter-Bold.otf", 56), fill=(255, 200, 61), anchor="mm")
    img.save(path)

def v8_tillar(path):
    """Sifat ko'rinishi: model o'qigan matnlarning katta qismi ingliz tilida. Raqam yo'q, chunki
    aniq nisbat modelga qarab farq qiladi; rasm faqat "ko'p va kam" farqini ko'rsatadi."""
    img, d = background()
    d.text((W // 2, 130), "Model qaysi tilda ko‘proq o‘qigan?", font=font("Inter-Bold.otf", 76), fill=TEXT, anchor="mm")
    base, sheet_w, sheet_h, step = 900, 420, 26, 34

    def stack(cx, n, col, edge):
        for i in range(n):
            y = base - (i + 1) * step
            off = (8 if i % 2 else -8)
            d.rounded_rectangle([cx - sheet_w // 2 + off, y, cx + sheet_w // 2 + off, y + sheet_h],
                                radius=6, fill=col, outline=edge, width=2)
        return base - n * step

    top_en = stack(620, 19, (51, 140, 237), (24, 52, 92))      # #338ced: seriya rangi
    top_uz = stack(1300, 2, (210, 142, 5), (24, 52, 92))       # #d28e05: urg'u rangi
    lab = font("Inter-Bold.otf", 54)
    d.text((620, base + 60), "Ingliz tilida", font=lab, fill=TEXT, anchor="mm")
    d.text((1300, base + 60), "O‘zbek tilida", font=lab, fill=TEXT, anchor="mm")
    d.text((1300, top_uz - 60), "juda kam", font=font("Inter-SemiBold.otf", 44), fill=TEXT2, anchor="mm")
    d.line([(160, base + 4), (W - 160, base + 4)], fill=(60, 82, 118), width=3)
    img.save(path)

out = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(out, exist_ok=True)
v9_korpus(os.path.join(out, "V9-korpus.png"))
v6_taxmin(os.path.join(out, "V6-taxmin.png"))
v8_tillar(os.path.join(out, "V8-tillar.png"))
print("saved to", out)
