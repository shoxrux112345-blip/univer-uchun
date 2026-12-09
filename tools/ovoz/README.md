# Ovoz dasturi: skriptdan tabiiy ovoz va subtitrgacha

Bitta buyruq skript faylini o'qiydi va tayyor ovoz (`ovoz.wav`), subtitr (`subtitr.srt`) hamda vaqtlar faylini (`vaqtlar.json`) chiqaradi.

## Ovoz qanday qilib tabiiy chiqadi

| Bosqich | Nima qilinadi | Nega |
|---|---|---|
| 1. Matn | Raqamlar o'zbekcha so'z bilan yoziladi: "1,83" → "bir butun yuzdan sakson uch", "2026-yil" → "ikki ming yigirma oltinchi yil", "30%" → "o'ttiz foiz" | TTS raqamlarni ko'pincha noto'g'ri o'qiydi |
| 2. Uslub | Gemini'ga "hikoya qilayotgan tirik odam" uslubi beriladi: iliq, qiziquvchan, tabiiy ritm, raqamlarda sekinroq | Diktor yoki robot ohangini oldini oladi |
| 3. Pauzalar | Paragraflar orasida ~0,6 s, bo'limlar orasida ~1,1 s, har safar biroz farq qiladi | Bir xil pauzalar robotga xos |
| 4. Xona shovqini | Pauzalarga juda past (-62 dB) tabiiy fon qo'shiladi | Raqamli "o'lik" jimlik sun'iy eshitiladi |
| 5. Mastering | EQ (loyqalikni olib tashlash, aniqlik qo'shish), de-esser, yengil kompressor | Studiya mikrofonidagidek toza ovoz |
| 6. Ovoz balandligi | Ikki bosqichli o'lchov bilan aniq -14 LUFS, cho'qqi -1,5 dB dan oshmaydi | YouTube standarti |
| 7. Musiqa (ixtiyoriy) | Gapirganda musiqa avtomatik pasayadi | Ovozga xalaqit bermaydi |

## Buyruqlar (repozitoriy ildizidan)

```bash
# 1. Ovoz tanlash: birinchi paragrafni 5 xil ovozda yaratadi, quloq bilan solishtirasiz
python3 -m tools.ovoz.pipeline 04-skriptlar/01-suniy-intellekt-qanday-organadi.md \
    --backend gemini --namuna Kore,Puck,Charon,Achird,Sulafat --chiqish assets/01/namunalar

# 2. To'liq ovoz va subtitr
python3 -m tools.ovoz.pipeline 04-skriptlar/01-suniy-intellekt-qanday-organadi.md \
    --backend gemini --ovoz Kore --chiqish assets/01/ovoz

# Bepul limit kam bo'lsa: har bo'lim bitta so'rov (17 o'rniga 7 so'rov)
... --bolim-boyicha

# Fon musiqasi bilan
... --musiqa assets/musiqa/fon.mp3

# O'z ovozingiz: har paragrafni alohida yozib, assets/01/ovoz/xom/01.wav, 02.wav ... deb qo'ying
python3 -m tools.ovoz.pipeline SKRIPT --backend fayl --chiqish assets/01/ovoz

# Azure (zaxira): uz-UZ-SardorNeural (erkak) yoki uz-UZ-MadinaNeural (ayol)
python3 -m tools.ovoz.pipeline SKRIPT --backend azure --ovoz uz-UZ-SardorNeural --chiqish assets/01/ovoz

# Internet va kalitsiz sinov (signal bilan)
python3 -m tools.ovoz.pipeline SKRIPT --backend sinov --chiqish /tmp/sinov
```

**Kesh:** TTS'dan kelgan bo'laklar `xom/` papkasida saqlanadi. Qayta ishga tushirganda ular qayta so'ralmaydi, shuning uchun bepul limit tejaladi. Bitta paragrafni qayta yaratish uchun uning faylini (masalan, `xom/05.wav`) o'chiring.

## Ishlashi uchun nima kerak
- **ffmpeg** (bu muhitda o'rnatilgan).
- **Gemini:** API kaliti (aistudio.google.com) va `generativelanguage.googleapis.com` ga tarmoq ruxsati. Bulut muhitida kalitni proksi qo'shadi. O'z kompyuteringizda `GEMINI_API_KEY` muhit o'zgaruvchisini o'rnating.
- **Model:** sukut bo'yicha `gemini-3.8-flash-tts`. Boshqa modelni `GEMINI_TTS_MODEL` muhit o'zgaruvchisi bilan tanlash mumkin.
- **Azure:** `AZURE_SPEECH_KEY` va `AZURE_SPEECH_REGION`.

## Fayllar
| Fayl | Vazifasi |
|---|---|
| `raqamlar.py` | Raqamlarni o'zbekcha so'z bilan yozish |
| `matn.py` | Skriptdan o'qiladigan matnni ajratish (`[EKRAN: ...]` qatorlari o'qilmaydi) |
| `tts.py` | Gemini, Azure va oflayn sinov |
| `ishlov.py` | Jimlikni kesish, pauzalar, mastering, musiqa |
| `subtitr.py` | Gap vaqtlarini topish va SRT yozish (2 qator × 42 belgi) |
| `pipeline.py` | Hammasini bog'laydigan asosiy buyruq |
