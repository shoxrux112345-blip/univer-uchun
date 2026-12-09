"""Fon musiqasi va ovoz effektlarini sintez qilish (litsenziya muammosi yo'q: hammasi shu yerda yaratiladi).

- fon_musiqasi: yumshoq ambient (Am-F-C-G), sekin pad, past bass, yengil arpejio. Ilmiy-ommabop
  video uchun "qiziquvchan, optimistik" kayfiyat. Ovoz ostida juda past chalinadi.
- vush: sahna almashganda yengil shamol ovozi (0,7 s), chapdan o'ngga.
- pop: ekran yozuvi chiqqanda yumshoq "tiq" (0,15 s).

Boshqa musiqa ishlatmoqchi bo'lsangiz (masalan, YouTube Audio Library'dan): montaj.py --musiqa FAYL.
"""
import os
import subprocess
import tempfile
import wave

import numpy as np

SR = 48000


def _yoz(yol, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    with wave.open(yol, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def _nota(f, dav, atak=1.2, sona=1.6, garmonika=(1.0, 0.28, 0.1, 0.04), detune=0.0015):
    t = np.arange(int(dav * SR)) / SR
    chap = sum(a * np.sin(2 * np.pi * f * (k + 1) * (1 - detune) * t) for k, a in enumerate(garmonika))
    ong = sum(a * np.sin(2 * np.pi * f * (k + 1) * (1 + detune) * t + 0.7) for k, a in enumerate(garmonika))
    env = np.minimum(1, t / atak) * np.minimum(1, np.maximum(0, (dav - t) / sona))
    return np.stack([chap * env, ong * env], axis=1)


def fon_musiqasi(yol, davomiylik, bpm=84, urug=3):
    rng = np.random.default_rng(urug)
    zarb = 60 / bpm
    akkord_dav = zarb * 8                                    # har akkord 2 takt
    akkordlar = [  # (bass, pad notalari, arpejio notalari)
        (110.00, (220.00, 261.63, 329.63), (440.00, 523.25, 659.25, 523.25)),   # Am
        (87.31, (174.61, 220.00, 261.63), (349.23, 440.00, 523.25, 440.00)),    # F
        (130.81, (196.00, 261.63, 329.63), (392.00, 523.25, 659.25, 523.25)),   # C
        (98.00, (196.00, 246.94, 293.66), (392.00, 493.88, 587.33, 493.88)),    # G
    ]
    n = int((davomiylik + 2) * SR)
    mix = np.zeros((n, 2))
    i, t0 = 0, 0.0
    while t0 < davomiylik + 1:
        bass, pad, arp = akkordlar[i % 4]
        boshi = int(t0 * SR)
        dav = akkord_dav + 1.6                               # keyingi akkord bilan biroz ustma-ust
        qism = sum(_nota(f, dav) for f in pad) * 0.16
        qism += _nota(bass, dav, atak=0.4, sona=1.2, garmonika=(1.0, 0.15)) * 0.22
        # Arpejio: 2-bo'limdan boshlab, har 4 akkorddan 3 tasida (takrorlanish zeriktirmasin)
        if i >= 2 and (i // 4) % 4 != 3:
            for k in range(16):
                f = arp[k % 4] * (2 if k % 8 == 7 else 1)
                p = _nota(f, 0.9, atak=0.005, sona=0.85, garmonika=(1.0, 0.2), detune=0.0008)
                p *= np.exp(-np.arange(len(p)) / SR / 0.32)[:, None] * 0.07
                pan = 0.5 + 0.35 * np.sin(k * 0.9)
                p[:, 0] *= 1 - pan * 0.6
                p[:, 1] *= 0.4 + pan * 0.6
                s = boshi + int(k * zarb / 2 * SR)
                if s >= n:
                    break
                e = min(n, s + len(p))
                mix[s:e] += p[:e - s]
        if boshi < n:
            e = min(n, boshi + len(qism))
            mix[boshi:e] += qism[:e - boshi]
        i += 1
        t0 += akkord_dav
    # Juda yengil "shaker" harakat: yuqori chastotali shovqin, sakkizlik ulushlarda
    for k in range(int(davomiylik / (zarb / 2))):
        if k % 2 == 1 and k > 16:
            s = int(k * zarb / 2 * SR)
            L = int(0.06 * SR)
            if s + L < n:
                z = rng.standard_normal(L)
                z = np.diff(z, prepend=0) * np.exp(-np.arange(L) / (0.015 * SR)) * 0.012
                mix[s:s + L] += np.stack([z * 0.8, z], axis=1)
    mix = mix[: int(davomiylik * SR)]
    t = np.arange(len(mix)) / SR
    mix *= (np.minimum(1, t / 3) * np.minimum(1, np.maximum(0, (davomiylik - t) / 4)))[:, None]
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 0.7
    # Xona (reverb): ffmpeg afir sun'iy impuls bilan
    with tempfile.TemporaryDirectory() as tmp:
        quruq, ir = os.path.join(tmp, "q.wav"), os.path.join(tmp, "ir.wav")
        _yoz(quruq, mix)
        L = int(2.4 * SR)
        k = np.arange(L) / SR
        imp = rng.standard_normal((L, 2)) * np.exp(-k / 0.55)[:, None] * 0.25
        imp[0] = [1, 1]
        _yoz(ir, imp / np.max(np.abs(imp)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", quruq, "-i", ir, "-filter_complex",
                        "[0:a]asplit[d][w0];[w0][1:a]afir=dry=10:wet=10:gtype=peak[w];"
                        "[d][w]amix=inputs=2:weights='1 0.35':normalize=0,"
                        "highpass=f=60,lowpass=f=9000,loudnorm=I=-20:TP=-2", "-ar", str(SR), yol], check=True)
    return yol


def vush(yol, dav=0.7, urug=1):
    rng = np.random.default_rng(urug)
    n = int(dav * SR)
    t = np.arange(n) / n
    z = rng.standard_normal(n)
    # Vaqt bo'yicha o'zgaruvchan bir qutbli past chastota filtri: kesish chastotasi ko'tariladi
    kesish = 300 + 3500 * np.sin(np.pi * t) ** 2
    a = np.exp(-2 * np.pi * kesish / SR)
    y = np.zeros(n)
    for i in range(1, n):
        y[i] = (1 - a[i]) * z[i] + a[i] * y[i - 1]
    env = np.sin(np.pi * np.minimum(1, t * 1.25)) ** 2
    y *= env
    y /= np.max(np.abs(y)) + 1e-9
    stereo = np.stack([y * (1 - t * 0.7), y * (0.3 + t * 0.7)], axis=1) * 0.8
    _yoz(yol, stereo)
    return yol


def pop(yol, dav=0.16):
    n = int(dav * SR)
    t = np.arange(n) / SR
    f = 900 - 300 * t / dav
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035)
    y += 0.3 * np.sin(2 * np.pi * 2 * np.cumsum(f) / SR) * np.exp(-t / 0.02)
    y /= np.max(np.abs(y)) + 1e-9
    _yoz(yol, y * 0.7)
    return yol


def effekt_yolagi(yol, davomiylik, vushlar, poplar, vush_fayl, pop_fayl, vush_db=-21, pop_db=-24):
    """Effektlarni berilgan vaqtlarga joylashtirib, bitta stereo yo'lak yaratadi."""
    def oqi(f):
        with wave.open(f) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32767
        return x.reshape(-1, 2)
    v, p = oqi(vush_fayl), oqi(pop_fayl)
    n = int(davomiylik * SR)
    mix = np.zeros((n, 2))
    for vaqtlar, ses, db, oldin in ((vushlar, v, vush_db, 0.35), (poplar, p, pop_db, 0.0)):
        g = 10 ** (db / 20)
        for t in vaqtlar:
            s = max(0, int((t - oldin) * SR))
            if s >= n:
                continue
            e = min(n, s + len(ses))
            mix[s:e] += ses[:e - s] * g
    _yoz(yol, mix)
    return yol
