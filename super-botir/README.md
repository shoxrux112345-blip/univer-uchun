# Super Botir

5–7 yoshli bolalar uchun o'zbekcha maktabga tayyorlov o'yini. Super qahramon Devlarni savollarga to'g'ri javob berib yengadi.
Bitta fayl: `index.html` ni brauzerda oching (internet faqat shriftlar uchun kerak).

## Tarkib
- **6 ta dunyo:** Sonlar shahri, Harflar o'rmoni, Hisob tog'i, Rangli bog', Aql qal'asi, Odob uyi va oxirida Katta jang.
- **Katta o'yinlar:** Qahramon yo'li (3 bosqichli yugurish), Sehrli labirint, Osmon sarguzashti, Tank jangi, Poyga.
- **Boshqotirmalar:** Robotcha (dasturlash), Rasmli sudoku, Juftini top, Farqini top, Soyasini top, Topishmoqlar.
- **Yozish va ijod:** raqam va harflarni yozishni o'rganish, rasmdan jumboq, rang berish kitobi.
- **Suralar:** 9 ta qisqa sura (arabcha matn, lotincha talaffuz, mazmun, sinov). Tilovatni ustozdan eshitib o'rganing.
- **Super Shahar:** ochiq dunyo shahar o'yini (zo'ravonliksiz). Joystik bilan katta shaharda haydash; vazifalar: pitsani raqamli uyga yetkazish,
  taksi, o't o'chirish, politsiya mashinasida sho'x Devni ushlash, yulduz terish. Svetofor qoidalari (qizilda kutsa — maqtov va tanga),
  boshqa mashinalar, mini-xarita, garaj (tangalarga yangi mashina va rang).
- **Shaxmat maktabi:** 16 ta dars — Rux, Fil, Farzin, Shoh, Ot, Piyoda (yulduz terish masalalari), dushmanni yeyish va
  kompyuterga qarshi "Piyodalar jangi".
- **Kunlik vazifalar va stikerlar:** har kuni 3 ta vazifa; bajarilsa sovg'a sandig'i ochiladi (⭐ +3 va yangi stiker). 24 ta stiker albomi, har 10 ta yulduzda ham yangi stiker.
- **Bozor:** 1, 2, 5 so'mlik tangalar bilan aniq to'lash, qaytim va jami narx (6 bosqich).
- **Musiqa:** rangli pianino (do-re-mi) va "Kuyni takrorla" xotira o'yini (8 bosqich), erkin chalish.
- **Ota-onalar paneli:** faol o'yin vaqti, kunlik chegara, mavzular bo'yicha natija.
- Qahramon yuziga farzandingiz rasmini qo'yish mumkin ("📷 Rasm qo'yish"). Rasm faqat shu qurilmadagi brauzerda saqlanadi, bu repoga yozilmaydi.

Jazo yo'q: xato javobda bola qayta urinadi, ikki xatodan keyin to'g'ri javob yonib turadi. Natijalar brauzerda saqlanadi.

## Grafika
Qatlamli vektor manzara (tog'lar, shahar, daraxtlar), bo'limga qarab o'zgaradigan fon: kunduz, shom (Katta jang), yulduzli tun
(Boshqotirmalar, Musiqa), sokin bog' (Suralar). Xarita — sarguzasht yo'li; o'yinlar — suriladigan kartalar qatori.

## Test
`npx playwright` o'rnatilgan muhitda: `node tests/regression.js` — barcha rejimlarni avtomatik o'ynab chiqadi.

## Android (APK)
`android/build.sh` — Android SDK'siz APK yig'adi (Java 17+, Python 3, npm, curl kerak; kutubxonalar Maven Central va npm'dan olinadi):
WebView'li ilova (`uz.superbotir.oyin`, Android 7.0+), shriftlar ichida (internetsiz ishlaydi), savollar telefonning
TextToSpeech ovozi bilan o'qiladi, rasm qo'yish galereyadan, "Orqaga" tugmasi o'yin ichida qaytaradi.
Manifest (AXML) va resurs jadvali (ARSC) `mkapk.py` da yoziladi, imzo — APK Signature Scheme v2 (apksig).
Yangilanishlar uchun bir xil imzo kaliti kerak: `APK_KEYSTORE` va `APK_KEY_PASS` bilan bering (kalitni repoga qo'ymang).

**Tayyor APK:** [`android/dist/SuperBotir-1.0.apk`](android/dist/SuperBotir-1.0.apk) — telefonda shu havolani ochib yuklab oling
(Android 7.0+). SHA-256: `fecb4f33e3e9b53cb98087202f42b44ce95eb36b29da204950abba602010b6c2`
