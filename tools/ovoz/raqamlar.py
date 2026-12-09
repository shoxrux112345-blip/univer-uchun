"""Raqamlarni o'zbekcha so'z bilan yozish (TTS to'g'ri o'qishi uchun).

Misollar:
    son_sozda(1830)        -> "bir ming sakkiz yuz o'ttiz"
    son_sozda(6_000_000_000) -> "olti milliard"
    tartib_sozda(2026)     -> "ikki ming yigirma oltinchi"
    matndagi_raqamlar("1,83 mlrd so'z, 30% va 2026-yil")
        -> "bir butun yuzdan sakson uch milliard so'z, o'ttiz foiz va ikki ming yigirma oltinchi yil"
"""
import re

BIRLIK = ["nol", "bir", "ikki", "uch", "to'rt", "besh", "olti", "yetti", "sakkiz", "to'qqiz"]
ONLIK = ["", "o'n", "yigirma", "o'ttiz", "qirq", "ellik", "oltmish", "yetmish", "sakson", "to'qson"]
DARAJA = [(10**12, "trillion"), (10**9, "milliard"), (10**6, "million"), (1000, "ming")]
UNLILAR = set("aeiouAEIOU")


def _yuzgacha(n: int) -> str:
    """0 < n < 1000"""
    qism = []
    yuz, qoldiq = divmod(n, 100)
    if yuz:
        qism.append(("yuz" if yuz == 1 else BIRLIK[yuz] + " yuz"))
    on, bir = divmod(qoldiq, 10)
    if on:
        qism.append(ONLIK[on])
    if bir:
        qism.append(BIRLIK[bir])
    return " ".join(qism)


def son_sozda(n: int) -> str:
    if n == 0:
        return "nol"
    if n < 0:
        return "minus " + son_sozda(-n)
    qism = []
    for qiymat, nom in DARAJA:
        if n >= qiymat:
            k, n = divmod(n, qiymat)
            qism.append(f"{son_sozda(k)} {nom}")
    if n:
        qism.append(_yuzgacha(n))
    return " ".join(qism)


def tartib_sozda(n: int) -> str:
    """Tartib son: 1 -> birinchi, 2 -> ikkinchi, 20 -> yigirmanchi."""
    soz = son_sozda(n)
    return soz + ("nchi" if soz[-1] in UNLILAR else "inchi")


KASR_NOMI = {1: "o'ndan", 2: "yuzdan", 3: "mingdan"}


def kasr_sozda(butun: str, kasr: str) -> str:
    """'1', '83' -> 'bir butun yuzdan sakson uch'"""
    kasr = kasr[:3]
    return f"{son_sozda(int(butun))} butun {KASR_NOMI[len(kasr)]} {son_sozda(int(kasr))}"


QISQARTMALAR = {
    r"\bmlrd\b": "milliard",
    r"\bmln\b": "million",
    r"\btrln\b": "trillion",
    r"\bkm\b": "kilometr",
    r"\bkg\b": "kilogramm",
    r"\b(SI)\b": "sun'iy intellekt",
}


def matndagi_raqamlar(matn: str) -> str:
    # "6 000 000" yoki "6 000" -> "6000000" (oraliq bo'shliqli katta sonlar)
    matn = re.sub(r"(?<=\d)[   ](?=\d{3}\b)", "", matn)
    # "1000+" -> "mingdan ortiq"
    matn = re.sub(r"(\d+)\+", lambda m: son_sozda(int(m[1])) + "dan ortiq", matn)
    # Foiz: "30%" yoki "30 %"
    matn = re.sub(r"(\d+)(?:,(\d+))?\s?%",
                  lambda m: (kasr_sozda(m[1], m[2]) if m[2] else son_sozda(int(m[1]))) + " foiz", matn)
    # Oraliq: "15–30" -> "o'n beshdan o'ttizgacha"
    matn = re.sub(r"\b(\d+)\s?[–—]\s?(\d+)\b(?!-)",
                  lambda m: f"{son_sozda(int(m[1]))}dan {son_sozda(int(m[2]))}gacha", matn)
    # Tartib: "2026-yil", "1-video", "3-o'rin"
    matn = re.sub(r"\b(\d+)-(?=[A-Za-zʻ‘'])", lambda m: tartib_sozda(int(m[1])) + " ", matn)
    # O'nli kasr: "1,83"
    matn = re.sub(r"\b(\d+),(\d+)\b", lambda m: kasr_sozda(m[1], m[2]), matn)
    # Oddiy butun son
    matn = re.sub(r"\b\d+\b", lambda m: son_sozda(int(m[0])), matn)
    for naqsh, soz in QISQARTMALAR.items():
        matn = re.sub(naqsh, soz, matn)
    return matn


if __name__ == "__main__":
    for t in ["1830", "6 000 000 000 so'z", "1,83 mlrd", "30%", "2026-yil", "1-video", "100", "1000", "21"]:
        print(f"{t!r:28} -> {matndagi_raqamlar(t)}")
