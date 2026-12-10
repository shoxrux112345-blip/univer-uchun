# 2-video: Sun'iy intellekt rasmni qanday chizadi? (shovqindan rasmgacha)

- **Format:** uzun video, taxminan 5,5 daqiqa, ovoz ortida (yuz ko'rinmaydi). Asosiy vizual: **haqiqiy** rasm modeli (Stable Diffusion 1.5) shovqindan rasm chizayotgan har bir qadam.
- **Nega shu mavzu:** 1-video oxirida "keyingi videoda sun'iy intellekt rasmni qanday chizishini ko'rsataman" deb va'da berilgan. Kanal mavzusi: sun'iy intellekt.
- **Bizning farqimiz:** jarayonni chizilgan sxema bilan emas, haqiqiy model bilan ko'rsatamiz. Bir xil so'rovni inglizcha va o'zbekcha yozib solishtiramiz: bu 1-videodagi "o'zbekcha matn kam" fikrini jonli isbotlaydi.
- **Faktlar tekshirilgan sana:** 2026-yil 10-dekabr. Manbalar oxirida, faqat ichki foydalanish uchun: **videoda manba ko'rsatilmaydi.**
- **Rasmlar:** videodagi barcha AI rasmlar shu loyihada `tools/diffuziya.py` bilan yaratilgan (Stable Diffusion 1.5, CreativeML OpenRAIL-M litsenziyasi, tijoriy foydalanishga ruxsat bor).

---

## Sarlavha variantlari
1. **Sun'iy intellekt rasmni qanday chizadi? Shovqindan rasmgacha, qadamma-qadam** (asosiy)
2. Bu rasmni hech kim chizmagan: sun'iy intellekt rasmni qanday yaratadi
3. Nega sun'iy intellekt o'zbekcha so'rovni tushunmaydi? Rasm chizish sirlari

## Thumbnail
- Fayl: [`02-thumbnail.png`](02-thumbnail.png) (A) va [`02-thumbnail-b.png`](02-thumbnail-b.png) (B)
- A: chapda shovqin, o'ngda irbis, matn "SHOVQINDAN RASM?"
- B: inglizcha va o'zbekcha so'rov natijasi yonma-yon, matn "O'ZBEKCHA YOZSAM?"

---

## Skript

> `[EKRAN: ...]` qatorlari ovozda o'qilmaydi, ular vizual uchun ko'rsatma.

### 0:00–0:40 | Kirish
`[EKRAN: shovqin qadamma-qadam irbisga aylanadi (haqiqiy model qadamlari)]` (V1)

Bu irbisni hech kim chizmagan. Bir necha daqiqa oldin u mana shunday edi: rang-barang, tartibsiz shovqin. Sun'iy intellekt bu shovqinni qadamma-qadam tozaladi va rasm paydo bo'ldi. Ha, sun'iy intellekt rasmni chizmaydi. U shovqinni tozalaydi.

`[EKRAN: ochiq model, oddiy kompyuter, 25 qadam, taxminan 3 daqiqa]` (V2)

O'tgan videoda sun'iy intellekt qanday o'rganishini ko'rdik. Bugun va'da qilganimdek, u rasmni qanday chizishini ko'rsataman. Buning uchun ochiq rasm modelini oddiy kompyuterda ishga tushirdim. Videodagi rasmlarning hammasini shu model chizgan, har bir qadamini esa o'z ko'zingiz bilan ko'rasiz.

### 0:40–1:45 | O'rganish: rasmni buzib, qayta tiklash
`[EKRAN: rasm va izoh juftliklari: millionlab misollar]` (V3)

Avval o'rganish. Rasm chizadigan modelga juda ko'p rasm ko'rsatiladi va har birining yonida izoh bo'ladi: "tog'dagi irbis", "stoldagi olma", "kechki shahar". Biz ishlatgan model ikki milliarddan ortiq shunday juftlikdan iborat to'plamdan tanlangan rasmlarda o'qitilgan.

`[EKRAN: rasmga qadamma-qadam shovqin qo'shiladi]` (V4)

O'qitish usuli g'alati ko'rinadi. Har bir rasmga ozgina shovqin qo'shiladi, keyin yana va yana, toki rasm butunlay shovqinga aylanguncha. Modelning vazifasi esa shovqinli rasmga qarab, unga qanday shovqin qo'shilganini taxmin qilish. Taxmin xato bo'lsa, model tuzatiladi. Xuddi o'tgan videodagidek: taxmin, xato, tuzatish, milliardlab marta.

`[EKRAN: sxema: shovqinli rasm va matn modelga kiradi, model shovqinni taxmin qiladi, tozaroq rasm chiqadi]` (V5)

Natijada model bitta ishni juda yaxshi o'rganadi: shovqinli rasmdan ozgina shovqinni olib tashlashni. Bu o'qitish juda qimmat. Biz ishlatgan modelning birinchi versiyasi uchun yuzlab kuchli videokartalar ishlagan. Agar hammasini bitta videokartada qilganda, taxminan o'n yetti yil ketardi.

### 1:45–3:00 | Chizish: shovqindan rasmgacha
`[EKRAN: haqiqiy qadamlar qatori: 0, 10, 13, 16, 25]` (V6)

Endi chizish. Biz modelga inglizcha yozdik: "tog' cho'qqisida o'tirgan irbis, oltin rangli quyosh nuri". Nega inglizcha? Buni birozdan keyin ko'rasiz. Model bo'sh varaqdan emas, tasodifiy shovqindan boshlaydi. Birinchi qadamda u shovqinga qarab o'zidan so'raydi: agar bu tog'dagi irbis bo'lsa, qaysi qismi ortiqcha? Va o'sha qismini ozgina olib tashlaydi. Keyin yana va yana.

`[EKRAN: jarayon animatsiyasi, qadam hisoblagichi va so'rov matni bilan]` (V7)

Bizning misolda yigirma besh qadam kerak bo'ldi. Avval faqat ranglar va dog'lar paydo bo'ladi, keyin shakllar, eng oxirida mayda tafsilotlar: mo'ynadagi dog'lar, ko'zlar, toshlar. Muhimi, model ichida rasmlar to'plami yo'q. U yerda faqat sonlar, ya'ni o'tgan videodagi "murvatlar" bor, bu modelda ular taxminan bir milliard.

`[EKRAN: bitta so'rov, to'rt xil shovqin: to'rt xil irbis]` (V8)

Boshlang'ich shovqin har safar boshqacha bo'lgani uchun, bitta so'rovdan har safar boshqa rasm chiqadi. Mana gap bir xil, faqat shovqin to'rt xil: va to'rt xil irbis.

### 3:00–3:50 | Matn rasmni qanday boshqaradi?
`[EKRAN: so'zlar sonlarga aylanadi, sonlar "kompas" bo'lib modelga beriladi]` (V9)

Model so'zlarni qanday tushunadi? Matnni avval boshqa bir model sonlarga aylantiradi. U to'rt yuz million rasm va izoh ustida o'qitilgan va qaysi so'z qaysi rasmga mos kelishini biladi. Bu sonlar har bir qadamda kompas vazifasini bajaradi: shovqinni aynan siz yozgan tomonga qarab tozalaydi.

`[EKRAN: bir xil shovqin, uch xil so'rov: fotosurat, akvarel, multfilm]` (V10)

Buni tekshirish oson. Shovqinni o'zgartirmaymiz, faqat so'rovni. "Fotosurat" desak fotosurat, "akvarel" desak akvarel, "multfilm" desak multfilm chiqadi. Shovqin bir xil, kompas boshqa.

### 3:50–4:40 | O'zbekcha yozsak nima bo'ladi?
`[EKRAN: chapda inglizcha so'rov natijasi, o'ngda xuddi shu so'rovning o'zbekchasi]` (V11)

Endi va'da qilingan savol: nega inglizcha yozdik? Mana o'sha so'rovning o'zbekcha tarjimasi, shovqin ham aynan o'sha. Natija: na irbis bor, na qor. Model o'rniga cho'lda yurgan bir guruh odamlarni chizdi. U so'zlarni tushunmadi. Ehtimol, faqat matn qaysi tomonning tiliga o'xshashini sezgan, xolos.

`[EKRAN: model o'qigan to'plam: 5,85 mlrd juftlikdan 2,32 mlrd inglizcha; model hujjatidan iqtibos]` (V16)

Sababi o'tgan videodagi bilan bir xil. Bu model asosan inglizcha izohli rasmlarda o'qitilgan. Uni yaratganlarning o'zi ham boshqa tillarda natija ancha yomonroq bo'lishini yozib qo'ygan. Yangi modellar o'zbekchani ancha yaxshi tushunadi, lekin qoida o'zgarmaydi: model qaysi tilda ko'proq o'qigan bo'lsa, o'sha tilni yaxshiroq tushunadi.

### 4:40–5:15 | Nega yozuv va barmoqlar qiyin?
`[EKRAN: model chizgan "TOSHKENT" peshlavhasi: harflar buzilgan]` (V12)

Bu modelning yana bir zaif joyi bor. Undan "TOSHKENT" degan peshlavha chizishni so'radik. Natija: harflarga o'xshaydi, lekin o'qib bo'lmaydi. Sababi, model harf yozishni emas, rasmdagi naqshlarni o'rgangan. Barmoqlar ham shunday: rasmlarda ular har xil holatda va ko'pincha yarim yashiringan bo'ladi. Yangi modellar bu muammoni ancha kamaytirdi, lekin mayda tafsilotlar hali ham sun'iy rasmni fosh qiladi.

### 5:15–5:50 | Sun'iy rasmni qanday tanish mumkin?
`[EKRAN: to'rtta maslahat kartochkasi]` (V13)

Shuning uchun internetdagi har bir rasmga darhol ishonmang. Birinchi: yozuvlar, barmoqlar, ko'zlar va soyalarga diqqat qiling. Ikkinchi: rasmni Google Lens orqali qidiring: uning asl manbasi bormi? Uchinchi: katta kompaniyalar o'z rasmlariga ko'rinmas belgi qo'shadi, masalan Google'ning belgisini Gemini ilovasida tekshirish mumkin. To'rtinchi: shubhali yangilikni bir nechta ishonchli manbadan tekshiring.

### 5:50–6:20 | Xulosa
`[EKRAN: uch qadam: o'rganish, chizish, kompas]` (V14)

Qisqacha: model milliardlab rasmni shovqin bilan buzib, qayta tiklashni o'rganadi. Rasm chizganda esa tasodifiy shovqindan boshlab, uni qadamma-qadam tozalaydi. Siz yozgan gap esa kompas bo'lib, qaysi tomonga tozalashni ko'rsatadi. Shuning uchun so'rovni aniq va batafsil yozsangiz, natija ham yaxshiroq chiqadi.

`[EKRAN: yakuniy kadr: obuna bo'ling, keyingi video, Telegram]` (V15)

Siz sun'iy intellektdan qanday rasm chizishni so'ragan bo'lardingiz? Izohda yozing, eng qiziqlarini keyingi videolarda chizib ko'ramiz. Keyingi videoda esa sun'iy intellekt qanday gapirishni o'rganganini ko'rasiz: bu videodagi ovoz ham sun'iy intellektniki. Obuna bo'ling, qisqa faktlar esa Telegram kanalimizda, havola tavsifda.

---

## Ekran yozuvlari

Kalit so'z aytilayotgan paytda ekranning chap yuqorisida yozuv chiqadi (faqat rasm va animatsiya sahnalarida, slaydlarda matn allaqachon bor). Montaj bu jadvalni avtomatik o'qiydi: `tools/video/montaj.py --skript`.

| Gapdagi kalit so'z | Ekranda |
|---|---|
| rasmni chizmaydi | Chizmaydi, shovqinni tozalaydi |
| ozgina shovqin qo'shiladi | + shovqin, + shovqin... |
| qanday shovqin qo'shilganini | Vazifa: shovqinni taxmin qilish |
| taxmin, xato, tuzatish | Taxmin → xato → tuzatish |
| yigirma besh qadam | 25 qadam |
| taxminan bir milliard | ≈ 1 000 000 000 murvat |

---

## YouTube tavsifi

```
Sun'iy intellekt rasmni qanday chizadi? U chizmaydi: shovqinni tozalaydi. Bu videoda ochiq rasm modelini oddiy kompyuterda ishga tushirib, rasm shovqindan qanday paydo bo'lishini qadamma-qadam ko'rsatamiz. Bir xil so'rovni inglizcha va o'zbekcha yozib ham solishtirdik: natija sizni hayron qoldiradi.

📌 Qisqa faktlar va yangiliklar: t.me/negavaqanday

⏱ Bo'limlar:
0:00 Kirish
0:34 O'rganish: rasmni buzib, qayta tiklash
1:40 Chizish: shovqindan rasmgacha
2:42 Matn rasmni qanday boshqaradi?
3:15 O'zbekcha yozsak nima bo'ladi?
4:01 Nega yozuv va barmoqlar qiyin?
4:31 Sun'iy rasmni qanday tanish mumkin?
5:01 Xulosa

ℹ️ Videodagi rasmlar ochiq Stable Diffusion 1.5 modeli bilan yaratildi, ovoz ham sun'iy intellekt yordamida tayyorlandi. Faktlar manbalar bilan tekshirildi.

#suniyintellekt #AI #ilmfan #ozbektilida #negavaqanday
```

## Qadalgan izoh (Pinned comment)
Video chiqqach, o'zingiz yozib, izohni qadab qo'ying (⋮ → Qadab qo'yish / Pin):
```
Sun'iy intellektdan qanday rasm chizishni so'ragan bo'lardingiz? 🎨 Eng ko'p yoqtirish olgan 3 ta g'oyani keyingi videolarda haqiqiy model bilan chizib ko'rsataman 👇
```

## Teglar
sun'iy intellekt, sun'iy intellekt rasm chizadi, AI rasm, Stable Diffusion, diffuziya modeli, neyron tarmoq, Midjourney, Gemini rasm, AI rasmni qanday tanish, ilm-fan o'zbek tilida, texnologiya

## YouTube'ga yuklashda
- **"Altered or synthetic content" (o'zgartirilgan yoki sun'iy kontent):** **Ha** ni tanlang. Videoda haqiqiyga o'xshash AI rasmlar (fotosurat uslubidagi irbis) bor. Videoning o'zida ham bu ochiq aytiladi.

## Instagram Reels va Shorts
- **Fayllar:** `assets/02/reel-02.mp4` (1080×1920, 45,7 soniya) va muqova `assets/02/reel-02-muqova.jpg`
- **Tuzilishi:** kirish: shovqindan irbis paydo bo'ladi (0:00–0:17) + "O'zbekcha yozsak nima bo'ladi?" (3:15–3:45): bir xil shovqin, inglizchada irbis, o'zbekchada esa cho'ldagi odamlar. O'zi tugal hikoya: mo'jiza, kutilmagan natija, sabab.
- **Muqova:** tepada inglizcha natija (✓ ENGLISH), pastda o'zbekchasi (✗ O'ZBEKCHA), o'rtada "O'ZBEKCHA YOZSAM?". `python3 tools/thumbnail_02.py --faqat --reel-muqova assets/02/reel-02-muqova.jpg`

**Instagram izohi:**
```
Bu irbisni hech kim chizmagan 🐆 Sun'iy intellekt rasmni chizmaydi: u tasodifiy shovqinni qadamma-qadam tozalaydi.

Eng qizig'i: xuddi shu so'rovni o'zbekcha yozsangiz, natija butunlay boshqacha chiqadi. Nega? Chunki model asosan inglizcha izohli rasmlarda o'qigan.

To'liq video: profildagi havolada 👆

Sun'iy intellektdan qanday rasm chizishni so'ragan bo'lardingiz? Izohda yozing, eng qiziqlarini chizib ko'ramiz 👇

#suniyintellekt #AI #ilmfan #ozbektilida #negavaqanday
```

---

## Manbalar

| Fakt | Manba | Holat |
|---|---|---|
| SD 1.5: LAION-2B(en) to'plamining qismlarida o'qitilgan; inglizcha bo'lmagan so'rovlarda natija "ancha yomonroq"; matn kodlovchi CLIP ViT-L/14; 256 ta A100 (32×8); ~150 000 GPU-soat | [SD 1.5 model kartasi](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5) | Asl hujjat o'qildi. 150 000 soat ÷ 8760 ≈ 17 yil |
| LAION-5B: 5,85 mlrd rasm-matn juftligi, shundan 2,32 mlrd inglizcha (LAION-2B-en) | [LAION-5B maqolasi, NeurIPS 2022](https://arxiv.org/abs/2210.08402) | Tasdiqlangan. Skriptda "ikki milliarddan ortiq juftlikdan iborat to'plamdan tanlangan" |
| V16 slayd: LAION-5B 5,85 mlrd juftlik, 2,32 mlrd inglizcha, qolgani 3,53 mlrd; SD 1.5 "mainly with English captions", "non-English prompts is significantly worse" | [LAION-5B maqolasi](https://arxiv.org/abs/2210.08402) annotatsiyasi, [SD 1.5 model kartasi](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5) (Limitations, Bias) | Asl matnlar o'qildi. Model kartasi Bias bo'limida g'arb madaniyati "sukut bo'yicha" bo'lib qolishi ham yozilgan |
| CLIP 400 mln rasm-izoh juftligida o'qitilgan | [CLIP maqolasi (arXiv 2103.00020)](https://arxiv.org/abs/2103.00020) | Tasdiqlangan |
| Rasm 64×64 latent fazoda (8 marta kichraytirilgan) tozalanadi, oxirida VAE rasmga aylantiradi; har qadamda U-Net shovqinni taxmin qiladi | [Harvard: Stable Diffusion tutorial](https://scholar.harvard.edu/files/binxuw/files/stable_diffusion_a_tutorial.pdf), model kartasi | Videoda soddalashtirilgan: "shovqinni taxmin qilib, ozgina olib tashlaydi" |
| Parametrlar: U-Net ~860 mln, matn kodlovchi ~123 mln, VAE ~84 mln, jami ≈ 1 mlrd | Model fayllari (safetensors sarlavhalaridan sanaldi) | Tekshirildi: 859,5 + 123,1 + 83,7 = 1066 mln, ya'ni taxminan 1 mlrd |
| Gemini ilovasi rasmda Google'ning SynthID belgisini tekshira oladi; belgi topilmasa ham boshqa AI bilan yaratilgan bo'lishi mumkin | [Google blog](https://blog.google/technology/ai/ai-image-verification-gemini-app/), [Gemini yordam sahifasi](https://support.google.com/gemini/answer/16722517) | Tasdiqlangan |
| OpenAI rasmlarida C2PA metama'lumoti va SynthID belgisi bor, openai.com/verify da tekshiriladi | [OpenAI yordam sahifasi](https://help.openai.com/en/articles/8912793-c2pa-in-chatgpt-images) | Tasdiqlangan; videoda faqat "katta kompaniyalar" deyiladi |
| O'zbekcha so'rov (xuddi shu urug' 42): irbis va qor yo'q, cho'lda yurgan odamlar chiqdi | O'z tajribamiz (`irbis-uz-s42`) | Natija o'zgartirilmagan. "Matn qaysi tomondan ekanini sezgan" degan izoh taxmin, videoda "ehtimol" deyiladi |
| Bizning rasm: 768×432, 25 qadam, DPM++ 2M Karras, 4 yadroli protsessor, 157–173 soniya (≈ 3 daqiqa) | O'z o'lchovimiz (`tools/diffuziya.py`) | O'lchandi |
