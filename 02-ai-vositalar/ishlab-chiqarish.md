# AI vositalari va video tayyorlash jarayoni

> Tadqiqot sanasi: 2026-yil 9-dekabr. Narxlar qidiruv natijalari va agregator saytlardan olingan, rasmiy sahifalar bu muhitdan ochilmadi. Pul to'lashdan oldin rasmiy saytda tekshiring.

## 1. Qaysi AI nima qiladi

| Bosqich | Asosiy vosita | Zaxira variant | Narx |
|---|---|---|---|
| Tadqiqot, skript, faktlarni tekshirish | **Claude** | – | Shu sessiya |
| Ovoz (o'zbekcha) | **Sizning ovozingiz** yoki **Gemini 3.8 Flash TTS** | Azure (MadinaNeural / SardorNeural), Aisha, Muxlisa | Pastda |
| Ovozni tekshirish (talaffuz) | **Gemini** (audioni eshitib tahlil qiladi) | O'zingiz eshitasiz | Bepul |
| Rasmlar | **Canva AI** (ulangan, sinovdan o'tdi) | Gemini ilovasi (Nano Banana 2), Leonardo | Bepul limitlar ichida |
| Qisqa AI video kadrlar (ixtiyoriy) | **Google Flow / Veo 3.1** | Canva AI video | Kuniga 50 bepul kredit (~5 ta qisqa klip) |
| Subtitr | **Skript matnidan** (Claude SRT fayl yaratadi) | YouTube avto-subtitrlari (o'zbekchani qo'llaydi) | Bepul |
| Montaj | **Claude (ffmpeg)**: slaydlar, rasmlarga zoom, ovoz, subtitr | DaVinci Resolve 21 (bepul, 4K) | Bepul |
| Stok materiallar | **NASA** (asosan erkin), **Pexels, Pixabay** | ESA (faqat CC BY-SA belgisi borlari, muallif ko'rsatiladi) | Bepul |

## 2. Ovoz: qaysi birini tanlash kerak

| Variant | O'zbekcha | Narx | Kamchiligi |
|---|---|---|---|
| **Sizning ovozingiz** | ✅ Eng tabiiy | Bepul | Vaqt oladi. YouTube va homiylar uchun eng ishonchli variant |
| **Gemini 3.8 Flash TTS** | ✅ Shimoliy o'zbek tili qo'llanadi | AI Studio'da bepul limit kuniga taxminan 10–100 so'rov. API orqali 10 daqiqalik ovoz ~$0.15 (taxminiy hisob) | 2027-yil 1-yanvardan narx 2 baravar oshishi aytilmoqda (tasdiqlanmagan) |
| **Azure Speech** | ✅ MadinaNeural (ayol), SardorNeural (erkak) | **Har oy 500 ming belgi bepul**. Bitta 7 daqiqalik skript ~7 ming belgi, ya'ni oyiga 70 ga yaqin video bepul | Ovozi biroz "robotroq" bo'lishi mumkin |
| **Aisha** (mahalliy) | ✅ | ~1 so'm / belgi, ya'ni bir video ~7 000 so'm | So'mda to'lanadi: xorijiy karta ishlamasa, qulay |
| **Muxlisa** (mahalliy) | ✅ 2 ta ovoz | 650 so'm / 1000 belgi | Ovoz tanlovi kam |
| ElevenLabs | ⚠️ Faqat v4 modelda | $6–22 / oy | Bepul tarifda tijoriy foydalanish huquqi yo'q. Noyabrdagi sinovda o'zbekcha dublyaj xato bergan |

**Tavsiya:** bitta paragrafni Gemini, Azure va Aisha'da yaratib, quloq bilan solishtiring. Men audioni eshita olmayman, shuning uchun tanlov sizniki. Gemini'dan ham baho so'rash mumkin.

**Muhim:** Gemini'ning bepul limiti kam, shuning uchun skriptni har bir gap alohida emas, katta bo'limlar bilan yuboring (1 bo'lim = 1 so'rov).

## 3. Rasmlar: bir xil uslubni saqlash
- Har bir buyruq boshiga bir xil **uslub qatori** qo'yiladi. U har bir skript faylida yozilgan.
- **Rasmlarda matn bo'lmasin.** AI o'zbekcha yozuvlarni ko'pincha xato yozadi. Matnni Claude slayd ustiga alohida qo'yadi.
- **Canva AI:** Claude rasmni to'g'ridan-to'g'ri sizning Canva akkauntingizda yaratadi. Siz Canva'dan yuklab olib, `assets/` papkasiga qo'yasiz. Bu muhitdan Canva serverlari ochilmaydi, shuning uchun yuklab olishni siz qilasiz.
- **Bepul alternativa:** Gemini ilovasi (Nano Banana 2) va Leonardo (kuniga 150 bepul token).
- **Diqqat:** Kling, Hailuo, Seedance va Runway bepul tariflarida suv belgisi bor yoki tijoriy foydalanish taqiqlangan. Daromad keltiradigan kanal tijoriy hisoblanadi, shuning uchun ularning bepul tariflaridan foydalanmaymiz.
- **Sora** 2026-yilda yopilgan.

## 4. Subtitr
- Skript bizda tayyor, shuning uchun ovozni matnga aylantirish shart emas. Claude skriptdan SRT fayl yaratadi va vaqtlarini ovozga moslaydi.
- YouTube'ga skript matnini yuklasangiz, u vaqtlarni o'zi moslaydi.
- **Whisper** o'zbekchada juda ko'p xato qiladi. CapCut'ning avto-subtitrlarida o'zbek tili yo'q, unga tayyor SRT faylni import qilish kerak.

## 5. Bitta videoni tayyorlash jarayoni

| # | Kim | Nima qiladi | Vaqt |
|---|---|---|---|
| 1 | Claude | Mavzu tadqiqoti, skript, rasm buyruqlari, thumbnail, tavsif (videoda manba ko'rsatilmaydi) | 1 sessiya |
| 2 | Siz | Skriptni o'qib, o'zgartirish so'raysiz | 15 daqiqa |
| 3 | Claude | Ovoz: `tools/ovoz` (Edge kalitsiz yoki Gemini) → `assets/NN/ovoz/`. Xohlasangiz o'z ovozingizni yozasiz | 2 daqiqa |
| 4 | Claude | Canva AI'da rasmlarni yaratadi va o'zi yuklab oladi → `assets/NN/rasmlar/` | 10–20 daqiqa |
| 5 | Claude | `tools/video`: slaydlar, silliq harakat, o'tishlar, ovoz, subtitr → tayyor MP4 va SRT | 5 daqiqa |
| 6 | Siz | Ko'rib chiqasiz, YouTube'ga yuklaysiz, tavsifni qo'yasiz, SRT yuklaysiz | 20 daqiqa |
| 7 | Claude | Shu videodan 3 ta Shorts kesadi (9:16) | 1 sessiya |

**YouTube'ga yuklaganda:** "Altered or synthetic content" savoliga flat-vektor illyustratsiyalar uchun "Yo'q" deysiz. Realistik AI video kadrlar ishlatilgan bo'lsa, "Ha" deysiz. Bu ko'rishlar soniga ham, daromadga ham ta'sir qilmaydi.

## 6. Oylik byudjet variantlari

| Variant | Nima ishlatiladi | Oyiga |
|---|---|---|
| **Bepul** | O'z ovozingiz yoki Azure bepul limiti, Canva va Gemini bepul limitlari, Claude montaji, Pexels va NASA | 0 so'm |
| **Arzon** | Yuqoridagilar + mahalliy TTS (Aisha) | ~60 000 so'm (8 ta video) |
| **Qulay** | **Google AI Pro**: Gemini, Nano Banana, Flow/Veo bitta obunada | $19.99 (O'zbekistonda sotiladi). Talabalarga AI Plus 1 yil bepul taklif qilingan, buni tekshirish kerak |

## 7. To'lov
- **Humo va Uzcard** xorijiy servislarda ishlamaydi.
- **O'zbek banklarining Visa/Mastercard kartalari:** bankka bog'liq, kartada xalqaro onlayn to'lovni yoqish kerak.
- **Rasman ochiq:** Google AI obunalari (USD'da) va Azure bepul akkaunti O'zbekistonni qabul qiladi.
- **Xorijiy karta ishlamasa:** mahalliy TTS servislari (Aisha, Muxlisa) so'mda to'lanadi.

## 8. Avtomatlashtirish (ishlayapti)
Skriptdan tayyor videogacha bo'lgan jarayon endi to'liq Claude tomonida:

```bash
# 1. Ovoz + subtitr (kalitsiz Edge; Gemini kaliti qo'shilgach: --backend gemini --ovoz Kore)
python3 -m tools.ovoz.pipeline 04-skriptlar/01-suniy-intellekt-qanday-organadi.md \
    --backend edge --ovoz uz-UZ-MadinaNeural --chiqish assets/01/ovoz
# 2. Video
python3 -m tools.video.montaj --ovoz assets/01/ovoz \
    --rasmlar assets/01/rasmlar 04-skriptlar/01-slaydlar --chiqish assets/01/video.mp4
```

Batafsil: [`tools/ovoz/README.md`](../tools/ovoz/README.md) va [`tools/video/README.md`](../tools/video/README.md).

**Ochiq qolgan qadam:** Gemini kaliti. Gemini ovozi Edge'dan jonliroq, chunki uslubni ("iliq, qiziquvchan hikoyachi") tushunadi. Kalitni qo'shish yo'riqnomasi [`tools/ovoz/README.md`](../tools/ovoz/README.md) da. Kalit faqat sizning Google hisobingizda yaratiladi, shuning uchun bu qadamni o'zingiz bajarasiz.
