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


@dataclass
class Bolim:
    sarlavha: str
    paragraflar: list = field(default_factory=list)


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


def tts_uchun(matn: str) -> str:
    """TTS uchun: raqamlar so'z bilan, qavslar va belgilar tabiiy pauzaga aylanadi."""
    t = matndagi_raqamlar(matn)
    t = t.replace("…", "...").replace(" — ", ", ").replace(" – ", ", ")
    t = re.sub(r"\s*:\s*", ": ", t)
    t = t.replace('"', "").replace("“", "").replace("”", "").replace("«", "").replace("»", "")
    return re.sub(r"\s+", " ", t).strip()


def skriptni_oqish(yol: str) -> list:
    """Markdown skriptdan bo'limlarni qaytaradi."""
    qatorlar = open(yol, encoding="utf-8").read().splitlines()
    ichida, bolimlar, joriy, bufer = False, [], None, []

    def paragrafni_yopish():
        nonlocal bufer
        if joriy is not None and bufer:
            asl = _tozalash(" ".join(bufer))
            if asl:
                gaplar = [(g, tts_uchun(g)) for g in gaplarga_bolish(asl)]
                joriy.paragraflar.append(Paragraf(asl, tts_uchun(asl), gaplar))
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
            continue
        bufer.append(s)
    paragrafni_yopish()
    return [b for b in bolimlar if b.paragraflar]


if __name__ == "__main__":
    import sys
    for b in skriptni_oqish(sys.argv[1]):
        print(f"\n### {b.sarlavha}")
        for p in b.paragraflar:
            print(" •", p.oqiladi)
