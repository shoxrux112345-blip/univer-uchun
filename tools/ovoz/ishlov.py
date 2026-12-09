"""Ovozga studiyadagidek ishlov berish (ffmpeg).

Tabiiylik uchun:
1. Har bir bo'lakning boshi va oxiridagi ortiqcha jimlik kesiladi.
2. Paragraf va bo'limlar orasiga tirik odamdagidek turli uzunlikdagi pauzalar qo'yiladi.
3. Jimlik "o'lik" bo'lmasligi uchun juda past xona shovqini (room tone) qo'shiladi.
4. Mastering: EQ (loyqalikni olib tashlash, aniqlik qo'shish), de-esser ("s" tovushini yumshatish),
   yengil kompressor, YouTube standarti bo'yicha -14 LUFS ovoz balandligi.
5. Fon musiqasi bo'lsa: gapirganda o'zi pasayadi (sidechain ducking).
"""
import json, os, random, re, subprocess

SR = 48000


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def davomiylik(yol) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", yol], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def jimlikni_kesish(kirish, chiqish, chegara_db=-45):
    """Boshi va oxiridagi jimlikni kesadi, 48 kHz mono qiladi, 40 ms yumshoq kirish/chiqish."""
    sk = f"silenceremove=start_periods=1:start_threshold={chegara_db}dB:start_silence=0.04"
    ffmpeg("-i", kirish, "-af", f"{sk},areverse,{sk},areverse,"
           "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse",
           "-ar", str(SR), "-ac", "1", chiqish)


def jimliklar(yol, chegara_db=-38, min_dav=0.16):
    """Bo'lak ichidagi pauzalar (gap chegaralari uchun): [(boshi, oxiri), ...]"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", yol, "-af",
                        f"silencedetect=noise={chegara_db}dB:d={min_dav}", "-f", "null", "-"],
                       capture_output=True, text=True)
    boshlar = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    oxirlar = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(boshlar, oxirlar))


def pauza(dav, yol):
    """Xona shovqinli pauza (-62 dB pushti shovqin): raqamli "o'lik" jimlikdan tabiiyroq."""
    ffmpeg("-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.0008:r={SR}:d={dav:.3f}",
           "-ac", "1", yol)


def tabiiy_pauza(tur: str, rng: random.Random) -> float:
    """Tirik odam nutqidagi kabi har safar biroz farq qiladigan pauzalar (soniya)."""
    asos = {"paragraf": 0.62, "bolim": 1.05, "boshlanish": 0.35, "tugash": 0.8}[tur]
    return round(asos + rng.uniform(-0.08, 0.12), 3)


def ulash(fayllar, chiqish):
    ro_yxat = chiqish + ".txt"
    with open(ro_yxat, "w") as f:
        for y in fayllar:
            f.write(f"file '{os.path.abspath(y)}'\n")   # concat yo'lni ro'yxat papkasiga nisbatan o'qiydi
    ffmpeg("-f", "concat", "-safe", "0", "-i", ro_yxat, "-c:a", "pcm_s16le", "-ar", str(SR), chiqish)


MASTER_ZANJIR = ",".join([
    "highpass=f=75",                                   # past shovqin va g'uvillashni olib tashlash
    "equalizer=f=220:t=q:w=1.1:g=-2",                  # "loyqa" past-o'rta chastotalar
    "equalizer=f=3200:t=q:w=1.2:g=2.2",               # nutq aniqligi (presence)
    "equalizer=f=11000:t=h:w=0.7:g=1.2",              # yengil "havo"
    "deesser=i=0.35:m=0.5:f=0.5:s=o",                  # o'tkir "s/sh" tovushlarini yumshatish
    "acompressor=threshold=-21dB:ratio=2.6:attack=8:release=160:makeup=2:knee=4",
])


# Siqilgan (MP3) neyron TTS uchun: "metall" va raqamli tiniqlikni yumshatadi, iliqlik va juda kichik
# xona akustikasini qo'shadi. Edge ovozlari uchun sukut bo'yicha shu ishlatiladi.
ILIQ_ZANJIR = ",".join([
    "highpass=f=70",
    "lowpass=f=11500",                                 # past bitreytli MP3 ning "shitirlash" artefaktlari
    "equalizer=f=170:t=q:w=1.0:g=1.8",                 # iliqlik: ovoz "tanasi"
    "equalizer=f=2700:t=q:w=1.4:g=-1.6",               # "metall", qattiq o'rta chastotalar
    "equalizer=f=6000:t=q:w=1.5:g=-1.2",               # raqamli o'tkirlik
    "deesser=i=0.3:m=0.5:f=0.5:s=o",
    "acompressor=threshold=-22dB:ratio=2.2:attack=12:release=200:makeup=2:knee=6",
    "aecho=1.0:0.9:13|23|37:0.05|0.035|0.02",          # juda kichik xona: "vakuumdagi" quruqlikni yo'qotadi
])
ZANJIRLAR = {"standart": MASTER_ZANJIR, "iliq": ILIQ_ZANJIR}


def mastering(kirish, chiqish, lufs=-14.0, tp=-1.5, zanjir="standart"):
    """Ikki bosqichli loudnorm: avval o'lchaydi, keyin aniq -14 LUFS ga keltiradi."""
    MASTER_ZANJIR = ZANJIRLAR.get(zanjir, zanjir)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", kirish, "-af",
                        f"{MASTER_ZANJIR},loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True, check=True)
    olchov = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    ln = (f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={olchov['input_i']}:"
          f"measured_TP={olchov['input_tp']}:measured_LRA={olchov['input_lra']}:"
          f"measured_thresh={olchov['input_thresh']}:offset={olchov['target_offset']}:linear=true")
    ffmpeg("-i", kirish, "-af", f"{MASTER_ZANJIR},{ln}", "-ar", str(SR), "-ac", "1", chiqish)


def balandlik(kirish, chiqish, lufs=-14.0, tp=-1.5, kanal=2):
    """Tayyor aralashmani (ovoz+musiqa+effekt) ikki bosqichda aniq LUFS ga keltiradi, tembrga tegmaydi."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", kirish, "-af",
                        f"loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, check=True)
    o = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    ffmpeg("-i", kirish, "-af",
           f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={o['input_i']}:measured_TP={o['input_tp']}:"
           f"measured_LRA={o['input_lra']}:measured_thresh={o['input_thresh']}:offset={o['target_offset']}:linear=true",
           "-ar", str(SR), "-ac", str(kanal), chiqish)


def musiqa_bilan(ovoz, musiqa, chiqish, musiqa_db=-20, lufs=-14.0):
    """Fon musiqasi: ovoz bo'lganda 8-10 dB pasayadi, oxirida sekin so'nadi."""
    d = davomiylik(ovoz)
    ffmpeg("-i", ovoz, "-stream_loop", "-1", "-i", musiqa, "-filter_complex",
           f"[1:a]aformat=sample_rates={SR}:channel_layouts=mono,volume={musiqa_db}dB,"
           f"atrim=0:{d + 1.5:.2f},afade=t=in:d=1.5,afade=t=out:st={d - 1:.2f}:d=2.5[m];"
           f"[0:a]asplit=2[v][k];"
           f"[m][k]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[md];"
           f"[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I={lufs}:TP=-1.5:LRA=11[o]",
           "-map", "[o]", "-ar", str(SR), chiqish)


def olchash(yol) -> dict:
    """Yakuniy fayl ko'rsatkichlari: LUFS, true peak, davomiylik."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", yol, "-af", "loudnorm=print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True, check=True)
    o = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    return {"LUFS": float(o["input_i"]), "true_peak_dB": float(o["input_tp"]),
            "davomiylik_s": round(davomiylik(yol), 2)}
