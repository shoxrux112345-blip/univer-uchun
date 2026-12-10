# Videoni yuklash: Instagram va YouTube (qadamma-qadam)

Har bir video uchun matnlar (sarlavha, tavsif, teglar, Instagram izohi) skript faylida turadi, masalan `04-skriptlar/01-suniy-intellekt-qanday-organadi.md`. Bu yerda faqat tugmalar va sozlamalar. Qadamlar 1-video misolida yozilgan: keyingi videolarda fayl nomidagi raqam o'zgaradi (`reel-02.mp4`, `02-thumbnail.png` va hokazo).

Kanal nomi, foydalanuvchi nomi, bio, kanal tavsifi, logotip va banner: [`profil-malumotlari.md`](profil-malumotlari.md). Profillarni birinchi videodan **oldin** to'ldiring: yangi kelgan tomoshabin profilga kirib, nima haqida ekanini darhol tushunishi kerak.

Ilova tili har xil bo'lishi mumkin, shuning uchun tugma nomlari qavs ichida inglizcha ham yozilgan.

---

## 1. Instagram Reels (telefondan)

### Bir martalik tayyorgarlik
1. **Professional hisob:** Profil → ☰ menyu → "Hisob turi va vositalar" (Account type and tools) → "Professional hisobga o'tish" (Switch to professional account) → **Creator** → toifa: "Ta'lim" (Education) yoki "Fan va texnologiya". Bepul. Statistikani (kim, qachon, qancha ko'rdi) shu beradi.
2. **Profildagi havola:** "Profilni tahrirlash" (Edit profile) → "Havolalar" (Links) → YouTube video yoki kanal havolasi. YouTube'ga yuklagandan keyin qo'shiladi. Reel oxirida "To'liq video profildagi havolada" deyilgani uchun shu kerak.

### Har bir Reel
1. **Fayllarni telefonga saqlang:** `reel-01.mp4` va `reel-01-muqova.jpg`. Claude ilovasida fayl kartasini oching → ulashish (share) → "Videoni saqlash" / "Rasmni saqlash".
2. Instagram → pastdagi **"+"** → **Reel** → galereyadan `reel-01.mp4` ni tanlang → **"Keyingi"** (Next).
3. **Musiqa, filtr va matn qo'shmang:** videoda ovoz, musiqa va subtitr bor → **"Keyingi"** (Next).
4. Ulashish oynasida:
   - **Muqova:** "Muqovani tahrirlash" (Edit cover) → "Kamera rolidan qo'shish" (Add from camera roll) → `reel-01-muqova.jpg`. Profil to'rida qanday ko'rinishini (3:4) tekshiring: yozuv to'liq ko'rinishi kerak.
   - **Izoh (caption):** skript faylidagi "Instagram izohi" matnini nusxalab qo'ying.
   - **AI yorlig'i:** "Qo'shimcha sozlamalar" (More options / Advanced settings) → **"AI yorlig'ini qo'shish" (Add AI label)** ni yoqing. Meta qoidasi: realistik eshitiladigan AI ovozi belgilanishi kerak. Ko'rishlarga ta'sir qilmaydi, belgilamaslik esa jazoga olib kelishi mumkin.
   - "Facebook'da ham ulashish": ixtiyoriy.
5. **"Ulashish"** (Share).

### Joylagandan keyin (birinchi soat muhim)
- Birinchi 30–60 daqiqada har bir izohga javob bering: algoritm buni faollik deb hisoblaydi.
- Reelni Stories'ga ulashing (qog'oz samolyotcha belgisi → "Hikoyaga qo'shish").
- Vaqt: odatda kechqurun (Toshkent vaqti bilan 19:00–21:00) ko'proq odam onlayn. Aniq vaqtni 2–3 haftadan keyin statistika ko'rsatadi.

---

## 2. YouTube: uzun video (kompyuterdan, studio.youtube.com)

Kompyuterdan qulayroq: thumbnail, subtitr, yakuniy ekran va Test & Compare telefonda to'liq ishlamaydi.

### Bir martalik tayyorgarlik
1. **Kanal:** youtube.com → profil rasmi → "Kanal yaratish" (Create a channel). Nom, taxallus (@handle), logotip, banner, tavsif: [`profil-malumotlari.md`](profil-malumotlari.md).
2. **Telefon raqamini tasdiqlash:** youtube.com/verify. Busiz o'z thumbnail'ingizni qo'yib bo'lmaydi.
3. **Kanal sozlamalari:** Studio → Sozlamalar (Settings) → Kanal → Asosiy ma'lumotlar: mamlakat **O'zbekiston**; "Yuklash sukutlari" (Upload defaults): til **o'zbek**, toifa **Fan va texnologiya** (Science & Technology).

### Har bir video
1. Studio → **"Yaratish"** (Create) → **"Video yuklash"** → `video.mp4` (1080p) ni tanlang.
2. **Tafsilotlar** (Details):
   - Sarlavha, tavsif (boblar bilan): skript faylidan nusxalang. Telegram kanal hali bo'lmasa, `[TELEGRAM HAVOLA]` qatorini o'chiring.
   - **Thumbnail:** `01-thumbnail.png` ni yuklang. Test & Compare bo'lsa, "Test & Compare" → ikkinchisi `01-thumbnail-b.png`: YouTube o'zi ko'proq bosiladiganini tanlaydi.
   - **Auditoriya:** "Yo'q, bolalar uchun emas" (No, it's not made for kids).
   - "Batafsil" (Show more):
     - **"O'zgartirilgan yoki sintetik kontent"** (Altered content): **"Yo'q"**. Bu belgi faqat haqiqiy odam yoki joyga o'xshatilgan realistik AI kadrlar uchun majburiy. Bizda flat illyustratsiya va hech kimning ovoziga o'xshatilmagan diktor ovozi bor. AI ishlatilgani esa tavsifda ochiq yozilgan.
     - Teglar: skript faylidan.
     - Video tili va subtitr tili: **o'zbek**. Toifa: **Fan va texnologiya**.
     - "Avtomatik boblar" belgisini qoldiring: boblar tavsifdan olinadi.
3. **Video elementlari** (Video elements):
   - **Subtitr:** "Qo'shish" → "Faylni yuklash" → "Vaqt bilan" (With timing) → `video.srt`.
   - **Yakuniy ekran** (End screen): "Shablondan" → "1 video, 1 obuna" (oxirgi ~18 soniya yakuniy karta, joy ataylab bo'sh qoldirilgan). Video: "Eng so'nggi yuklangan" yoki "Tomoshabin uchun eng mos".
4. **Tekshiruvlar** (Checks): mualliflik huquqi muammosi chiqmasligi kerak (musiqa ham o'zimiz yaratgan).
5. **Ko'rinish** (Visibility): **"Rejalashtirish"** (Schedule): auditoriya eng faol vaqtga. Yoki darhol "Ommaviy" (Public).

### Joylagandan keyin
- Birinchi izohni o'zingiz yozib, tepaga qadab qo'ying (Pin): masalan, savol "Sun'iy intellektdan qaysi tilda foydalanasiz?".
- Havolani Instagram profiliga, Telegramga va do'stlarga yuboring: birinchi soatdagi ko'rishlar algoritmga signal beradi.
- 48 soatdan keyin Studio → Analitika: **CTR** (thumbnail bosilishi, 4–10% yaxshi) va **Auditoriyani ushlab qolish** (birinchi 30 soniyadan keyin 60%+ yaxshi).

---

## 3. YouTube Shorts (telefondan)
Instagram uchun tayyorlangan `reel-01.mp4` Shorts uchun ham mos (vertikal, 3 daqiqadan qisqa).
YouTube ilovasi → **"+"** → "Video yuklash" → faylni tanlang → sarlavha (masalan, "ChatGPT nega o'zbekchada xato qiladi? #shorts") → **"Bog'langan video"** (Related video) qilib uzun videoni tanlang: Shorts ko'rgan odam bir bosishda to'liq videoga o'tadi.
