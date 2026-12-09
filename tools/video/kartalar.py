"""Video uchun avtomatik kartalar (1920x1080 PNG).

- qoralama_karta: AI rasmi hali tayyor bo'lmagan joy uchun vaqtinchalik kadr. Ustida "QORALAMA" belgisi bor,
  shuning uchun yakuniy videoga tasodifan tushib qolmaydi.
- yakuniy_karta: video oxiridagi "Obuna bo'ling" kadri, xohlasangiz Telegram QR kodi bilan.
- moslash: har qanday o'lchamdagi rasmni 16:9 ga kesib, 1920x1080 ga keltiradi.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
NAVY, NAVY2 = (15, 39, 71), (6, 16, 34)
MATN, MATN2 = (239, 239, 239), (156, 172, 196)
URGU = (210, 142, 5)        # #d28e05: slaydlar bilan bir xil urg'u rangi

_SHRIFTLAR = {
    "qalin": ["/usr/share/fonts/opentype/inter/Inter-Bold.otf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"],
    "orta": ["/usr/share/fonts/opentype/inter/Inter-Medium.otf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf"],
}


def shrift(tur: str, olcham: int):
    for yol in _SHRIFTLAR[tur]:
        if os.path.exists(yol):
            return ImageFont.truetype(yol, olcham)
    return ImageFont.load_default(olcham)


def _fon():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)))
    return img, d


def _qatorlarga(d, matn, f, eni):
    sozlar, qatorlar, joriy = matn.split(), [], ""
    for s in sozlar:
        sinov = (joriy + " " + s).strip()
        if d.textlength(sinov, font=f) <= eni:
            joriy = sinov
        else:
            qatorlar.append(joriy)
            joriy = s
    if joriy:
        qatorlar.append(joriy)
    return qatorlar


def _markazda(d, qatorlar, f, y, rang, oraliq):
    for q in qatorlar:
        d.text(((W - d.textlength(q, font=f)) / 2, y), q, font=f, fill=rang)
        y += oraliq
    return y


def _chiroyli(matn: str) -> str:
    """o' g' -> o‘ g‘, qolgan apostrof -> ’ (tutuq belgisi)."""
    for a in ("o", "g", "O", "G"):
        matn = matn.replace(a + "'", a + "\u2018")
    return matn.replace("'", "\u2019")


def qoralama_karta(yol, kod, sarlavha, tavsif):
    img, d = _fon()
    belgi = f"QORALAMA  ·  {kod or '—'} rasmi hali yo‘q"
    fb = shrift("qalin", 34)
    eni = d.textlength(belgi, font=fb) + 56
    d.rounded_rectangle([80, 70, 80 + eni, 136], radius=33, fill=URGU)
    d.text((108, 82), belgi, font=fb, fill=NAVY2)

    fs, ft = shrift("qalin", 84), shrift("orta", 44)
    sq = _qatorlarga(d, _chiroyli(sarlavha), fs, W - 320)
    tq = _qatorlarga(d, _chiroyli(tavsif or ""), ft, W - 420)
    balandlik = len(sq) * 104 + 40 + len(tq) * 60
    y = (H - balandlik) / 2 + 20
    y = _markazda(d, sq, fs, y, MATN, 104) + 40
    _markazda(d, tq, ft, y, MATN2, 60)
    img.save(yol)
    return yol


def yakuniy_karta(yol, kanal=None, telegram=None, keyingi=None):
    """telegram: "@kanal" yoki "https://t.me/kanal". Berilsa QR kod chiziladi."""
    img, d = _fon()
    chap = 160
    qr_bor = False
    if telegram:
        try:
            import qrcode
            havola = telegram if telegram.startswith("http") else "https://t.me/" + telegram.lstrip("@")
            q = qrcode.QRCode(border=2, box_size=14)
            q.add_data(havola)
            q.make(fit=True)
            qr = q.make_image(fill_color="black", back_color="white").convert("RGB").resize((420, 420))
            img.paste(qr, (W - 160 - 420, (H - 420) // 2))
            qr_bor = True
        except ImportError:
            pass
    eni = (W - 160 - 420 - 120 - chap) if qr_bor else (W - 2 * chap)

    y = 300
    if kanal:
        d.text((chap, y - 90), kanal, font=shrift("orta", 48), fill=MATN2)
    d.text((chap, y), "Obuna bo‘ling!", font=shrift("qalin", 120), fill=MATN)
    y += 170
    d.rounded_rectangle([chap, y, chap + 160, y + 10], radius=5, fill=URGU)
    y += 50
    fo = shrift("orta", 50)
    if keyingi:
        for q in _qatorlarga(d, "Keyingi videoda: " + _chiroyli(keyingi), fo, eni):
            d.text((chap, y), q, font=fo, fill=MATN2)
            y += 66
        y += 20
    tg = telegram if telegram else "Telegram kanalimiz havolasi tavsifda"
    if telegram and not telegram.startswith("http"):
        tg = "Telegram: " + telegram
    d.text((chap, y), tg, font=shrift("qalin", 50), fill=URGU)
    img.save(yol)
    return yol


def moslash(kirish, chiqish):
    """Rasmni 16:9 ga markazdan kesadi (cho'zmasdan). Katta rasm asl o'lchamida qoladi:
    Ken Burns kattalashtirganda tiniqlik saqlanadi. 1920x1080 dan kichigi kattalashtiriladi."""
    im = Image.open(kirish).convert("RGB")
    eni = min(im.width, round(im.height * 16 / 9))
    boyi = round(eni * 9 / 16)
    x, y = (im.width - eni) // 2, (im.height - boyi) // 2
    im = im.crop((x, y, x + eni, y + boyi))
    if eni < W:
        im = im.resize((W, H), Image.LANCZOS)
    im.save(chiqish)
    return chiqish


def yozuv(matn, yol):
    """Ekran yozuvi (shaffof PNG): urg'u rangidagi "tabletka", ichida qalin to'q yozuv, yumshoq soya.
    Raqamlar va asosiy fikrlar aytilayotgan paytda ekranning chap yuqorisida chiqadi."""
    from PIL import ImageFilter
    matn = _chiroyli(matn).upper()
    f = shrift("qalin", 64)
    olch = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    x0, y0, x1, y1 = olch.textbbox((0, 0), matn, font=f)
    px, py, soya = 40, 22, 18
    w, h = (x1 - x0) + 2 * px, (y1 - y0) + 2 * py
    img = Image.new("RGBA", (w + 2 * soya, h + 2 * soya), (0, 0, 0, 0))
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle([soya, soya + 6, soya + w, soya + h + 6], radius=22, fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, s.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([soya, soya, soya + w, soya + h], radius=22, fill=URGU + (255,))
    d.text((soya + px - x0, soya + py - y0), matn, font=f, fill=NAVY2 + (255,))
    img.save(yol)
    return yol
