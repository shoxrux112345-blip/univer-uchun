"""Skriptdan tayyor ovoz va subtitrgacha: bitta buyruq.

Ishlatish (repozitoriy ildizidan):
    # 1) Ovozlarni solishtirish: birinchi paragrafni bir nechta ovozda yaratadi
    python3 -m tools.ovoz.pipeline 04-skriptlar/01-suniy-intellekt-qanday-organadi.md \
        --backend gemini --namuna Kore,Puck,Charon,Achird,Sulafat

    # 2) To'liq ovoz + subtitr
    python3 -m tools.ovoz.pipeline 04-skriptlar/01-suniy-intellekt-qanday-organadi.md \
        --backend gemini --ovoz Kore --chiqish assets/01/ovoz

    # 3) O'z ovozingiz: yozuvlarni assets/01/ovoz/xom/ ga 01.wav, 02.wav... (har paragraf) qo'ying
    python3 -m tools.ovoz.pipeline SKRIPT --backend fayl --chiqish assets/01/ovoz

    # Internet/kalitsiz sinov
    python3 -m tools.ovoz.pipeline SKRIPT --backend sinov --chiqish /tmp/sinov

Natija (--chiqish papkasida):
    ovoz.wav        -- mastering qilingan yakuniy ovoz (48 kHz, -14 LUFS)
    ovoz_musiqa.wav -- fon musiqasi bilan (agar --musiqa berilgan bo'lsa)
    subtitr.srt     -- YouTube'ga yuklash uchun subtitr
    vaqtlar.json    -- bo'laklar va paragraflar vaqti, vizual kodlari (tools/video/montaj.py uchun)
    xom/            -- TTS'dan kelgan xom bo'laklar (kesh: qayta ishga tushirsangiz, qayta so'ralmaydi)
"""
import argparse, json, os, random, sys

from . import ishlov, subtitr, tts
from .matn import skriptni_oqish


def bolaklar(bolimlar, bolim_boyicha: bool):
    """TTS so'rovlari ro'yxati. Paragraf bo'yicha: aniqroq vaqt; bo'lim bo'yicha: kamroq so'rov
    (bepul limit kam bo'lsa)."""
    natija = []
    for bi, b in enumerate(bolimlar):
        if bolim_boyicha:
            gaplar = [g for p in b.paragraflar for g in p.gaplar]
            natija.append({"bolim": bi, "sarlavha": b.sarlavha, "gaplar": gaplar,
                           "paragraflar": list(enumerate(b.paragraflar)),
                           "matn": " ".join(p.oqiladi for p in b.paragraflar)})
        else:
            for pi, p in enumerate(b.paragraflar):
                natija.append({"bolim": bi, "sarlavha": b.sarlavha, "gaplar": p.gaplar,
                               "paragraflar": [(pi, p)], "matn": p.oqiladi})
    return natija


def namuna(bolimlar, backend, ovozlar, chiqish, zanjir="standart"):
    """Bir xil paragrafni turli ovozlarda yaratadi: quloq bilan tanlash uchun."""
    matn = bolimlar[0].paragraflar[0].oqiladi
    os.makedirs(chiqish, exist_ok=True)
    for ov in ovozlar:
        xom = os.path.join(chiqish, f"xom_{ov}.wav")
        tayyor = os.path.join(chiqish, f"namuna_{ov}.wav")
        print(f"→ {ov}")
        tts.BACKENDLAR[backend](matn, xom, ovoz=ov)
        ishlov.jimlikni_kesish(xom, xom + ".kes.wav")
        ishlov.mastering(xom + ".kes.wav", tayyor, zanjir=zanjir)
        os.remove(xom + ".kes.wav")
    print(f"Namunalar: {chiqish}/namuna_*.wav")


def ishga_tushir(a):
    bolimlar = skriptni_oqish(a.skript)
    if not bolimlar:
        sys.exit("Skriptda '## Skript' bo'limi topilmadi.")
    if a.zanjir is None:   # siqilgan Edge ovoziga "iliq" ishlov, qolganlariga standart
        a.zanjir = "iliq" if a.backend == "edge" else "standart"
    if a.namuna:
        return namuna(bolimlar, a.backend, a.namuna.split(","), a.chiqish, a.zanjir)

    xom_papka = os.path.join(a.chiqish, "xom")
    ish = os.path.join(a.chiqish, "_ish")
    os.makedirs(xom_papka, exist_ok=True)
    os.makedirs(ish, exist_ok=True)
    rng = random.Random(a.urug)
    royxat = bolaklar(bolimlar, a.bolim_boyicha)
    print(f"{len(royxat)} ta bo'lak, {sum(len(r['matn']) for r in royxat)} belgi")

    fayllar, yozuvlar, vaqtlar, paragraf_vaqtlari, t = [], [], [], [], 0.0
    p0 = os.path.join(ish, "p_boshi.wav")
    ishlov.pauza(ishlov.tabiiy_pauza("boshlanish", rng), p0)
    fayllar.append(p0)
    t += ishlov.davomiylik(p0)

    for i, r in enumerate(royxat, 1):
        xom = os.path.join(xom_papka, f"{i:02}.wav")
        if a.backend == "fayl":
            if not os.path.exists(xom):
                sys.exit(f"Yozuv topilmadi: {xom}")
        elif not os.path.exists(xom) or a.qayta:
            print(f"[{i}/{len(royxat)}] TTS: {r['matn'][:60]}...")
            kw = {"ovoz": a.ovoz} if a.ovoz else {}
            tts.BACKENDLAR[a.backend](r["matn"], xom, **kw)
        kes = os.path.join(ish, f"{i:02}_kes.wav")
        ishlov.jimlikni_kesish(xom, kes)
        dav = ishlov.davomiylik(kes)
        pauzalar = ishlov.jimliklar(kes)
        gap_vaqt = subtitr.gap_vaqtlari([g[1] for g in r["gaplar"]], t, dav, pauzalar)
        yozuvlar += [(b, o, g[0]) for (b, o), g in zip(gap_vaqt, r["gaplar"])]
        k = 0  # paragraf chegaralari: birinchi gapning boshi, oxirgi gapning oxiri
        for pi, p in r["paragraflar"]:
            n = len(p.gaplar)
            paragraf_vaqtlari.append({"bolim": r["bolim"], "paragraf": pi, "sarlavha": r["sarlavha"],
                                      "vizual": p.vizual, "ekran": p.ekran,
                                      "boshi": round(gap_vaqt[k][0], 3),
                                      "oxiri": round(gap_vaqt[k + n - 1][1], 3)})
            k += n
        vaqtlar.append({"bolak": i, "bolim": r["bolim"], "sarlavha": r["sarlavha"],
                        "boshi": round(t, 3), "oxiri": round(t + dav, 3)})
        fayllar.append(kes)
        t += dav
        oxirgi = i == len(royxat)
        keyingi_bolim = not oxirgi and royxat[i]["bolim"] != r["bolim"]
        tur = "tugash" if oxirgi else ("bolim" if keyingi_bolim else "paragraf")
        pz = os.path.join(ish, f"{i:02}_pauza.wav")
        ishlov.pauza(ishlov.tabiiy_pauza(tur, rng), pz)
        fayllar.append(pz)
        t += ishlov.davomiylik(pz)

    ulangan = os.path.join(ish, "ulangan.wav")
    ishlov.ulash(fayllar, ulangan)
    yakuniy = os.path.join(a.chiqish, "ovoz.wav")
    ishlov.mastering(ulangan, yakuniy, zanjir=a.zanjir)
    if a.musiqa:
        ishlov.musiqa_bilan(yakuniy, a.musiqa, os.path.join(a.chiqish, "ovoz_musiqa.wav"))
    subtitr.srt_yozish(yozuvlar, os.path.join(a.chiqish, "subtitr.srt"))
    with open(os.path.join(a.chiqish, "vaqtlar.json"), "w", encoding="utf-8") as f:
        json.dump({"davomiylik": round(ishlov.davomiylik(yakuniy), 3), "bolaklar": vaqtlar,
                   "paragraflar": paragraf_vaqtlari,
                   "gaplar": [{"boshi": round(b, 3), "oxiri": round(o, 3), "matn": g} for b, o, g in yozuvlar]},
                  f, ensure_ascii=False, indent=1)
    print("Tayyor:", json.dumps(ishlov.olchash(yakuniy), ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="Skriptdan tabiiy ovoz va subtitr")
    p.add_argument("skript")
    p.add_argument("--backend", choices=list(tts.BACKENDLAR) + ["fayl"], default="gemini")
    p.add_argument("--ovoz", help="Gemini: Kore, Puck, Charon...; Edge/Azure: uz-UZ-MadinaNeural / uz-UZ-SardorNeural")
    p.add_argument("--chiqish", default="assets/ovoz")
    p.add_argument("--bolim-boyicha", action="store_true", help="Har bo'lim bitta so'rov (bepul limit kam bo'lsa)")
    p.add_argument("--musiqa", help="Fon musiqasi fayli (litsenziyasi tijoriy foydalanishga ruxsat bergan)")
    p.add_argument("--namuna", help="Ovozlarni solishtirish: vergul bilan ovoz nomlari")
    p.add_argument("--qayta", action="store_true", help="Keshni e'tiborsiz qoldirib qayta yaratish")
    p.add_argument("--urug", type=int, default=7, help="Pauzalar uchun tasodifiylik urug'i")
    p.add_argument("--zanjir", choices=["standart", "iliq"], help="Mastering: standart yoki iliq (Edge uchun sukut)")
    ishga_tushir(p.parse_args())


if __name__ == "__main__":
    main()
