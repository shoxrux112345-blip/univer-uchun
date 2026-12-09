# Kanal va profil ma'lumotlari (nusxa olib qo'yish uchun)

## Nom: **Nega va Qanday**

**Nega shu nom:**
- Kanalning har bir videosi savoldan boshlanadi: "Nega ChatGPT xato qiladi?", "Qanday ishlaydi?", "Agar...?". Nom formatning o'zini aytadi.
- Odamlar aynan shunday qidiradi: "... qanday ishlaydi", "nega ...". Nomdagi so'zlar qidiruvga yordam beradi.
- Barcha yo'nalishlarga mos keladi: SI, koinot, inson tanasi, tarix. Mavzu kengaysa ham nomni o'zgartirish kerak bo'lmaydi.
- Qisqa, talaffuzi oson, rus yoki ingliz so'zi yo'q.

**Foydalanuvchi nomi (hamma joyda bir xil):** `negavaqanday`
Band bo'lsa, shu tartibda sinab ko'ring: `nega.va.qanday` → `negavaqanday.uz` → `negavaqanday_ilm`. Uchala platformada bir xil nom bo'lishi muhim: tomoshabin topishi oson bo'ladi.

**Muqobil nomlar** (agar "Nega va Qanday" yoqmasa):
| Nom | Foydalanuvchi nomi | Xususiyati |
|---|---|---|
| Ilm Oson | `ilmoson` | Qisqa, va'da beradi: "ilm oson bo'ladi" |
| Qanday Ishlaydi? | `qandayishlaydi` | Qidiruvga eng mos, lekin texnologiyaga torroq |

Nom o'zgarsa, logotip va banner bitta buyruq bilan qayta chiziladi: `python3 tools/brend.py "Yangi nom"`.

## Rasmlar (`assets/brend/`)
| Fayl | Qayerga |
|---|---|
| `logotip-800.png` | YouTube profil rasmi, Instagram profil rasmi, Telegram kanal rasmi (hammasi doira bo'lib kesiladi, belgi markazda) |
| `youtube-banner-2560x1440.jpg` | YouTube banneri. Telefonda faqat markazdagi yozuv ko'rinadi, kompyuter va televizorda yon tomonlardagi rasmlar ham |
| `suv-belgisi-150.png` | YouTube "Video suv belgisi" (Watermark): har bir videoning burchagida chiqadi, bosilsa obuna taklif qiladi |

---

## Instagram (Profil → "Profilni tahrirlash" / Edit profile)

| Maydon | Nima yoziladi |
|---|---|
| Foydalanuvchi nomi (Username) | `negavaqanday` |
| Ism (Name), 30 belgigacha | `Nega va Qanday \| Ilm-fan` (Instagram qidiruvi shu maydonni ham ko'radi, shuning uchun "Ilm-fan" qo'shilgan) |
| Profil rasmi | `logotip-800.png` |
| Bio, 150 belgigacha | pastdagi matn |
| Havolalar (Links) | 1) YouTube kanal: `https://youtube.com/@negavaqanday` 2) Telegram: `https://t.me/negavaqanday` |
| Toifa (Category) | Professional hisobga o'tganda: **"Ta'lim" (Education)**. Profilda ko'rsatish: yoqilgan |
| Kontakt (Contact options) | Hamkorlik uchun email (shaxsiy emas, alohida ochilgani yaxshi) |

**Bio:**
```
🔬 Dunyo qanday ishlaydi? O'zbek tilida, oddiy tilda
🤖 Sun'iy intellekt, koinot, inson tanasi
🎬 Har hafta yangi video 👇
```

---

## YouTube (studio.youtube.com → "Moslashtirish" / Customization)

**"Brending" (Branding):**
| Maydon | Fayl |
|---|---|
| Rasm (Picture) | `logotip-800.png` |
| Banner rasmi (Banner image) | `youtube-banner-2560x1440.jpg` |
| Video suv belgisi (Video watermark) | `suv-belgisi-150.png`, ko'rinish vaqti: "Butun video" (Entire video) |

**"Asosiy ma'lumotlar" (Basic info):**
| Maydon | Nima yoziladi |
|---|---|
| Nom (Name) | `Nega va Qanday` |
| Taxallus (Handle) | `@negavaqanday` |
| Tavsif (Description) | pastdagi matn |
| Havolalar (Links) | "Telegram" → `https://t.me/negavaqanday`; "Instagram" → `https://instagram.com/negavaqanday`. Bannerda ko'rsatish: birinchi havola |
| Kontakt ma'lumotlari | Hamkorlik uchun email |

**Kanal tavsifi:**
```
Nega va Qanday: dunyo qanday ishlashini o'zbek tilida, oddiy va chiroyli tushuntiradigan kanal.

Murakkab narsalarni animatsiya va hayotiy misollar bilan tushuntiramiz:
🤖 Texnologiya: sun'iy intellekt, telefon, internet, kartadan to'lov qanday ishlaydi
🏛 O'zbekiston va ilm-fan: Xorazmiy, Ulug'bek, Orol dengizi, Toshkent havosi
🌍 "Agar...?" savollari: agar Yer aylanishdan to'xtasa nima bo'ladi?
🧠 Inson tanasi va miya: uyqu, xotira, sezgilar

Har hafta yangi video. Har bir fakt manbalar bilan tekshiriladi.

🔔 Obuna bo'ling va qo'ng'iroqchani bosing: yangi video chiqqanda birinchi bo'lib ko'rasiz.
📌 Qisqa faktlar va yangiliklar Telegram kanalimizda: t.me/negavaqanday

Hamkorlik va reklama bo'yicha: [EMAIL]
```
`[EMAIL]` o'rniga hamkorlik emailini yozing. Telegram kanal hali ochilmagan bo'lsa, o'sha qatorni keyin qo'shing.

**Sozlamalar (Settings) → Kanal (Channel):**
| Maydon | Nima tanlanadi |
|---|---|
| Asosiy ma'lumotlar → Yashash mamlakati | O'zbekiston |
| Asosiy ma'lumotlar → Kalit so'zlar (Keywords) | `ilm-fan "sun'iy intellekt" texnologiya "o'zbek tilida" "qanday ishlaydi" nega fan koinot ta'lim "qiziqarli faktlar" ChatGPT` |
| Qo'shimcha sozlamalar → Auditoriya | "Yo'q, bu kanal bolalar uchun emas" (No, set this channel as not made for kids) |

**Sozlamalar → Yuklash sukutlari (Upload defaults):** har bir yangi videoga avtomatik qo'yiladi
| Maydon | Nima yoziladi |
|---|---|
| Tavsif (Description) | pastdagi shablon |
| Teglar | `sun'iy intellekt, ilm-fan, texnologiya, o'zbek tilida, qanday ishlaydi` |
| Ko'rinish (Visibility) | Shaxsiy (Private): tekshirib, keyin ochasiz |
| Toifa (Category) | Fan va texnologiya (Science & Technology) |
| Video tili / Sarlavha va tavsif tili | O'zbek |
| Izohlar | Ruxsat berish |

**Har bir video tavsifining shabloni:**
```
[1–2 gapda: video qaysi savolga javob beradi]

📌 Qisqa ilmiy faktlar va yangiliklar: t.me/negavaqanday

⏱ Bo'limlar:
[boblar]

ℹ️ Video tayyorlashda sun'iy intellekt vositalaridan foydalanildi. Faktlar manbalar bilan tekshirildi.

#ilmfan #ozbektilida #negavaqanday
```

---

## Telegram kanal (Telegram → qalam belgisi → "Yangi kanal")

| Maydon | Nima yoziladi |
|---|---|
| Kanal nomi | `Nega va Qanday \| Ilm-fan` |
| Rasm | `logotip-800.png` |
| Turi | Ommaviy (Public) |
| Havola | `t.me/negavaqanday` |

**Tavsif (255 belgigacha):**
```
Dunyo qanday ishlaydi? Ilm-fan va texnologiya o'zbek tilida: qisqa faktlar, yangiliklar va yangi videolar.
YouTube: youtube.com/@negavaqanday
Instagram: instagram.com/negavaqanday
```

---

## Belgi limitlari (tekshirilgan)
| Matn | Uzunligi | Limit |
|---|---|---|
| Instagram ismi | 24 | 30 |
| Instagram bio | 118 | 150 |
| YouTube kanal tavsifi | 712 | 1000 |
| Telegram tavsifi | 179 | 255 |
