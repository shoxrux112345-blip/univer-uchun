"""Ovoz + rasmlar + slaydlar -> tayyor video (MP4, 1920x1080, 30 kadr/s).

Avval ovozni yarating (tools/ovoz/pipeline.py), u vaqtlar.json yozadi: qaysi paragraf qachon
boshlanadi va unga qaysi vizual (V1, V2...) tegishli. Montaj shu vaqtlar bo'yicha rasmlarni
almashtiradi, har biriga sekin harakat (Ken Burns) beradi va o'tishlarni silliq qiladi.

Ishlatish (repozitoriy ildizidan):
    python3 -m tools.video.montaj --ovoz assets/01/ovoz \
        --rasmlar assets/01/rasmlar 04-skriptlar/01-slaydlar \
        --chiqish assets/01/video.mp4

    # Tez qoralama (sifat pastroq, 3-4 barobar tez):   --tez
    # Subtitrni videoga "yopishtirish" (Shorts uchun):  --subtitr-kuydirish
    # Yakuniy kadr uchun:  --kanal "Kanal nomi" --telegram @kanal --keyingi "SI rasmni qanday chizadi"

Rasmlar nomi: V1.png, V2.jpg, V6-taxmin.png ... (kod bilan boshlanadi). Topilmagan rasm o'rniga
"QORALAMA" belgili vaqtinchalik karta qo'yiladi va oxirida ro'yxati chiqariladi.
"""
import argparse, glob, json, math, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

from . import kartalar

FPS = 30
OTISH = 0.6          # o'tish (crossfade) davomiyligi, soniya
RASM_KENG = (".png", ".jpg", ".jpeg", ".webp")

# Ken Burns harakatlari: (kattalashtirish, gorizontal joy 0..1, vertikal joy 0..1), e = 0..1 silliq vaqt
HARAKATLAR = {
    "yaqinlash": lambda e: (1 + 0.10 * e, 0.5, 0.5),
    "uzoqlash":  lambda e: (1.10 - 0.10 * e, 0.5, 0.5),
    "ongga":     lambda e: (1.08, e, 0.5),
    "chapga":    lambda e: (1.08, 1 - e, 0.5),
    "slayd":     lambda e: (1 + 0.025 * e, 0.5, 0.5),   # matnli slayd: juda yengil
    "turg'un":   lambda e: (1.0, 0.5, 0.5),
}
TARTIB = ["yaqinlash", "ongga", "uzoqlash", "chapga"]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def rasm_top(kod, papkalar):
    if not kod:
        return None
    k = kod.lower()
    for p in papkalar:
        for yol in sorted(glob.glob(os.path.join(p, "*"))):
            nom, keng = os.path.splitext(os.path.basename(yol).lower())
            if keng in RASM_KENG and (nom == k or nom.startswith(k + "-") or nom.startswith(k + "_")):
                return yol
    return None


def segmentlar(vaqtlar):
    """Har bir vizual boshlanadigan paragrafdan yangi segment. Chegara: paragraflar orasidagi pauza o'rtasi."""
    par = vaqtlar["paragraflar"]
    seg = []
    for i, p in enumerate(par):
        if i == 0 or p.get("vizual"):
            chegara = 0.0 if i == 0 else (par[i - 1]["oxiri"] + p["boshi"]) / 2
            seg.append({"kod": p.get("vizual"), "ekran": p.get("ekran"), "sarlavha": p["sarlavha"],
                        "boshi": chegara})
    for i, s in enumerate(seg):
        s["oxiri"] = seg[i + 1]["boshi"] if i + 1 < len(seg) else vaqtlar["davomiylik"]
    return seg


def klip(rasm, harakat, kadrlar, chiqish, tez):
    """Ken Burns klipi. Har kadr piksel ichidagi aniqlik bilan kesiladi, shuning uchun ffmpeg
    zoompan'dagi kabi butun pikselga yaxlitlashdan kelib chiqadigan titrash bo'lmaydi.
    OpenCV bo'lsa u ishlatiladi (tez), bo'lmasa PIL (sekinroq, natija bir xil)."""
    try:
        import cv2, numpy as np
    except ImportError:
        cv2 = None
    from PIL import Image
    im = Image.open(rasm).convert("RGB")
    # Manbani eng katta kattalashtirishga yetadigan o'lchamga bir marta sifatli kichraytiramiz:
    # keyin har kadrda deyarli 1:1 namuna olinadi (aliasing bo'lmaydi)
    eng_z = max(HARAKATLAR[harakat](e)[0] for e in (0, 0.5, 1))
    k = min(1.0, (1920 * eng_z * 1.02) / im.width)
    if k < 1.0:
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    W, H = im.size
    manba = np.asarray(im) if cv2 else im
    jarayon = subprocess.Popen(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
         "-preset", "ultrafast" if tez else "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", chiqish],
        stdin=subprocess.PIPE)
    n = max(kadrlar - 1, 1)
    for i in range(kadrlar):
        e = (1 - math.cos(math.pi * i / n)) / 2
        z, px, py = HARAKATLAR[harakat](e)
        bw, bh = W / z, H / z
        x0, y0 = (W - bw) * px, (H - bh) * py
        if cv2:
            m = 1920 / bw
            M = np.float32([[m, 0, -x0 * m], [0, m, -y0 * m]])
            kadr = cv2.warpAffine(manba, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            jarayon.stdin.write(kadr.tobytes())
        else:
            kadr = manba.transform((1920, 1080), Image.EXTENT, (x0, y0, x0 + bw, y0 + bh), Image.BILINEAR)
            jarayon.stdin.write(kadr.tobytes())
    jarayon.stdin.close()
    if jarayon.wait() != 0:
        raise RuntimeError(f"ffmpeg klip xatosi: {chiqish}")


def _klip_ish(args):
    klip(*args)
    return args[3]


def _srt_yol(yol):
    """subtitles filtri uchun yo'lni ekranlash."""
    return os.path.abspath(yol).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def yig(a):
    vaqtlar = json.load(open(os.path.join(a.ovoz, "vaqtlar.json"), encoding="utf-8"))
    if isinstance(vaqtlar, list) or "paragraflar" not in vaqtlar:
        sys.exit("vaqtlar.json eski formatda: ovozni tools/ovoz/pipeline.py bilan qayta yarating.")
    ovoz = a.audio or next(y for y in (os.path.join(a.ovoz, "ovoz_musiqa.wav"), os.path.join(a.ovoz, "ovoz.wav"))
                          if os.path.exists(y))
    ish = os.path.join(os.path.dirname(os.path.abspath(a.chiqish)), "_ish_video")
    os.makedirs(ish, exist_ok=True)

    seg = segmentlar(vaqtlar)
    jami = round(vaqtlar["davomiylik"] * FPS)
    T = round(OTISH * FPS)
    h = T // 2
    B = [round(s["boshi"] * FPS) for s in seg] + [jami]
    yoq, klip_fayllar, vazifalar = [], [], []
    for i, s in enumerate(seg):
        manba = rasm_top(s["kod"], a.rasmlar)
        oxirgi = i == len(seg) - 1
        if manba:
            harakat = "slayd" if "slayd" in manba.lower() else TARTIB[i % len(TARTIB)]
        elif oxirgi and s["ekran"] and any(w in s["ekran"].lower() for w in ("qr", "logotip", "obuna")):
            manba = kartalar.yakuniy_karta(os.path.join(ish, f"karta_{i:02}.png"),
                                           a.kanal, a.telegram, a.keyingi)
            harakat = "slayd"
        else:
            manba = kartalar.qoralama_karta(os.path.join(ish, f"karta_{i:02}.png"),
                                            s["kod"], s["sarlavha"], s["ekran"])
            harakat = "slayd"
            yoq.append(s["kod"] or f"#{i + 1}")
        kadr = kartalar.moslash(manba, os.path.join(ish, f"kadr_{i:02}.png"))
        boshi = max(0, B[i] - h) if i > 0 else 0
        oxiri = min(jami, B[i + 1] + h) if not oxirgi else jami
        chiq = os.path.join(ish, f"klip_{i:02}.mp4")
        print(f"[{i + 1}/{len(seg)}] {s['kod'] or '-':4} {harakat:9} {(oxiri - boshi) / FPS:6.1f}s  "
              f"{os.path.basename(manba)}")
        vazifalar.append((kadr, harakat, oxiri - boshi, chiq, a.tez))
        klip_fayllar.append(chiq)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 1)) as ijro:
        for tayyor in ijro.map(_klip_ish, vazifalar):
            print("  klip tayyor:", os.path.basename(tayyor))

    # Kliplarni crossfade bilan ulash: i-o'tish B[i] atrofida markazlashgan
    kirishlar, filtr, oldingi = [], [], "0:v"
    for f in klip_fayllar:
        kirishlar += ["-i", f]
    for i in range(1, len(klip_fayllar)):
        nom = f"x{i}"
        filtr.append(f"[{oldingi}][{i}:v]xfade=transition=fade:duration={T / FPS:.4f}:"
                     f"offset={(B[i] - h) / FPS:.4f}[{nom}]")
        oldingi = nom
    oxirgi_f = f"fade=t=in:st=0:d=0.5,fade=t=out:st={jami / FPS - 0.8:.3f}:d=0.8"
    if a.subtitr_kuydirish:
        srt = os.path.join(a.ovoz, "subtitr.srt")
        uslub = ("FontName=Inter,FontSize=17,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,"
                 "BorderStyle=1,Outline=1.6,Shadow=0,MarginV=26")
        oxirgi_f += f",subtitles='{_srt_yol(srt)}':force_style='{uslub}'"
    filtr.append(f"[{oldingi}]{oxirgi_f},format=yuv420p[v]")

    n = len(klip_fayllar)
    ffmpeg(*kirishlar, "-i", ovoz, "-filter_complex", ";".join(filtr),
           "-map", "[v]", "-map", f"{n}:a", "-r", str(FPS),
           "-c:v", "libx264", "-preset", "veryfast" if a.tez else "medium", "-crf", "20" if a.tez else "18",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{jami / FPS:.3f}",
           "-movflags", "+faststart", a.chiqish)
    srt = os.path.join(a.ovoz, "subtitr.srt")
    if os.path.exists(srt):
        shutil.copy(srt, os.path.splitext(a.chiqish)[0] + ".srt")
    if not a.ish_qoldir:
        shutil.rmtree(ish, ignore_errors=True)

    print(f"\nTayyor: {a.chiqish}  ({jami / FPS:.1f} s)")
    if yoq:
        print("Diqqat, rasmi yo'q (QORALAMA karta qo'yildi): " + ", ".join(yoq))
        print("Rasmlarni " + a.rasmlar[0] + " ga V1.png, V2.png... nomi bilan qo'ying va qayta ishga tushiring.")


def main():
    p = argparse.ArgumentParser(description="Ovoz va rasmlardan video yig'ish")
    p.add_argument("--ovoz", required=True, help="pipeline chiqish papkasi (ovoz.wav, vaqtlar.json, subtitr.srt)")
    p.add_argument("--rasmlar", nargs="+", default=[], help="rasm va slayd papkalari (V1.png, V6-taxmin.png...)")
    p.add_argument("--chiqish", required=True, help="natija: .mp4")
    p.add_argument("--audio", help="boshqa audio fayl (standart: ovoz_musiqa.wav, bo'lmasa ovoz.wav)")
    p.add_argument("--subtitr-kuydirish", action="store_true", help="subtitrni kadrga yozish")
    p.add_argument("--tez", action="store_true", help="tez qoralama render")
    p.add_argument("--kanal", help="yakuniy kadrda kanal nomi")
    p.add_argument("--telegram", help="yakuniy kadr uchun @kanal yoki t.me havolasi (QR kod chiziladi)")
    p.add_argument("--keyingi", help="yakuniy kadrda: keyingi video mavzusi")
    p.add_argument("--ish-qoldir", action="store_true", help="oraliq fayllarni o'chirmaslik")
    yig(p.parse_args())


if __name__ == "__main__":
    main()
