"""1-video uchun slaydlar (1920x1080): V6 taxmin, V8 tillar, V9 korpus, V11 qoidalar, V14 ehtimol, V15 xulosa, V16 ilgak;
va Canva rasmlarining yaqin planlari (V12, V13)."""
from PIL import Image, ImageDraw, ImageFont
import os, sys

W, H = 1920, 1080
# Subtitr xavfsiz hududi: kuydirilgan subtitr kadrning pastki ~20% ini egallaydi (y > ~870).
# Slayd mazmuni shu chiziqdan yuqorida tugaydi, yaqin rakursda ham to'silmaydi.
PAST = 830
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
    base_x, max_len, thick, step, top = 700, 860, 68, 112, 290
    label_f, value_f = font("Inter-SemiBold.otf", 44), font("Inter-Bold.otf", 46)
    d.line([(base_x, top - 30), (base_x, top + step * len(rows) - 40)], fill=(60, 82, 118), width=2)
    for i, (name, val, hi) in enumerate(rows):
        y = top + i * step
        lw = d.textlength(name, font=label_f)
        d.text((base_x - 36 - lw, y + 10), name, font=label_f, fill=TEXT)
        length = max_len * val / 1.83
        bar(d, base_x + 2, y, length, thick, HILITE if hi else SERIES)
        qiymat = f"{val:.2f}".replace(".", ",")
        d.text((base_x + length + 28, y + 7), qiymat, font=value_f, fill=TEXT)
        if hi:  # eng katta ulush: foizi yonida, ikkinchi darajali rangda
            qx = base_x + length + 28 + d.textlength(qiymat, font=value_f) + 18
            d.text((qx, y + 9), "· 30%", font=font("Inter-SemiBold.otf", 46), fill=TEXT2)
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
        y = 430
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=28, fill=(24, 52, 92))
        d.rounded_rectangle([x, y, x + cw, y + 18], radius=9, fill=col)
        d.text((x + cw // 2, y + 125), word, font=font("Inter-Black.otf", 92), fill=TEXT, anchor="mm")
        d.text((x + cw // 2, y + 225), f"{mark}  {verdict}", font=font("Inter-Bold.otf", 48), fill=col, anchor="mm")
    d.text((W // 2, 800), "Taxmin → Xato → Tuzatish", font=font("Inter-Bold.otf", 56), fill=(255, 200, 61), anchor="mm")
    img.save(path)

def v8_tillar(path):
    """Sifat ko'rinishi: model o'qigan matnlarning katta qismi ingliz tilida. Raqam yo'q, chunki
    aniq nisbat modelga qarab farq qiladi; rasm faqat "ko'p va kam" farqini ko'rsatadi."""
    img, d = background()
    d.text((W // 2, 130), "Model qaysi tilda ko‘proq o‘qigan?", font=font("Inter-Bold.otf", 76), fill=TEXT, anchor="mm")
    base, sheet_w, sheet_h, step = 720, 420, 21, 27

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

RASMLAR = os.path.join(os.path.dirname(__file__), "..", "assets", "01", "rasmlar")
CARD = (24, 52, 92)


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


def v16_ilgak(path):
    """Kirish: bir xil savol, ikki tilda ikki xil natija (sifat ko'rinishi, raqamsiz)."""
    img, d = background()
    d.text((W // 2, 140), "Bir xil savol, ikki xil til", font=font("Inter-Bold.otf", 80), fill=TEXT, anchor="mm")
    cw, ch, gap = 640, 430, 120
    x0 = (W - (2 * cw + gap)) // 2
    kartalar = [("Inglizcha", "Aniq javob", GREEN, "✓"), ("O‘zbekcha", "Ba’zan xato", RED, "?")]
    for i, (til, holat, rang, belgi) in enumerate(kartalar):
        x, y = x0 + i * (cw + gap), 255
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=32, fill=CARD)
        d.rounded_rectangle([x, y, x + cw, y + 18], radius=9, fill=rang)
        d.text((x + cw // 2, y + 95), til, font=font("Inter-Bold.otf", 60), fill=TEXT, anchor="mm")
        d.ellipse([x + cw // 2 - 95, y + 150, x + cw // 2 + 95, y + 340], outline=rang, width=10)
        d.text((x + cw // 2, y + 243), belgi, font=font("Inter-Black.otf", 120) if belgi == "?" else
               ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 120), fill=rang, anchor="mm")
        d.text((x + cw // 2, y + 385), holat, font=font("Inter-SemiBold.otf", 46), fill=TEXT2, anchor="mm")
    d.text((W // 2, 780), "Nega?", font=font("Inter-Bold.otf", 64), fill=HILITE, anchor="mm")
    img.save(path)


def v11_qoidalar(path):
    img, d = background()
    d.text((120, 95), "Mushukning qoidasi?", font=font("Inter-Bold.otf", 84), fill=TEXT)
    qatorlar = [("Ikki qulog‘i bor", "itda ham bor"), ("Mo‘ylovi bor", "har doim ko‘rinmaydi"),
                ("Dumi bor", "rasmda yashiringan bo‘lishi mumkin")]
    y = 270
    for qoida, sabab in qatorlar:
        d.text((120, y), qoida, font=font("Inter-Bold.otf", 60), fill=TEXT)
        lw = d.textlength(qoida, font=font("Inter-Bold.otf", 60))
        d.line([(115, y + 38), (130 + lw, y + 38)], fill=RED, width=8)
        d.text((122, y + 82), "✗ " + sabab, font=ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40), fill=RED)
        y += 165
    d.text((120, 770), "Qoidalarni yozib tugatib bo‘lmaydi", font=font("Inter-SemiBold.otf", 46), fill=HILITE)
    _joylash(img, _rasm("V2.jpg", (0.615, 0.0, 0.79, 0.33)), 1200, 230, 560, 560)
    img.save(path)


def v14_ehtimol(path):
    img, d = background()
    d.text((W // 2, 160), "Model nimani tanlaydi?", font=font("Inter-Bold.otf", 76), fill=TEXT, anchor="mm")
    cw, ch = 640, 280
    for x, sarlavha, izoh, rang in ((170, "Eng ehtimolli", "model tanlaydi", SERIES),
                                    (1110, "Eng to‘g‘ri", "har doim emas", GREEN)):
        d.rounded_rectangle([x, 300, x + cw, 300 + ch], radius=30, fill=CARD)
        d.rounded_rectangle([x, 300, x + cw, 318], radius=9, fill=rang)
        d.text((x + cw // 2, 410), sarlavha, font=font("Inter-Black.otf", 70), fill=TEXT, anchor="mm")
        d.text((x + cw // 2, 500), izoh, font=font("Inter-SemiBold.otf", 44), fill=TEXT2, anchor="mm")
    d.text((W // 2, 440), "≠", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 130),
           fill=HILITE, anchor="mm")
    d.text((W // 2, 680), "Gallyutsinatsiya: ishonch bilan aytilgan xato", font=font("Inter-Bold.otf", 56),
           fill=TEXT, anchor="mm")
    d.text((W // 2, 770), "Muhim faktlarni har doim tekshiring", font=font("Inter-SemiBold.otf", 46),
           fill=HILITE, anchor="mm")
    img.save(path)


def v15_xulosa(path):
    img, d = background()
    d.text((W // 2, 110), "Qisqacha", font=font("Inter-Bold.otf", 84), fill=TEXT, anchor="mm")
    plitkalar = [("V2.jpg", (0.5, 0, 1, 1), "Misollardan o‘rganadi"),
                 ("V3.jpg", None, "Milliardlab murvat"),
                 ("V5.jpg", (0.2, 0, 0.8, 1), "Taxmin → Xato → Tuzatish")]
    tw, th, gap = 520, 380, 60
    x0 = (W - (3 * tw + 2 * gap)) // 2
    for i, (nom, quti, matn) in enumerate(plitkalar):
        x = x0 + i * (tw + gap)
        _joylash(img, _rasm(nom, quti), x, 210, tw, th)
        d.text((x + 24, 615), f"{i + 1}", font=font("Inter-Black.otf", 72), fill=HILITE)
        d.text((x + 80, 633), matn, font=font("Inter-SemiBold.otf", 36), fill=TEXT)
    d.text((W // 2, 770), "O‘zbekcha uchun esa ko‘proq o‘zbekcha matn kerak",
           font=font("Inter-Bold.otf", 50), fill=HILITE, anchor="mm")
    img.save(path)


def yaqin_planlar():
    """Mavjud Canva rasmlarining yaqin planlari: qo'shimcha kadrlar (rasmlar papkasiga)."""
    for nom, manba, quti in (("V12-mushuklar.jpg", "V2.jpg", (0.5, 0.0, 1.0, 1.0)),
                             ("V13-murvatlar.jpg", "V4.jpg", (0.0, 0.35, 0.62, 1.0))):
        im = _rasm(manba, quti)
        w = im.width
        h = round(w * 9 / 16)
        if h > im.height:
            h = im.height
            w = round(h * 16 / 9)
        ox, oy = (im.width - w) // 2, (im.height - h) // 2
        im.crop((ox, oy, ox + w, oy + h)).save(os.path.join(RASMLAR, nom), quality=93, subsampling=0)


out = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(out, exist_ok=True)
v9_korpus(os.path.join(out, "V9-korpus.png"))
v6_taxmin(os.path.join(out, "V6-taxmin.png"))
v8_tillar(os.path.join(out, "V8-tillar.png"))
v16_ilgak(os.path.join(out, "V16-ilgak.png"))
v11_qoidalar(os.path.join(out, "V11-qoidalar.png"))
v14_ehtimol(os.path.join(out, "V14-ehtimol.png"))
v15_xulosa(os.path.join(out, "V15-xulosa.png"))
yaqin_planlar()
print("saved to", out)
