"""Gap vaqtlaridan SRT subtitr yaratish.

Subtitrda asl matn ko'rsatiladi ("6 milliard"), ovozda esa so'z bilan o'qilgan ("olti milliard").
Bir kadrda ko'pi bilan 2 qator x 42 belgi (YouTube va telefon uchun qulay).
"""
import re

QATOR = 42


def _vaqt(s: float) -> str:
    ms = int(round(s * 1000))
    soat, ms = divmod(ms, 3_600_000)
    daq, ms = divmod(ms, 60_000)
    son, ms = divmod(ms, 1000)
    return f"{soat:02}:{daq:02}:{son:02},{ms:03}"


def _qatorlarga(matn: str, kenglik=QATOR) -> list:
    sozlar, qatorlar, joriy = matn.split(), [], ""
    for s in sozlar:
        if len(joriy) + len(s) + 1 > kenglik and joriy:
            qatorlar.append(joriy)
            joriy = s
        else:
            joriy = f"{joriy} {s}".strip()
    if joriy:
        qatorlar.append(joriy)
    return qatorlar


def _kadrlarga(matn: str) -> list:
    """Uzun gapni 2 qatorli kadrlarga bo'ladi, imkon qadar vergul joyidan."""
    qatorlar = _qatorlarga(matn)
    if len(qatorlar) <= 2:
        return ["\n".join(qatorlar)]
    qismlar = [q.strip() for q in re.split(r"(?<=[,:;])\s+", matn) if q.strip()]
    kadrlar, joriy = [], ""
    for q in qismlar:
        sinov = f"{joriy} {q}".strip()
        if len(_qatorlarga(sinov)) <= 2:
            joriy = sinov
        else:
            if joriy:
                kadrlar.append(joriy)
            joriy = q
    if joriy:
        kadrlar.append(joriy)
    natija = []
    for k in kadrlar:   # vergulsiz juda uzun qism: so'zlar bo'yicha
        q = _qatorlarga(k)
        natija += ["\n".join(q[i:i + 2]) for i in range(0, len(q), 2)]
    return natija


def gap_vaqtlari(gaplar_tts: list, boshi: float, dav: float, pauzalar: list) -> list:
    """Bo'lak ichidagi gaplar vaqtini topadi: belgilar soniga mutanosib taxmin,
    keyin eng yaqin haqiqiy pauzaga "yopishtiriladi"."""
    jami = sum(len(g) for g in gaplar_tts) or 1
    chegaralar, t = [], 0.0
    for g in gaplar_tts[:-1]:
        t += dav * len(g) / jami
        yaqin = min(pauzalar, key=lambda p: abs((p[0] + p[1]) / 2 - t), default=None)
        if yaqin and abs((yaqin[0] + yaqin[1]) / 2 - t) < 0.8:
            t = (yaqin[0] + yaqin[1]) / 2
        chegaralar.append(t)
    nuqtalar = [0.0] + chegaralar + [dav]
    return [(boshi + nuqtalar[i], boshi + nuqtalar[i + 1]) for i in range(len(gaplar_tts))]


def srt_yozish(yozuvlar: list, yol: str):
    """yozuvlar: [(boshi, oxiri, asl_gap), ...]"""
    bloklar, n = [], 1
    for boshi, oxiri, gap in yozuvlar:
        kadrlar = _kadrlarga(gap)
        jami = sum(len(k) for k in kadrlar) or 1
        t = boshi
        for k in kadrlar:
            dav = (oxiri - boshi) * len(k) / jami
            bloklar.append(f"{n}\n{_vaqt(t)} --> {_vaqt(t + dav - 0.04)}\n{k}\n")
            n += 1
            t += dav
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(bloklar))
