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

Rasmlar nomi: V1.png, V2.jpg, V6-taxmin.png ... (kod bilan boshlanadi). Tayyor animatsiya ham bo'lishi mumkin:
V1-jarayon.mp4 (sahna uzunligiga avtomatik moslanadi). Topilmagan rasm o'rniga
"QORALAMA" belgili vaqtinchalik karta qo'yiladi va oxirida ro'yxati chiqariladi.
"""
import argparse, glob, json, math, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

from . import kartalar

FPS = 30
OTISH = 0.6          # o'tish (crossfade) davomiyligi, soniya
RASM_KENG = (".png", ".jpg", ".jpeg", ".webp")
VIDEO_KENG = (".mp4", ".mov", ".webm")   # tayyor animatsiya (masalan, diffuziya jarayoni)

# Ken Burns harakatlari: (kattalashtirish, gorizontal joy 0..1, vertikal joy 0..1), e = 0..1 silliq vaqt
HARAKATLAR = {
    "yaqinlash": lambda e: (1 + 0.10 * e, 0.5, 0.5),
    "uzoqlash":  lambda e: (1.10 - 0.10 * e, 0.5, 0.5),
    "ongga":     lambda e: (1.08, e, 0.5),
    "chapga":    lambda e: (1.08, 1 - e, 0.5),
    "slayd":     lambda e: (1 + 0.025 * e, 0.5, 0.5),   # matnli slayd: juda yengil
    # Uzun slaydning ikkinchi rakursi: yengil "yaqinlashib kesish" (matn chetdan kesilmaydi,
    # pastki mazmun subtitr hududiga tushmaydi: slaydlar_01.PAST bilan mos)
    "slayd_yaqin": lambda e: (1.07 + 0.025 * e, 0.5, 0.42),
    "turg'un":   lambda e: (1.0, 0.5, 0.5),
    # Yaqin plan: rasmning bir qismiga "kamera" yaqinlashadi (uzun sahnani jonlantiradi)
    "detal_chap": lambda e: (1.32 + 0.06 * e, 0.18, 0.45),
    "detal_ong":  lambda e: (1.32 + 0.06 * e, 0.82, 0.45),
    "detal_past": lambda e: (1.30 + 0.05 * e, 0.5, 0.78),
}
TARTIB = ["yaqinlash", "ongga", "uzoqlash", "chapga"]
# Uzun sahna (rasm) shu soniyadan oshsa, bir nechta "kamera rakursi"ga bo'linadi
BOLAK_MAX, BOLAK_UZ = 14.0, 9.5
RAKURSLAR = ["detal_chap", "detal_ong", "detal_past"]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def rasm_top(kod, papkalar):
    if not kod:
        return None
    k = kod.lower()
    for p in papkalar:
        for yol in sorted(glob.glob(os.path.join(p, "*"))):
            nom, keng = os.path.splitext(os.path.basename(yol).lower())
            if keng in RASM_KENG + VIDEO_KENG and (nom == k or nom.startswith(k + "-") or nom.startswith(k + "_")):
                return yol
    return None


def segmentlar(vaqtlar, quyruq=0.0):
    """Har bir vizual boshlanadigan paragrafdan yangi segment. Chegara: paragraflar orasidagi pauza o'rtasi.
    quyruq: ovoz tugagandan keyingi qo'shimcha soniyalar (YouTube yakuniy ekrani uchun)."""
    par = vaqtlar["paragraflar"]
    seg = []
    for i, p in enumerate(par):
        if i == 0 or p.get("vizual"):
            chegara = 0.0 if i == 0 else (par[i - 1]["oxiri"] + p["boshi"]) / 2
            seg.append({"kod": p.get("vizual"), "ekran": p.get("ekran"), "sarlavha": p["sarlavha"],
                        "boshi": chegara})
    for i, s in enumerate(seg):
        s["oxiri"] = seg[i + 1]["boshi"] if i + 1 < len(seg) else vaqtlar["davomiylik"] + quyruq
    return seg


def _norm(t):
    t = t.lower()
    for a in "‘’ʻʼ`´":
        t = t.replace(a, "'")
    return " ".join(t.replace('"', " ").replace("«", " ").replace("»", " ").split())


def yozuvlar_jadvali(skript):
    """Skriptdagi "## Ekran yozuvlari" jadvali: | gapdagi kalit so'z | ekranda chiqadigan yozuv |"""
    if not skript or not os.path.exists(skript):
        return []
    qatorlar, ichida = [], False
    for q in open(skript, encoding="utf-8"):
        q = q.strip()
        if q.startswith("## "):
            ichida = q[3:].lower().startswith("ekran yozuvlari")
            continue
        if ichida and q.startswith("|") and not set(q) <= set("|-: "):
            kat = [k.strip().strip("`") for k in q.strip("|").split("|")]
            if len(kat) >= 2 and kat[0].lower() not in ("kalit", "gapdagi kalit so'z"):
                qatorlar.append((kat[0], kat[1]))
    return qatorlar


def yozuv_vaqtlari(jadval, gaplar):
    """Har yozuv uchun kalit so'z aytilgan gapni topadi: o'sha gap davomida (2,4-4,5 s) ko'rinadi."""
    natija, i0 = [], 0
    for kalit, matn in jadval:
        k = _norm(kalit)
        for i in range(i0, len(gaplar)):
            if k in _norm(gaplar[i]["matn"]):
                b = gaplar[i]["boshi"] + 0.25
                o = max(b + 2.4, min(gaplar[i]["oxiri"], b + 4.5))
                if natija and b < natija[-1][1] + 0.3:      # oldingisi bilan ustma-ust tushmasin
                    natija[-1] = (natija[-1][0], b - 0.3, natija[-1][2])
                natija.append((b, o, matn))
                i0 = i
                break
        else:
            print(f"  Diqqat: ekran yozuvi uchun kalit topilmadi: {kalit!r}")
    return natija


def rakurslarga_bolish(seg, rasm_turi):
    """Uzun sahnani bir nechta rakursga bo'ladi: tomoshabin ko'zi har ~10 s yangilanadi.
    Rasmda kamera detallarga yaqinlashadi; slaydda umumiy va yaqin plan almashadi.
    Oxirgi sahna (yakuniy karta) bo'linmaydi: YouTube yakuniy ekran elementlari uchun turg'un qoladi."""
    natija = []
    for i, s in enumerate(seg):
        dav = s["oxiri"] - s["boshi"]
        if dav <= BOLAK_MAX or i == len(seg) - 1 or rasm_turi[i] == "video":
            natija.append(dict(s, asosiy=True))
            continue
        if rasm_turi[i] != "rasm":
            k = math.ceil(dav / (BOLAK_UZ + 1.5))
            for j in range(k):
                q = dict(s, boshi=s["boshi"] + dav * j / k, oxiri=s["boshi"] + dav * (j + 1) / k, asosiy=(j == 0))
                q["rakurs"] = None if j % 2 == 0 else "slayd_yaqin"
                natija.append(q)
            continue
        k = math.ceil(dav / BOLAK_UZ)
        for j in range(k):
            q = dict(s, boshi=s["boshi"] + dav * j / k, oxiri=s["boshi"] + dav * (j + 1) / k, asosiy=(j == 0))
            q["rakurs"] = None if j == 0 else RAKURSLAR[(i + j) % len(RAKURSLAR)]
            natija.append(q)
    return natija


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


def video_klip(manba, kadrlar, chiqish, tez):
    """Tayyor animatsiyani sahna uzunligiga moslaydi: uzun bo'lsa tezlashtiriladi (oxirgi kadr saqlanadi),
    qisqa bo'lsa oxirgi kadr ushlab turiladi. Kadr 1920x1080 ga to'ldiriladi."""
    dav = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", manba],
                               capture_output=True, text=True, check=True).stdout.strip())
    kerak = kadrlar / FPS
    tezlik = min(1.0, kerak / dav) if dav > 0 else 1.0
    ffmpeg("-i", manba, "-an", "-vf",
           f"setpts=PTS*{tezlik:.6f},fps={FPS},scale=1920:1080:force_original_aspect_ratio=decrease,"
           f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,tpad=stop_mode=clone:stop_duration={kerak + 1:.3f},setsar=1",
           "-frames:v", str(kadrlar), "-c:v", "libx264", "-preset", "ultrafast" if tez else "veryfast",
           "-crf", "14", "-pix_fmt", "yuv420p", chiqish)


def _klip_ish(args):
    if args[1] == "video":
        video_klip(args[0], args[2], args[3], args[4])
    else:
        klip(*args)
    return args[3]


def _srt_yol(yol):
    """subtitles filtri uchun yo'lni ekranlash."""
    return os.path.abspath(yol).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def _audio(a, ovoz, ish, jami_s, vush_vaqtlari, pop_vaqtlari):
    """Yakuniy ovoz yo'lagi: diktor + fon musiqasi (diktor gapirganda pasayadi) + effektlar, -14 LUFS."""
    from . import musiqa as mz
    from ..ovoz import ishlov
    fon = a.musiqa or mz.fon_musiqasi(os.path.join(ish, "fon.wav"), jami_s)
    effekt = mz.effekt_yolagi(os.path.join(ish, "effekt.wav"), jami_s, vush_vaqtlari, pop_vaqtlari,
                              mz.vush(os.path.join(ish, "vush.wav")), mz.pop(os.path.join(ish, "pop.wav")))
    aralash = os.path.join(ish, "aralash.wav")
    ffmpeg("-i", ovoz, "-stream_loop", "-1", "-i", fon, "-i", effekt, "-filter_complex",
           f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={jami_s:.3f},asplit=2[v][k];"
           f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{jami_s:.3f},volume={a.musiqa_db}dB,"
           f"afade=t=in:d=2,afade=t=out:st={jami_s - 3:.3f}:d=3[m];"
           f"[m][k]sidechaincompress=threshold=0.015:ratio=5:attack=20:release=400[md];"
           f"[v][md][2:a]amix=inputs=3:duration=first:normalize=0[o]",
           "-map", "[o]", "-t", f"{jami_s:.3f}", aralash)
    yakuniy = os.path.join(ish, "yakuniy_audio.wav")
    ishlov.balandlik(aralash, yakuniy, lufs=-14.0, tp=-1.5)
    return yakuniy


def yig(a):
    vaqtlar = json.load(open(os.path.join(a.ovoz, "vaqtlar.json"), encoding="utf-8"))
    if isinstance(vaqtlar, list) or "paragraflar" not in vaqtlar:
        sys.exit("vaqtlar.json eski formatda: ovozni tools/ovoz/pipeline.py bilan qayta yarating.")
    ovoz = a.audio or os.path.join(a.ovoz, "ovoz.wav")
    ish = os.path.join(os.path.dirname(os.path.abspath(a.chiqish)), "_ish_video")
    os.makedirs(ish, exist_ok=True)

    asosiy = segmentlar(vaqtlar, a.quyruq)
    jami = round((vaqtlar["davomiylik"] + a.quyruq) * FPS)

    # Har bir asosiy sahna uchun rasm/slayd/karta
    yoq, manbalar, turlar = [], [], []
    for i, s in enumerate(asosiy):
        manba = rasm_top(s["kod"], a.rasmlar)
        oxirgi = i == len(asosiy) - 1
        if manba and manba.lower().endswith(VIDEO_KENG):
            tur = "video"
        elif manba:
            tur = "slayd" if "slayd" in manba.lower() else "rasm"
        elif oxirgi and s["ekran"] and any(w in s["ekran"].lower() for w in ("qr", "logotip", "obuna")):
            manba = kartalar.yakuniy_karta(os.path.join(ish, f"karta_{i:02}.png"), a.kanal, a.telegram, a.keyingi)
            tur = "slayd"
        else:
            manba = kartalar.qoralama_karta(os.path.join(ish, f"karta_{i:02}.png"),
                                            s["kod"], s["sarlavha"], s["ekran"])
            tur = "slayd"
            yoq.append(s["kod"] or f"#{i + 1}")
        s["kadr"] = manba if tur == "video" else kartalar.moslash(manba, os.path.join(ish, f"kadr_{i:02}.png"))
        s["harakat"] = {"slayd": "slayd", "video": "video"}.get(tur, TARTIB[i % len(TARTIB)])
        s["manba"] = os.path.basename(manba)
        manbalar.append(manba)
        turlar.append(tur)

    seg = rakurslarga_bolish(asosiy, turlar)
    T = round(OTISH * FPS)
    h = T // 2
    B = [round(s["boshi"] * FPS) for s in seg] + [jami]
    klip_fayllar, vazifalar = [], []
    for i, s in enumerate(seg):
        oxirgi = i == len(seg) - 1
        harakat = s.get("rakurs") or s["harakat"]
        boshi = max(0, B[i] - h) if i > 0 else 0
        oxiri = min(jami, B[i + 1] + h) if not oxirgi else jami
        chiq = os.path.join(ish, f"klip_{i:02}.mp4")
        print(f"[{i + 1}/{len(seg)}] {s['kod'] or '-':4} {harakat:10} {(oxiri - boshi) / FPS:6.1f}s  {s['manba']}")
        vazifalar.append((s["kadr"], harakat, oxiri - boshi, chiq, a.tez))
        klip_fayllar.append(chiq)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 1)) as ijro:
        for tayyor in ijro.map(_klip_ish, vazifalar):
            print("  klip tayyor:", os.path.basename(tayyor))

    # Ekran yozuvlari (raqamlar va asosiy fikrlar) va ularning vaqti
    yozuvlar = yozuv_vaqtlari(yozuvlar_jadvali(a.skript), vaqtlar.get("gaplar", []))
    # Slaydlarda matn allaqachon bor: yozuvlar faqat rasm va animatsiya sahnalarida chiqadi
    def _turi(t):
        for s_, tur in zip(asosiy, turlar):
            if s_["boshi"] <= t < s_["oxiri"]:
                return tur
        return "slayd"
    yozuvlar = [y for y in yozuvlar if _turi(y[0]) in ("rasm", "video") and _turi(y[1] - 0.05) in ("rasm", "video")]
    yozuv_png = [kartalar.yozuv(m, os.path.join(ish, f"yozuv_{j:02}.png")) for j, (_, _, m) in enumerate(yozuvlar)]

    # Ovoz yo'lagi: sahna almashganda "vush", yozuv chiqqanda "tiq"
    vushlar = [B[i] / FPS for i, s in enumerate(seg) if i > 0 and s["asosiy"]]
    audio = _audio(a, ovoz, ish, jami / FPS, vushlar, [b for b, _, _ in yozuvlar])

    # Video grafi: crossfade zanjiri -> yozuvlar -> subtitr -> boshi/oxiri qorong'ilik
    kirishlar, filtr, oldingi = [], [], "0:v"
    for f in klip_fayllar:
        kirishlar += ["-i", f]
    for i in range(1, len(klip_fayllar)):
        # Yangi sahna: silliq crossfade. Shu sahnaning boshqa rakursi: to'g'ridan-to'g'ri kesish
        # (bir rasmning ikki masshtabi ustma-ust tushsa, matn ikki qavat "arvoh" bo'lib ko'rinadi).
        # xfade'da P o'tish davomida 1 dan 0 ga kamayadi: birinchi yarmida A, ikkinchisida B.
        otish = "transition=fade" if seg[i]["asosiy"] else "transition=custom:expr='if(gt(P,0.5),A,B)'"
        filtr.append(f"[{oldingi}][{i}:v]xfade={otish}:duration={T / FPS:.4f}:"
                     f"offset={(B[i] - h) / FPS:.4f}[x{i}]")
        oldingi = f"x{i}"
    n = len(klip_fayllar)
    for j, ((b, o, _), png) in enumerate(zip(yozuvlar, yozuv_png)):
        kirishlar += ["-loop", "1", "-framerate", str(FPS), "-t", f"{o + 0.1:.3f}", "-i", png]
        idx = n + j
        filtr.append(f"[{idx}:v]format=rgba,fade=t=in:st={b:.3f}:d=0.2:alpha=1,"
                     f"fade=t=out:st={o - 0.25:.3f}:d=0.25:alpha=1[y{j}]")
        x = f"if(lt(t,{b:.3f}+0.25),80-70*pow(1-(t-{b:.3f})/0.25,2),80)"
        filtr.append(f"[{oldingi}][y{j}]overlay=x='{x}':y=70:enable='between(t,{b:.3f},{o:.3f})'[o{j}]")
        oldingi = f"o{j}"
    oxirgi_f = f"fade=t=in:st=0:d=0.5,fade=t=out:st={jami / FPS - 1.0:.3f}:d=1.0"
    if a.subtitr_kuydirish:
        srt = os.path.join(a.ovoz, "subtitr.srt")
        uslub = ("FontName=Inter,FontSize=15,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00141414,"
                 "BackColour=&H80000000,BorderStyle=1,Outline=1.4,Shadow=0.8,MarginV=22")
        oxirgi_f = f"subtitles='{_srt_yol(srt)}':force_style='{uslub}'," + oxirgi_f
    audio_idx = n + len(yozuvlar)
    kodlash = ["-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast" if a.tez else "medium",
               "-crf", "20" if a.tez else "18", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-t", f"{jami / FPS:.3f}", "-movflags", "+faststart"]
    qoshimcha = []
    if a.toza:
        # Subtitrsiz nusxa (Reels/Shorts uchun: vertikal.py subtitrni o'zi yirik qilib qo'yadi).
        # Kliplar bir marta render qilinadi, faqat oxirgi kodlash ikki marta bo'ladi.
        filtr.append(f"[{oldingi}]split[asl][toza0]")
        filtr.append(f"[toza0]fade=t=in:st=0:d=0.5,fade=t=out:st={jami / FPS - 1.0:.3f}:d=1.0,format=yuv420p[vt]")
        oldingi = "asl"
        qoshimcha = ["-map", "[vt]", "-map", f"{audio_idx}:a", *kodlash, a.toza]
    filtr.append(f"[{oldingi}]{oxirgi_f},format=yuv420p[v]")

    ffmpeg(*kirishlar, "-i", audio, "-filter_complex", ";".join(filtr),
           "-map", "[v]", "-map", f"{audio_idx}:a", *kodlash, a.chiqish, *qoshimcha)
    srt = os.path.join(a.ovoz, "subtitr.srt")
    if os.path.exists(srt):
        shutil.copy(srt, os.path.splitext(a.chiqish)[0] + ".srt")
    boblar(asosiy, vaqtlar, os.path.splitext(a.chiqish)[0] + "-boblar.txt")
    if not a.ish_qoldir:
        shutil.rmtree(ish, ignore_errors=True)

    print(f"\nTayyor: {a.chiqish}  ({jami / FPS:.1f} s, {len(seg)} kadr, {len(yozuvlar)} ekran yozuvi)")
    if yoq:
        print("Diqqat, rasmi yo'q (QORALAMA karta qo'yildi): " + ", ".join(yoq))
        print("Rasmlarni " + a.rasmlar[0] + " ga V1.png, V2.png... nomi bilan qo'ying va qayta ishga tushiring.")


def boblar(asosiy, vaqtlar, yol):
    """YouTube boblari (chapters): har bo'lim boshi. Tavsifga qo'yiladi; birinchisi 0:00 bo'lishi shart."""
    qatorlar, oldingi = [], None
    for p in vaqtlar["paragraflar"]:
        if p["sarlavha"] != oldingi:
            t = 0 if not qatorlar else int(p["boshi"])
            qatorlar.append(f"{t // 60}:{t % 60:02} {p['sarlavha']}")
            oldingi = p["sarlavha"]
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(qatorlar) + "\n")


def main():
    p = argparse.ArgumentParser(description="Ovoz va rasmlardan video yig'ish")
    p.add_argument("--ovoz", required=True, help="pipeline chiqish papkasi (ovoz.wav, vaqtlar.json, subtitr.srt)")
    p.add_argument("--rasmlar", nargs="+", default=[], help="rasm va slayd papkalari (V1.png, V6-taxmin.png...)")
    p.add_argument("--chiqish", required=True, help="natija: .mp4")
    p.add_argument("--audio", help="boshqa diktor ovozi fayli (standart: OVOZ/ovoz.wav)")
    p.add_argument("--skript", help="skript fayli: '## Ekran yozuvlari' jadvali shu yerdan olinadi")
    p.add_argument("--musiqa", help="o'z fon musiqangiz (standart: avtomatik sintez qilinadi)")
    p.add_argument("--musiqa-db", type=float, default=-9.0, help="fon musiqasi balandligi (standart -9 dB)")
    p.add_argument("--quyruq", type=float, default=4.0, help="ovozdan keyingi yakuniy ekran soniyalari")
    p.add_argument("--toza", help="qo'shimcha: kuydirilgan subtitrsiz nusxa yo'li (Reels/Shorts uchun)")
    p.add_argument("--subtitr-kuydirish", action="store_true", help="subtitrni kadrga yozish")
    p.add_argument("--tez", action="store_true", help="tez qoralama render")
    p.add_argument("--kanal", help="yakuniy kadrda kanal nomi")
    p.add_argument("--telegram", help="yakuniy kadr uchun @kanal yoki t.me havolasi (QR kod chiziladi)")
    p.add_argument("--keyingi", help="yakuniy kadrda: keyingi video mavzusi")
    p.add_argument("--ish-qoldir", action="store_true", help="oraliq fayllarni o'chirmaslik")
    yig(p.parse_args())


if __name__ == "__main__":
    main()
