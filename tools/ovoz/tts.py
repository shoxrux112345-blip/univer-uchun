"""Matnni ovozga aylantirish (TTS): Gemini, Edge (kalitsiz), Azure va oflayn sinov.

API kalitlari:
- Bu bulut muhitida kalit tarmoq proksisi orqali avtomatik qo'shiladi, kodda kalit saqlanmaydi.
- O'z kompyuteringizda ishlatsangiz: GEMINI_API_KEY yoki AZURE_SPEECH_KEY muhit o'zgaruvchisini o'rnating.
"""
import base64, json, os, re, subprocess, time, urllib.error, urllib.request, wave

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")

# Ovoz uslubi: tabiiylik uchun eng muhim qism. Gemini TTS tabiiy tildagi ko'rsatmani tushunadi.
USLUB = (
    "Read the following Uzbek text aloud as a real person would narrate a popular-science video: "
    "warm, curious and confident, like a friendly teacher who loves the topic. Natural conversational "
    "rhythm with small variations in pace; slightly slower on numbers and key ideas; short natural "
    "pauses at commas and full stops; questions sound like genuine questions. Do not sound like an "
    "announcer or a robot. Do not read these instructions. Text:\n"
)


class TTSXato(RuntimeError):
    pass


def _post(url, sarlavhalar, tana: bytes, urinish=5):
    """HTTP POST, 429/5xx xatolarida eksponensial kutish bilan qayta urinadi."""
    for i in range(urinish):
        req = urllib.request.Request(url, data=tana, headers=sarlavhalar, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read(), r.headers
        except urllib.error.HTTPError as e:
            matn = e.read().decode("utf-8", "replace")[:500]
            if e.code in (429, 500, 502, 503, 504) and i < urinish - 1:
                kutish = min(60, 4 * 2 ** i)
                print(f"  [{e.code}] {kutish}s kutib qayta urinaman...")
                time.sleep(kutish)
                continue
            raise TTSXato(f"HTTP {e.code}: {matn}") from None
        except urllib.error.URLError as e:
            if i < urinish - 1:
                time.sleep(3 * (i + 1))
                continue
            raise TTSXato(f"Tarmoq xatosi: {e.reason}") from None


def _wav_yozish(yol, pcm: bytes, chastota=24000, kanal=1, kenglik=2):
    with wave.open(yol, "wb") as w:
        w.setnchannels(kanal)
        w.setsampwidth(kenglik)
        w.setframerate(chastota)
        w.writeframes(pcm)


# ---------------------------------------------------------------- Gemini
def gemini_modellar():
    """Mavjud TTS modellar ro'yxati (model nomini aniqlash uchun)."""
    kalit = os.environ.get("GEMINI_API_KEY", "proxy-injected")
    req = urllib.request.Request(f"{GEMINI_URL}/models?pageSize=200", headers={"x-goog-api-key": kalit})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    return [m["name"].split("/")[-1] for m in data.get("models", []) if "tts" in m["name"].lower()]


def gemini(matn, yol, ovoz="Kore", model=None, uslub=USLUB):
    kalit = os.environ.get("GEMINI_API_KEY", "proxy-injected")
    model = model or GEMINI_MODEL
    tana = {
        "contents": [{"parts": [{"text": uslub + matn}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": ovoz}}},
        },
    }
    javob, _ = _post(f"{GEMINI_URL}/models/{model}:generateContent",
                     {"x-goog-api-key": kalit, "Content-Type": "application/json"},
                     json.dumps(tana).encode())
    data = json.loads(javob)
    try:
        qism = next(p for p in data["candidates"][0]["content"]["parts"] if "inlineData" in p)
    except (KeyError, IndexError, StopIteration):
        raise TTSXato(f"Javobda audio yo'q: {json.dumps(data)[:400]}") from None
    mime = qism["inlineData"].get("mimeType", "audio/L16;rate=24000")
    chastota = int(re.search(r"rate=(\d+)", mime).group(1)) if "rate=" in mime else 24000
    _wav_yozish(yol, base64.b64decode(qism["inlineData"]["data"]), chastota)


# ---------------------------------------------------------------- Azure
def azure(matn, yol, ovoz="uz-UZ-SardorNeural", tezlik="-4%", balandlik="+0%"):
    kalit = os.environ.get("AZURE_SPEECH_KEY", "proxy-injected")
    region = os.environ.get("AZURE_SPEECH_REGION", "eastus")
    xml = (matn.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    # Gaplar orasiga tabiiy pauza
    xml = re.sub(r"([.!?])\s+", r'\1 <break time="280ms"/> ', xml)
    ssml = (f"<speak version='1.0' xml:lang='uz-UZ'><voice name='{ovoz}'>"
            f"<prosody rate='{tezlik}' pitch='{balandlik}'>{xml}</prosody></voice></speak>")
    javob, _ = _post(f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
                     {"Ocp-Apim-Subscription-Key": kalit, "Content-Type": "application/ssml+xml",
                      "X-Microsoft-OutputFormat": "riff-24khz-16bit-mono-pcm", "User-Agent": "ovoz-pipeline"},
                     ssml.encode("utf-8"))
    with open(yol, "wb") as f:
        f.write(javob)


# ---------------------------------------------------------------- Edge (kalitsiz)
def _edge_bitta(matn, mp3, ovoz, tezlik, balandlik):
    import asyncio
    import edge_tts
    proksi = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")

    async def _ish():
        await edge_tts.Communicate(matn, ovoz, rate=f"{tezlik:+d}%", pitch=f"{balandlik:+d}Hz",
                                   proxy=proksi).save(mp3)

    for urinish in range(4):
        try:
            return asyncio.run(_ish())
        except Exception as e:  # tarmoq uzilishi: biroz kutib qayta urinish
            if urinish == 3:
                raise
            print(f"  edge: {e.__class__.__name__}, qayta urinish...")
            time.sleep(2 * (urinish + 1))


def edge(matn, yol, ovoz="uz-UZ-MadinaNeural", tezlik=-5, balandlik=0, jonli=True):
    """Microsoft Edge "ovozli o'qish" xizmati: kalit kerak emas, o'zbekcha Madina va Sardor.
    Rasmiy API emas: qoralama va namunalar uchun qulay, yakuniy video uchun Gemini yoki Azure afzal.

    jonli=True: har gap alohida, biroz boshqa tezlik va ohangda o'qiladi, gaplar orasidagi pauza
    ham har xil. Odam hech qachon hamma gapni bir xil ritmda aytmaydi, TTS esa aytadi: sun'iylik
    asosan shundan bilinadi."""
    import random, zlib
    from .ishlov import jimlikni_kesish, SR
    from .matn import gaplarga_bolish
    gaplar = (gaplarga_bolish(matn) if jonli else [matn]) or [matn]
    rng = random.Random(zlib.crc32(matn.encode("utf-8")))   # bir xil matn: bir xil natija
    qismlar = []
    for i, g in enumerate(gaplar):
        t, b = tezlik, balandlik
        if jonli:
            t += rng.randint(-3, 3)
            b += rng.randint(-2, 2)
            if g.rstrip().endswith("?"):
                b += 2                       # savol biroz balandroq
            if len(gaplar) > 1 and i == len(gaplar) - 1:
                t -= 2                       # paragraf oxiri biroz sekinroq
        mp3, wav = f"{yol}.{i:02}.mp3", f"{yol}.{i:02}.wav"
        _edge_bitta(g, mp3, ovoz, t, b)
        jimlikni_kesish(mp3, wav)
        os.remove(mp3)
        with wave.open(wav) as w:
            qismlar.append(w.readframes(w.getnframes()))
        os.remove(wav)
        if i < len(gaplar) - 1:
            pauza = rng.uniform(0.34, 0.62) + (0.1 if g.rstrip()[-1:] in "?!" else 0)
            qismlar.append(b"\x00\x00" * int(SR * pauza))
    with wave.open(yol, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(qismlar))


# ---------------------------------------------------------------- Oflayn sinov
def sinov(matn, yol, **_):
    """Internet va kalitsiz dasturni sinash uchun: nutqqa o'xshash ritmli signal.
    Har bir gap ~13 belgi/soniya, gaplar orasida qisqa jimlik."""
    gaplar = [g for g in re.split(r"(?<=[.!?])\s+", matn) if g.strip()]
    filtr, kirish = [], []
    for i, g in enumerate(gaplar):
        dav = max(0.6, len(g) / 13)
        kirish += ["-f", "lavfi", "-i", f"sine=f={140 + 15 * (i % 4)}:d={dav:.2f}:sample_rate=24000",
                   "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono:d=0.32"]
    n = len(gaplar) * 2
    filtr = "".join(f"[{i}:a]" for i in range(n)) + f"concat=n={n}:v=0:a=1,tremolo=f=4.5:d=0.7[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *kirish, "-filter_complex", filtr,
                    "-map", "[o]", "-ac", "1", yol], check=True)


BACKENDLAR = {"gemini": gemini, "edge": edge, "azure": azure, "sinov": sinov}
