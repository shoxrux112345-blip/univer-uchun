"""Skript (markdown) faylidan ovozda o'qiladigan matnni ajratib olish.

Skript tuzilmasi (04-skriptlar/*.md):
    ## Skript
    ### 0:00–0:35 | Kirish (hook)
    `[EKRAN: ...]`          <- o'qilmaydi
    Oddiy paragraf matni.   <- o'qiladi
    ---                     <- "Skript" bo'limi tugadi

Natija: bo'limlar ro'yxati, har birida paragraflar, har paragrafda gaplar.
"""
from dataclasses import dataclass, field
import re

from .raqamlar import matndagi_raqamlar


@dataclass
class Paragraf:
    asl: str                      # ekranda/subtitrda ko'rinadigan matn
    oqiladi: str                  # TTS uchun tayyorlangan matn (raqamlar so'z bilan)
    gaplar: list = field(default_factory=list)   # (asl, oqiladi) juftliklari
    vizual: str = None            # shu paragrafdan oldingi [EKRAN] kodi, masalan "V3"
    ekran: str = None             # [EKRAN: ...] ichidagi tavsif (qoralama karta uchun)


@dataclass
class Bolim:
    sarlavha: str
    paragraflar: list = field(default_factory=list)


EKRAN = re.compile(r"`\[EKRAN:\s*(.*?)\]`\s*(?:\((V\d+)\))?")
GAP_CHEGARASI = re.compile(r"(?<=[.!?…])\s+(?=[A-ZА-ЯЎҚҒҲ0-9\"“«(])")


def _tozalash(matn: str) -> str:
    matn = re.sub(r"\*\*(.+?)\*\*", r"\1", matn)          # **qalin**
    matn = re.sub(r"`[^`]*`", "", matn)                    # `[EKRAN: ...]` va kod
    matn = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", matn)  # [havola](url)
    matn = matn.replace("’", "'").replace("ʼ", "'")
    matn = matn.replace("‘", "'").replace("ʻ", "'")
    matn = re.sub(r"\s+", " ", matn).strip()
    return matn


def gaplarga_bolish(matn: str) -> list:
    return [g.strip() for g in GAP_CHEGARASI.split(matn) if g.strip()]


# Qisqartmalar va raqamli belgilar: subtitrda asl ko'rinishda qoladi, ovozda shunday o'qiladi
OQILISH = [
    (r"\bPM\s?2[.,]5\b", "pe-em ikki yarim"),
    (r"\bPM\s?10\b", "pe-em o'n"),
    (r"\bFFP2\b", "ef-ef-pe ikki"),
    (r"\bN95\b", "en to'qson besh"),
    (r"\bJSST\b", "Jahon sog'liqni saqlash tashkiloti"),
    (r"\bIQAir\b", "ay-kyu-eyr"),
    (r"\bTOSHKENT\b", "Toshkent"),          # katta harf: harfma-harf o'qilmasin
]


SON_SOZLARI = ["nol", "bir", "ikki", "uch", "to'rt", "besh", "olti", "yetti", "sakkiz", "to'qqiz", "o'n", "yigirma",
               "o'ttiz", "qirq", "ellik", "oltmish", "yetmish", "sakson", "to'qson", "yuz", "ming", "million",
               "milliard", "yarim"]


def tts_uchun(matn: str) -> str:
    """TTS uchun: qisqartmalar o'qilishicha, raqamlar so'z bilan, qavslar va belgilar tabiiy pauzaga aylanadi."""
    t = matn
    for naqsh, oqilishi in OQILISH:
        t = re.sub(naqsh, oqilishi, t)
    t = matndagi_raqamlar(t)
    # "15 dan", "PM2.5 ni": raqamdan keyin ajralib qolgan qo'shimcha so'zga qo'shiladi ("o'n beshdan")
    t = re.sub(r"\b(" + "|".join(SON_SOZLARI) + r") (ni|ning|ga|da|dan|gacha)\b", r"\1\2", t)
    t = t.replace("…", "...").replace(" — ", ", ").replace(" – ", ", ")
    t = re.sub(r"\s*:\s*", ": ", t)
    t = t.replace('"', "").replace("“", "").replace("”", "").replace("«", "").replace("»", "")
    return re.sub(r"\s+", " ", t).strip()


def skriptni_oqish(yol: str) -> list:
    """Markdown skriptdan bo'limlarni qaytaradi."""
    qatorlar = open(yol, encoding="utf-8").read().splitlines()
    ichida, bolimlar, joriy, bufer = False, [], None, []
    kutilgan = None   # (kod, tavsif): keyingi paragrafga biriktiriladi

    def paragrafni_yopish():
        nonlocal bufer, kutilgan
        if joriy is not None and bufer:
            asl = _tozalash(" ".join(bufer))
            if asl:
                gaplar = [(g, tts_uchun(g)) for g in gaplarga_bolish(asl)]
                kod, tavsif = kutilgan or (None, None)
                joriy.paragraflar.append(Paragraf(asl, tts_uchun(asl), gaplar, kod, tavsif))
                kutilgan = None
        bufer = []

    for q in qatorlar:
        s = q.strip()
        if s.startswith("## "):
            if ichida:  # keyingi ## sarlavha: skript tugadi
                break
            ichida = s[3:].strip().lower().startswith("skript")
            continue
        if not ichida:
            continue
        if s == "---":
            break
        if s.startswith("### "):
            paragrafni_yopish()
            sarlavha = s[4:].split("|", 1)[-1].strip()
            joriy = Bolim(sarlavha)
            bolimlar.append(joriy)
            continue
        if not s or s.startswith(">") or s.startswith("`[") or s.startswith("|"):
            paragrafni_yopish()
            m = EKRAN.match(s)
            if m:
                kutilgan = (m.group(2), m.group(1).strip())
            continue
        bufer.append(s)
    paragrafni_yopish()
    return [b for b in bolimlar if b.paragraflar]


if __name__ == "__main__":
    import sys
    for b in skriptni_oqish(sys.argv[1]):
        print(f"\n### {b.sarlavha}")
        for p in b.paragraflar:
            print(f" • [{p.vizual or ''}]", p.oqiladi[:90])
