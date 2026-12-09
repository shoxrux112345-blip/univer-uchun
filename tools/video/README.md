# Video yig'ish (montaj): ovoz + rasmlar → MP4

`montaj.py` tayyor ovozni (`tools/ovoz/pipeline.py` natijasi) rasmlar va slaydlar bilan birlashtiradi va YouTube'ga yuklashga tayyor video chiqaradi: 1920×1080, 30 kadr/s, H.264 + AAC.

## Nima qiladi
| Bosqich | Tafsilot |
|---|---|
| Vaqtlash | `vaqtlar.json` dan qaysi paragraf qachon boshlanishini oladi. Skriptdagi `[EKRAN: ...] (V3)` qatori shu paragrafdan boshlab V3 rasmini ko'rsatadi |
| Kesish | Rasm almashinuvi gaplar o'rtasida emas, paragraflar orasidagi pauza o'rtasida bo'ladi |
| Harakat | Har bir rasmga sekin harakat (Ken Burns): yaqinlashish, uzoqlashish, chapga yoki o'ngga surilish, navbat bilan. Matnli slaydlarda harakat juda yengil, o'qishga xalaqit bermaydi |
| O'tish | Rasmlar orasida 0,6 soniyalik silliq o'tish (crossfade), boshida va oxirida qorong'ilikdan chiqish va qorong'ilikka kirish |
| Rakurslar | 14 soniyadan uzun sahna bir nechta "kamera rakursi"ga bo'linadi, shunda ko'z har ~10 soniyada yangi narsa ko'radi. Rasmda kamera detallarga yaqinlashadi (chap, o'ng, past), slaydda umumiy va yaqin plan almashadi. Rakurslar orasida crossfade emas, to'g'ridan-to'g'ri kesish: bir rasmning ikki masshtabi ustma-ust tushsa, matn ikki qavat bo'lib ko'rinadi. Yakuniy karta bo'linmaydi: YouTube yakuniy ekran elementlari uchun turg'un qoladi |
| Ekran yozuvlari | Skriptdagi "## Ekran yozuvlari" jadvalidan: kalit ibora ovozda aytilgan gap paytida sariq yozuv (masalan "6 000 000 000 SO'Z") chapdan siljib chiqadi. Faqat rasm sahnalarida: slaydlarda matn allaqachon bor |
| Musiqa va effektlar | Fon musiqasi (`--musiqa fayl.mp3` yoki avtomatik sintez) ovoz paytida pasayadi (ducking). Sahna almashganda yengil "vush", yozuv chiqqanda "tiq". Oxirida butun ovoz -14 LUFS ga keltiriladi (YouTube me'yori) |
| Boblar | `<chiqish>-boblar.txt`: bo'lim sarlavhalari va vaqtlari, YouTube tavsifiga qo'yiladi (videoda boblar paydo bo'ladi) |
| Yetishmagan rasm | O'rniga "QORALAMA" belgili karta qo'yiladi va oxirida ro'yxati chiqadi |
| Yakuniy kadr | V10 (logotip/QR) rasmi bo'lmasa, "Obuna bo'ling!" kadri avtomatik chiziladi. `--telegram` berilsa, QR kod qo'shiladi |
| Subtitr | `.srt` video yoniga nusxalanadi, YouTube'ga alohida yuklanadi. `--subtitr-kuydirish` subtitrni kadrning pastki qismiga yozadi: ko'pchilik videoni ovozsiz ko'radi |

## Buyruqlar (repozitoriy ildizidan)
```bash
# Tez qoralama (taxminan 2,5 daqiqa)
python3 -m tools.video.montaj --ovoz assets/01/ovoz \
    --rasmlar assets/01/rasmlar 04-skriptlar/01-slaydlar \
    --chiqish assets/01/video-qoralama.mp4 --tez

# Yakuniy sifat
python3 -m tools.video.montaj --ovoz assets/01/ovoz \
    --rasmlar assets/01/rasmlar 04-skriptlar/01-slaydlar \
    --chiqish assets/01/video.mp4 \
    --kanal "Kanal nomi" --telegram @kanal_nomi --keyingi "sun'iy intellekt rasmni qanday chizadi"
```

## Rasmlar
- Nomi vizual kodi bilan boshlanadi: `V1.png`, `V2.jpg`, `V6-taxmin.png`. Formatlar: PNG, JPG, WEBP.
- Har qanday o'lcham bo'ladi: rasm cho'zilmaydi, markazdan 16:9 ga kesiladi. Eng yaxshisi 1920×1080 yoki undan katta.
- Rasm buyruqlari va uslub qatori skript faylining "Vizuallar" bo'limida. Rasmda matn bo'lmasin: o'zbekcha yozuvlar slayd sifatida alohida chiziladi.
- Bir nechta papka berish mumkin. Birinchi topilgan rasm olinadi.

## Fayllar
| Fayl | Vazifasi |
|---|---|
| `montaj.py` | Asosiy buyruq: segmentlar, Ken Burns kliplari, crossfade bilan ulash, ovoz, subtitr |
| `kartalar.py` | Qoralama karta, yakuniy "Obuna bo'ling" kadri, rasmni 16:9 ga moslash |
| `musiqa.py` | Fon musiqasi sintezi (litsenziya muammosi yo'q), "vush" va "tiq" effektlari, effektlar yo'lagi |

## Slaydlar uchun qoida: subtitr hududi
Kuydirilgan subtitr kadrning pastki ~20% ini egallaydi (1080 kadrda y > ~870). Slayd mazmuni **830-pikseldan yuqorida** tugashi kerak, aks holda subtitr uni to'sadi. Chetlardan ham ~90 px bo'sh joy qoldiring: yaqin rakursda kadr shuncha kesiladi. Namuna: `tools/slaydlar_01.py` (`PAST = 830`).
