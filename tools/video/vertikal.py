"""Uzun 16:9 videodan vertikal (9:16) Reels / Shorts yasash.

Kadr tuzilishi (1080x1920):
  yuqorida  savol-sarlavha (ilgak), oxirgi soniyalarda chaqiruv (CTA) bilan almashadi
  o'rtada   16:9 video, orqasida xira va qorong'ilashtirilgan shu video
  pastda    yirik subtitr: 2-4 so'zdan, raqamlar sariq rangda (Reels uslubi)
Pastki ~400 px va yuqori ~230 px bo'sh: Instagram va YouTube tugmalari shu yerda turadi.

Bir nechta qismni ulash mumkin (masalan, kirishdagi savol + javob bo'limi):
  python3 -m tools.video.vertikal --video toza.mp4 --vaqtlar assets/01/ovoz-gemini/vaqtlar.json \
      --qism 0:10.86:10.58 --qism 206.55:247.15 \
      --sarlavha "ChatGPT nega|o‘zbekchada|xato qiladi?" --urgu xato \
      --cta "To‘liq video|profildagi havolada" --chiqish assets/01/reel.mp4 --muqova assets/01/reel-muqova.jpg

--qism BOSHI:OXIRI[:MUZLAT]: MUZLAT berilsa, video shu soniyada to'xtab turadi, ovoz esa OXIRI gacha
davom etadi (sahna almashish o'tishi kadrga tushib qolmasligi uchun).
Video kuydirilgan subtitrsiz bo'lishi kerak (montaj.py --subtitr-kuydirish siz).
"""
import argparse
import json
import os
import re
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
F = "/usr/share/fonts/opentype/inter/"
SARIQ, OQ, NAVY2 = (255, 200, 61), (255, 255, 255), (6, 16, 34)
VIDEO_Y = 660                      # 16:9 video (1080x608) yuqori cheti
SUBTITR_Y = 1318                   # subtitr yuqori cheti (video ostida)
SARLAVHA_Y = 250                   # sarlavha bloki yuqori cheti
CTA_S = 3.5                        # oxirgi necha soniyada sarlavha o'rniga CTA chiqadi
BOLAK_MAX = 24                     # subtitr bo'lagi: ko'pi bilan shuncha belgi


def font(nom, o):
    return ImageFont.truetype(F + nom, o)


def chiroyli(t):
    """Oddiy apostrofni o'zbek harflariga: o'/g' -> o‘/g‘, qolganlari (tutuq belgisi) -> ’."""
    t = re.sub(r"([oOgG])'", lambda m: m.group(1) + "‘", t)
    return t.replace("'", "’")


def matn_bloki(qatorlar, urgu, yol, olcham=96):
    """Bir necha qatorli markazlangan sarlavha (shaffof PNG). urgu so'zi sariq."""
    f = font("Inter-Black.otf", olcham)
    qadam = round(olcham * 1.16)
    img = Image.new("RGBA", (W, qadam * len(qatorlar) + 60), (0, 0, 0, 0))
    soya = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds, d = ImageDraw.Draw(soya), ImageDraw.Draw(img)
    for i, q in enumerate(qatorlar):
        y = 20 + i * qadam
        sozlar = q.split(" ")
        kenglik = d.textlength(q, font=f)
        x = (W - kenglik) / 2
        for j, s in enumerate(sozlar):
            s_ = s + (" " if j < len(sozlar) - 1 else "")
            rang = SARIQ if urgu and urgu.lower() in s.lower() else OQ
            ds.text((x + 4, y + 7), s_, font=f, fill=(0, 0, 0, 210))
            d.text((x, y), s_, font=f, fill=rang)
            x += d.textlength(s_, font=f)
    natija = Image.alpha_composite(soya.filter(ImageFilter.GaussianBlur(9)), img)
    natija.save(yol)
    return yol


def bolaklar(matn, boshi, oxiri):
    """Gapni 2-4 so'zli bo'laklarga bo'ladi, vaqtni belgilar soniga (vergulda pauza bilan) taqsimlaydi."""
    sozlar, guruh, joriy = matn.split(), [], []
    for s in sozlar:
        if joriy and len(" ".join(joriy + [s])) > BOLAK_MAX:
            guruh.append(joriy)
            joriy = []
        joriy.append(s)
        if s[-1] in ",:;" and len(" ".join(joriy)) >= 8:
            guruh.append(joriy)
            joriy = []
    if joriy:
        guruh.append(joriy)
    vazn = [len(" ".join(g)) + (6 if g[-1][-1] in ",:;" else 0) for g in guruh]
    jami, t, natija = sum(vazn), boshi, []
    for g, v in zip(guruh, vazn):
        dav = (oxiri - boshi) * v / jami
        natija.append((t, t + dav, " ".join(g)))
        t += dav
    return natija


def _ass_vaqt(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02}:{t % 60:05.2f}"


def ass_yoz(gaplar, qismlar, yol):
    sarlavha = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Reel,Inter Black,76,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,-1,0,0,0,100,100,0,0,1,6,3,8,70,70,{SUBTITR_Y},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    qatorlar, ofset = [], 0.0
    for q in qismlar:
        for g in gaplar:
            if g["oxiri"] <= q["boshi"] + 0.05 or g["boshi"] >= q["oxiri"] - 0.05:
                continue
            for b, o, m in bolaklar(chiroyli(g["matn"]), g["boshi"], g["oxiri"]):
                b, o = max(b, q["boshi"]), min(o, q["oxiri"])
                if o - b < 0.08:
                    continue
                m = " ".join("{\\c&H3DC8FF&}" + s + "{\\c&HFFFFFF&}" if re.search(r"\d", s) else s
                             for s in m.split())
                pop = "{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}"
                qatorlar.append(f"Dialogue: 0,{_ass_vaqt(b - q['boshi'] + ofset)},"
                                f"{_ass_vaqt(o - q['boshi'] + ofset)},Reel,,0,0,0,,{pop}{m}")
        ofset += q["oxiri"] - q["boshi"]
    with open(yol, "w", encoding="utf-8") as f:
        f.write(sarlavha + "\n".join(qatorlar) + "\n")
    return yol


def muqova(rasm, qatorlar, urgu, yol, stiker=None, markaz=0.5, matn_y=1390):
    """Reels muqovasi 1080x1920. Profil to'rida markaziy 3:4 qismi (y 240..1680) ko'rinadi: matn shu yerda.
    markaz: rasmning qaysi qismi (0 chap .. 1 o'ng) kadr markaziga tushadi; matn_y: matn bloki markazi."""
    im = Image.open(rasm).convert("RGB")
    k = H / im.height
    im = im.resize((round(im.width * k), H), Image.LANCZOS)
    x0 = min(max(0, round(im.width * markaz) - W // 2), im.width - W)
    img = im.crop((x0, 0, x0 + W, H)).convert("RGBA")
    q = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(q)
    for y in range(H):
        a = int(230 * max(0.0, 1 - abs(y - matn_y) / 560) ** 0.8)   # matn atrofida qorong'ilik
        d.line([(0, y), (W, y)], fill=NAVY2 + (a,))
    img = Image.alpha_composite(img, q)
    blok = Image.open(matn_bloki(qatorlar, urgu, yol + ".blok.png", olcham=112))
    img.alpha_composite(blok, (0, matn_y - blok.height // 2))
    if stiker:
        st = Image.new("RGBA", (420, 130), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([0, 0, 419, 129], radius=24, fill=(227, 38, 54))
        sd.text((210, 65), stiker, font=font("Inter-Black.otf", 56), fill=OQ, anchor="mm")
        st = st.rotate(-5, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(st, ((W - st.width) // 2, matn_y - blok.height // 2 - st.height + 10))
    os.remove(yol + ".blok.png")
    img.convert("RGB").save(yol, quality=93)
    return yol


def yig(a):
    ish = tempfile.mkdtemp(prefix="vertikal_")
    vaqtlar = json.load(open(a.vaqtlar, encoding="utf-8"))
    qismlar = []
    for q in a.qism:
        p = [float(x) for x in q.split(":")]
        qismlar.append({"boshi": p[0], "oxiri": p[1], "muzlat": p[2] if len(p) > 2 else None})
    T = sum(q["oxiri"] - q["boshi"] for q in qismlar)

    sarlavha_png = matn_bloki(a.sarlavha.split("|"), a.urgu, os.path.join(ish, "sarlavha.png"))
    cta_png = matn_bloki(a.cta.split("|"), None, os.path.join(ish, "cta.png"), olcham=84) if a.cta else None
    ass = ass_yoz(vaqtlar["gaplar"], qismlar, os.path.join(ish, "subtitr.ass"))

    kirish, filtr = [], []
    for i, q in enumerate(qismlar):
        kirish += ["-ss", f"{q['boshi']:.3f}", "-t", f"{q['oxiri'] - q['boshi']:.3f}", "-i", a.video]
        dav = q["oxiri"] - q["boshi"]
        v = f"[{i}:v]fps={FPS},setpts=PTS-STARTPTS"
        if q["muzlat"]:
            v += f",trim=0:{q['muzlat'] - q['boshi']:.3f},tpad=stop_mode=clone:stop_duration={q['oxiri'] - q['muzlat']:.3f}"
        filtr.append(v + f",trim=0:{dav:.3f},setsar=1[v{i}]")
        # Kesish joyida keskin "chiq" bo'lmasin: juda qisqa fade
        filtr.append(f"[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st={dav - 0.12:.3f}:d=0.12[a{i}]")
    n = len(qismlar)
    filtr.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    k = len(kirish) // 6
    kirish += ["-loop", "1", "-i", sarlavha_png]
    filtr += [
        "[vc]split[fon][old]",
        f"[fon]scale=-2:{H},crop={W}:{H},scale=270:480,gblur=sigma=10,scale={W}:{H},"
        "eq=brightness=-0.16:saturation=0.75[fonx]",
        f"[old]scale={W}:-2[oldx]",
        f"[fonx][oldx]overlay=0:{VIDEO_Y}[v1]",
        f"[{k}:v]format=rgba,fade=t=out:st={T - CTA_S:.3f}:d=0.25:alpha=1[sar]",
        f"[v1][sar]overlay=0:{SARLAVHA_Y}:shortest=1[v2]",
    ]
    oxirgi = "v2"
    if cta_png:
        kirish += ["-loop", "1", "-i", cta_png]
        filtr += [f"[{k + 1}:v]format=rgba,fade=t=in:st={T - CTA_S + 0.15:.3f}:d=0.3:alpha=1[cta]",
                  f"[v2][cta]overlay=0:{SARLAVHA_Y + 20}:shortest=1[v3]"]
        oxirgi = "v3"
    fontlar = F.rstrip("/")
    filtr.append(f"[{oxirgi}]subtitles='{ass}':fontsdir='{fontlar}',format=yuv420p[vo]")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *kirish,
           "-filter_complex", ";".join(filtr), "-map", "[vo]", "-map", "[ac]", "-t", f"{T:.3f}",
           "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", a.chiqish]
    subprocess.run(cmd, check=True)
    print(f"Tayyor: {a.chiqish}  ({T:.1f} s, {W}x{H})")
    if a.muqova:
        muqova(a.muqova_rasm, a.muqova_matn.split("|") if a.muqova_matn else a.sarlavha.split("|"),
               a.urgu, a.muqova, a.stiker, a.muqova_markaz)
        print("Muqova:", a.muqova)


def main():
    p = argparse.ArgumentParser(description="16:9 videodan vertikal Reels/Shorts")
    p.add_argument("--video", required=True, help="kuydirilgan subtitrsiz 16:9 video")
    p.add_argument("--vaqtlar", required=True, help="ovoz pipeline'ining vaqtlar.json fayli")
    p.add_argument("--qism", action="append", required=True, help="BOSHI:OXIRI[:MUZLAT] soniyada")
    p.add_argument("--sarlavha", required=True, help="qatorlar | bilan ajratiladi")
    p.add_argument("--urgu", help="sarlavhadagi sariq so'z")
    p.add_argument("--cta", help="oxirgi soniyalardagi chaqiruv, qatorlar | bilan")
    p.add_argument("--chiqish", required=True)
    p.add_argument("--muqova", help="muqova JPG yo'li (ixtiyoriy)")
    p.add_argument("--muqova-rasm", help="muqova foni uchun rasm")
    p.add_argument("--muqova-matn", help="muqova matni, qatorlar | bilan (sukut: sarlavha)")
    p.add_argument("--stiker", help="muqovadagi qizil stiker matni")
    p.add_argument("--muqova-markaz", type=float, default=0.5, help="muqova rasmining gorizontal markazi, 0..1")
    yig(p.parse_args())


if __name__ == "__main__":
    main()
