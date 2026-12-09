# Video yig'ish (montaj): ovoz + rasmlar → MP4

`montaj.py` tayyor ovozni (`tools/ovoz/pipeline.py` natijasi) rasmlar va slaydlar bilan birlashtiradi va YouTube'ga yuklashga tayyor video chiqaradi: 1920×1080, 30 kadr/s, H.264 + AAC.

## Nima qiladi
| Bosqich | Tafsilot |
|---|---|
| Vaqtlash | `vaqtlar.json` dan qaysi paragraf qachon boshlanishini oladi. Skriptdagi `[EKRAN: ...] (V3)` qatori shu paragrafdan boshlab V3 rasmini ko'rsatadi |
| Kesish | Rasm almashinuvi gaplar o'rtasida emas, paragraflar orasidagi pauza o'rtasida bo'ladi |
| Harakat | Har bir rasmga sekin harakat (Ken Burns): yaqinlashish, uzoqlashish, chapga yoki o'ngga surilish, navbat bilan. Matnli slaydlarda harakat juda yengil, o'qishga xalaqit bermaydi |
| O'tish | Rasmlar orasida 0,6 soniyalik silliq o'tish (crossfade), boshida va oxirida qorong'ilikdan chiqish va qorong'ilikka kirish |
| Yetishmagan rasm | O'rniga "QORALAMA" belgili karta qo'yiladi va oxirida ro'yxati chiqadi |
| Yakuniy kadr | V10 (logotip/QR) rasmi bo'lmasa, "Obuna bo'ling!" kadri avtomatik chiziladi. `--telegram` berilsa, QR kod qo'shiladi |
| Subtitr | `.srt` video yoniga nusxalanadi, YouTube'ga alohida yuklanadi. `--subtitr-kuydirish` subtitrni kadrga yozadi (Shorts uchun) |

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
