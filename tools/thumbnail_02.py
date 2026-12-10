"""2-video ("SI rasmni qanday chizadi") thumbnaillari (1280x720).

python3 tools/thumbnail_02.py --manba assets/02/diffuziya --irbis irbis-s42

  A: irbis chap tomonda shovqinga "eriydi" (haqiqiy 0-qadam shovqini), matn "SHOVQINDAN RASM?"
  B: bir xil shovqin, ikki tilda so'rov: inglizcha va o'zbekcha natija yonma-yon, matn "O'ZBEKCHA YOZSAM?"
  --reel-muqova YO'L: Reel muqovasi (1080x1920), B g'oyasining vertikal shakli

1-video bilan bir seriya: tepada firuza "SUN'IY INTELLEKT", sariq va oq katta so'zlar, qizil stiker.
YouTube "Test & Compare" bilan A va B sinaladi.
"""
import argparse
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
F = "/usr/share/fonts/opentype/inter/"
YELLOW, WHITE, RED, NAVY2, TEAL = (255, 200, 61), (255, 255, 255), (227, 38, 54), (6, 16, 34), (45, 212, 191)
GREEN = (22, 163, 74)
ILDIZ = os.path.join(os.path.dirname(__file__), "..")


def font(n, s):
    return ImageFont.truetype(F + n, s)


def kattalashtir(im, w, h):
    """Kichik rasmni (768x432) kattalashtirish: Lanczos + yengil keskinlik."""
    return im.resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def soyali_matn(img, xy, matn, f, rang, soya=8, anchor="la"):
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).text((xy[0] + 4, xy[1] + 6), matn, font=f, fill=(0, 0, 0, 220), anchor=anchor)
    img = Image.alpha_composite(img, s.filter(ImageFilter.GaussianBlur(soya)))
    ImageDraw.Draw(img).text(xy, matn, font=f, fill=rang, anchor=anchor)
    return img


def stiker(img, xy, matn, burchak=-6, o=48, rang=RED):
    f = font("Inter-Black.otf", o)
    b = ImageDraw.Draw(img).textbbox((0, 0), matn, font=f)
    w, h = b[2] - b[0] + 56, b[3] - b[1] + 44
    st = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=rang)
    sd.text((w / 2, h / 2), matn, font=f, fill=WHITE, anchor="mm")
    st = st.rotate(burchak, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.alpha_composite(Image.new("RGBA", st.size, (0, 0, 0, 150)), (xy[0] + 6, xy[1] + 10))
    m = Image.new("L", img.size, 0)
    m.paste(st.getchannel("A"), (xy[0] + 6, xy[1] + 10))
    sh.putalpha(m.point(lambda v: v * 150 // 255).filter(ImageFilter.GaussianBlur(10)))
    img = Image.alpha_composite(img, sh)
    img.alpha_composite(st, xy)
    return img


def qadam_kadri(manba, nom, i):
    fayllar = sorted(glob.glob(os.path.join(manba, nom + "-qadamlar", "*.*")))
    return Image.open(fayllar[i]).convert("RGB")


def thumbnail_a(manba, nom, chiqish):
    """Irbis (ko'zgu aksida: yuzi o'ngda), chap tomoni shovqinga eriydi; chapda matn."""
    rasm = Image.open(os.path.join(manba, nom + ".png")).convert("RGB").transpose(Image.FLIP_LEFT_RIGHT)
    shovqin = qadam_kadri(manba, nom, 0).transpose(Image.FLIP_LEFT_RIGHT)
    # Rasm biroz kattalashtirilib o'ngga suriladi: yuz o'ng uchdan birda, chapda matn uchun joy
    k = 1.18
    rw, rh = round(W * k), round(H * k)
    rasm, shovqin = kattalashtir(rasm, rw, rh), shovqin.resize((rw, rh), Image.NEAREST)
    x0, y0 = rw - W, round((rh - H) * 0.35)
    rasm = np.asarray(rasm.crop((x0, y0, x0 + W, y0 + H)), dtype=np.float32)
    shovqin = np.asarray(shovqin.crop((x0, y0, x0 + W, y0 + H)), dtype=np.float32)
    # Erish chegarasi to'g'ri chiziq emas: shovqinli, "piksellar sochilib ketayotgandek"
    rng = np.random.default_rng(3)
    xs = np.arange(W, dtype=np.float32)[None, :]
    ys = np.arange(H, dtype=np.float32)[:, None]
    chegara = 540 + 40 * np.sin(ys / 70.0) + rng.normal(0, 1, (H, W)).astype(np.float32) * 38
    a = np.clip((xs - chegara) / 150.0 + 0.5, 0, 1)[..., None]
    aralash = rasm * a + shovqin * (1 - a)
    img = Image.fromarray(aralash.clip(0, 255).astype(np.uint8)).convert("RGBA")
    # Chapdan qorong'i gradient: matn shovqin ustida ham o'qiladi
    q = np.zeros((H, W, 4), np.uint8)
    q[..., :3] = NAVY2
    q[..., 3] = (np.clip(1 - xs / 760.0, 0, 1) ** 1.2 * 245).astype(np.uint8)
    img = Image.alpha_composite(img, Image.fromarray(q, "RGBA"))
    img = soyali_matn(img, (64, 70), "SUN’IY INTELLEKT", font("Inter-Black.otf", 54), TEAL)
    img = soyali_matn(img, (56, 150), "SHOVQINDAN", font("Inter-Black.otf", 112), YELLOW)
    img = soyali_matn(img, (56, 290), "RASM?", font("Inter-Black.otf", 150), WHITE)
    img = stiker(img, (70, 540), "25 QADAM", burchak=5, o=50)
    img.convert("RGB").save(chiqish)
    return chiqish


def panel(img, im, x, y, w, h, yorliq, rang, belgi):
    """Yumaloq burchakli rasm paneli, pastida til yorlig'i (yashil yoki qizil)."""
    im = kattalashtir(im, w, h) if im.size != (w, h) else im
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=255)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x + 4, y + 12, x + w + 4, y + h + 12], radius=26, fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(14)))
    ram = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ram).rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], radius=31, fill=rang)
    img = Image.alpha_composite(img, ram)
    img.paste(im, (x, y), m)
    d = ImageDraw.Draw(img)
    f = font("Inter-Black.otf", 44)
    matn = f"{belgi}  {yorliq}"
    b = d.textbbox((0, 0), matn, font=f)
    tw = b[2] - b[0]
    cx, cy = x + w // 2, y + h
    d.rounded_rectangle([cx - tw / 2 - 26, cy - 34, cx + tw / 2 + 26, cy + 38], radius=36, fill=rang)
    d.text((cx, cy + 2), matn, font=f, fill=WHITE, anchor="mm")
    return img


def thumbnail_b(manba, nom, uz_nom, chiqish):
    """Bir xil shovqin, ikki tilda so'rov: chapda inglizcha (yaxshi), o'ngda o'zbekcha natija."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(15 * (1 - t) + 6 * t), int(39 * (1 - t) + 16 * t), int(71 * (1 - t) + 34 * t), 255))
    img = soyali_matn(img, (W // 2, 26), "SUN’IY INTELLEKT", font("Inter-Black.otf", 46), TEAL, anchor="ma")
    img = soyali_matn(img, (W // 2, 80), "O‘ZBEKCHA YOZSAM?", font("Inter-Black.otf", 104), YELLOW, anchor="ma")
    en = Image.open(os.path.join(manba, nom + ".png")).convert("RGB")
    uz = Image.open(os.path.join(manba, uz_nom + ".png")).convert("RGB")
    pw, ph = 598, 336
    img = panel(img, en, 28, 250, pw, ph, "ENGLISH", GREEN, "✓")
    img = panel(img, uz, W - 28 - pw, 250, pw, ph, "O‘ZBEKCHA", RED, "✗")
    img.convert("RGB").save(chiqish)
    return chiqish


def reel_muqova(manba, nom, uz_nom, chiqish):
    """Reel muqovasi (1080x1920): tepada inglizcha so'rov natijasi, pastda o'zbekchasi, o'rtadagi chok ustida
    savol (vertikal.muqova uslubida). Til yorliqlari eng oxirida chiziladi: qorong'i gradient ostida qolmaydi."""
    import sys
    import tempfile
    sys.path.insert(0, ILDIZ)
    from tools.video.vertikal import muqova
    RW, RH = 1080, 1920
    fon = Image.new("RGB", (RW, RH), NAVY2)
    for j, (n, markaz) in enumerate(((nom, 0.33), (uz_nom, 0.55))):
        im = Image.open(os.path.join(manba, n + ".png")).convert("RGB")
        h = RH // 2
        im = kattalashtir(im, round(im.width * h / im.height), h)
        x0 = min(max(0, round(im.width * markaz) - RW // 2), im.width - RW)
        fon.paste(im.crop((x0, 0, x0 + RW, h)), (0, j * h))
    with tempfile.TemporaryDirectory() as tmp:
        fon_yol = os.path.join(tmp, "fon.png")
        fon.save(fon_yol)
        muqova(fon_yol, ["O‘ZBEKCHA", "YOZSAM?"], "O‘ZBEKCHA", chiqish, matn_y=960)
    img = Image.open(chiqish).convert("RGB")
    d = ImageDraw.Draw(img)
    f = font("Inter-Black.otf", 54)
    for y, yorliq, rang, belgi in ((660, "ENGLISH", GREEN, "✓"), (1168, "O‘ZBEKCHA", RED, "✗")):
        matn = f"{belgi}  {yorliq}"
        tw = d.textlength(matn, font=f)
        d.rounded_rectangle([RW // 2 - tw / 2 - 34, y, RW // 2 + tw / 2 + 34, y + 92], radius=46, fill=rang)
        d.text((RW // 2, y + 47), matn, font=f, fill=WHITE, anchor="mm")
    img.save(chiqish, quality=93)
    return chiqish


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--manba", default=os.path.join(ILDIZ, "assets", "02", "diffuziya"))
    p.add_argument("--irbis", default="irbis-s42")
    p.add_argument("--uz", default="irbis-uz-s42")
    p.add_argument("--chiqish", default=os.path.join(ILDIZ, "04-skriptlar"))
    p.add_argument("--faqat", nargs="*", default=["A", "B"])
    p.add_argument("--reel-muqova", help="Reel muqovasi JPG yo'li (masalan assets/02/reel-02-muqova.jpg)")
    a = p.parse_args()
    if "A" in a.faqat:
        print("saved", thumbnail_a(a.manba, a.irbis, os.path.join(a.chiqish, "02-thumbnail.png")))
    if "B" in a.faqat:
        print("saved", thumbnail_b(a.manba, a.irbis, a.uz, os.path.join(a.chiqish, "02-thumbnail-b.png")))
    if a.reel_muqova:
        print("saved", reel_muqova(a.manba, a.irbis, a.uz, a.reel_muqova))
