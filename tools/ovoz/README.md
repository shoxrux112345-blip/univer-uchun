# Ovoz dasturi: skriptdan tabiiy ovoz va subtitrgacha

Bitta buyruq skript faylini o'qiydi va tayyor ovoz (`ovoz.wav`), subtitr (`subtitr.srt`) hamda vaqtlar faylini (`vaqtlar.json`) chiqaradi. Keyingi qadam, ya'ni videoni yig'ish: [`tools/video/README.md`](../video/README.md).

## Ovoz qanday qilib tabiiy chiqadi

| Bosqich | Nima qilinadi | Nega |
|---|---|---|
| 1. Matn | Raqamlar o'zbekcha so'z bilan yoziladi: "1,83" → "bir butun yuzdan sakson uch", "2026-yil" → "ikki ming yigirma oltinchi yil", "30%" → "o'ttiz foiz" | TTS raqamlarni ko'pincha noto'g'ri o'qiydi |
| 2. Til | Gemini'ga uslub matni berilmaydi, faqat til kodi `uz-UZ` beriladi | Uzun uslub ko'rsatmasi ba'zan ovoz chiqarib o'qib yuboriladi (audio ikki baravar uzayadi), tilsiz esa talaffuz xorijiy chiqadi |
| 3. Pauzalar | Paragraflar orasida ~0,6 s, bo'limlar orasida ~1,1 s, har safar biroz farq qiladi | Bir xil pauzalar robotga xos |
| 4. Xona shovqini | Pauzalarga juda past (-62 dB) tabiiy fon qo'shiladi | Raqamli "o'lik" jimlik sun'iy eshitiladi |
| 5. Mastering | EQ (loyqalikni olib tashlash, aniqlik qo'shish), de-esser, yengil kompressor | Studiya mikrofonidagidek toza ovoz |
| 6. Ovoz balandligi | Ikki bosqichli o'lchov bilan aniq -14 LUFS, cho'qqi -1,5 dB dan oshmaydi | YouTube standarti |
| 7. Musiqa (ixtiyoriy) | Gapirganda musiqa avtomatik pasayadi | Ovozga xalaqit bermaydi |
| 8. Jonli ohang (Edge) | Har gap alohida o'qiladi: tezlik ±3%, ohang ±2 Hz, savollar biroz balandroq, paragraf oxiri sekinroq. Gaplar orasidagi pauza 0,35–0,6 s, har xil | Edge'ning o'zi hamma gapni bir xil ritmda va bir xil ~0,95 s pauza bilan o'qiydi, sun'iylik asosan shundan bilinadi |
| 9. Iliq ishlov (Edge) | MP3 shitirlashini kesish, "metall" o'rta chastotalarni pasaytirish, iliqlik va juda kichik xona akustikasi (`--zanjir iliq`, Edge uchun sukut) | Siqilgan neyron ovozning "raqamli" tusini yumshatadi |

## Buyruqlar (repozitoriy ildizidan)

```bash
# 1. Ovoz tanlash: birinchi paragrafni 5 xil ovozda yaratadi, quloq bilan solishtirasiz
python3 -m tools.ovoz.pipeline 04-skriptlar/01-suniy-intellekt-qanday-organadi.md \
    --backend gemini --namuna Kore,Puck,Charon,Achird,Sulafat --chiqish assets/01/namunalar

# 2. To'liq ovoz va subtitr
python3 -m tools.ovoz.pipeline 04-skriptlar/01-suniy-intellekt-qanday-organadi.md \
    --backend gemini --ovoz Charon --chiqish assets/01/ovoz

# Bepul limit kam bo'lsa: har bo'lim bitta so'rov (17 o'rniga 7 so'rov)
... --bolim-boyicha

# Fon musiqasi bilan
... --musiqa assets/musiqa/fon.mp3

# O'z ovozingiz: har paragrafni alohida yozib, assets/01/ovoz/xom/01.wav, 02.wav ... deb qo'ying
python3 -m tools.ovoz.pipeline SKRIPT --backend fayl --chiqish assets/01/ovoz

# Edge: KALITSIZ, hozir ishlaydi. uz-UZ-MadinaNeural (ayol) yoki uz-UZ-SardorNeural (erkak)
python3 -m tools.ovoz.pipeline SKRIPT --backend edge --ovoz uz-UZ-MadinaNeural --chiqish assets/01/ovoz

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
- **Bepul limit (2026-yil dekabr):** har bir TTS modelining kunlik so'rov limiti alohida va kichik (masalan, `gemini-3.8-flash-tts` uchun kuniga 10 ta). Bitta video uchun `--bolim-boyicha` (7 so'rov) ishlating. Limit tugasa (`429` xatosi), boshqa modelni tanlang: `GEMINI_TTS_MODEL=gemini-3.1-flash-tts-preview`. 1-video shu model va `Charon` ovozi bilan yaratilgan. `pro` TTS modeli bepul tarifda ishlamaydi.
- **Tezlikni tekshirish:** tabiiy o'zbekcha nutq soniyasiga ~13–17 belgi. Bo'lak bundan ancha sekin bo'lsa (masalan, 8), model ortiqcha matn o'qigan: o'sha `xom/NN.wav` faylini o'chirib, qayta yarating.
- **Edge (kalitsiz):** `edge-tts` kutubxonasi va `speech.platform.bing.com` ga tarmoq ruxsati (bu muhitda ochilgan). Microsoft Edge brauzerining "ovozli o'qish" xizmatidan foydalanadi. Bu rasmiy pullik API emas, shuning uchun qoralama va sinov uchun qulay. Monetizatsiya qilinadigan yakuniy videolar uchun Gemini yoki Azure (rasmiy API, bepul limiti bor) xavfsizroq.
- **Azure:** `AZURE_SPEECH_KEY` va `AZURE_SPEECH_REGION`.

## Gemini kalitini qo'shish (bir marta, 3 daqiqa)
1. [aistudio.google.com/apikey](https://aistudio.google.com/apikey) sahifasini oching, Google hisobingiz bilan kiring va **Create API key** tugmasini bosing. Kalitni nusxalang.
2. Claude sessiyasida **muhitni tahrirlash** tugmasini bosing (ruscha interfeysda: «Изменить облачную среду»). `univer-uchun` muhitini tanlang.
3. **Network secrets** bo'limida yangi yozuv qo'shing:
   - Host: `generativelanguage.googleapis.com`
   - Header: `x-goog-api-key`
   - Value: nusxalangan kalit
4. Saqlang va yangi sessiya oching. Kalitni hech qachon chatga yozmang.

## Fayllar
| Fayl | Vazifasi |
|---|---|
| `raqamlar.py` | Raqamlarni o'zbekcha so'z bilan yozish |
| `matn.py` | Skriptdan o'qiladigan matnni ajratish (`[EKRAN: ...]` qatorlari o'qilmaydi) |
| `tts.py` | Gemini, Edge (kalitsiz), Azure va oflayn sinov |
| `ishlov.py` | Jimlikni kesish, pauzalar, mastering, musiqa |
| `subtitr.py` | Gap vaqtlarini topish va SRT yozish (2 qator × 42 belgi) |
| `pipeline.py` | Hammasini bog'laydigan asosiy buyruq |
