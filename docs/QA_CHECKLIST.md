# QA: toza o'rnatish tekshiruvi

Sana: 2026-11-26  ·  Kompyuter: Claude serveri (bulutdagi Linux x86_64), Python 3.13.18  ·  Tekshiruvchi: Claude (QA yordamchisi)

> Eslatma: bu qatorlar Claude serverida (Linux) o'lchandi, Mac'da EMAS. Mac'da tekshiruv hali o'tkazilmagan:
> Asad o'z Mac'ida `python3 --version`, `pytest -q` va `python -m src.repro` ni ishga tushirib, Mac ustunini to'ldiradi.

| # | Qadam | Buyruq | Vaqt (daq) | Natija | Izoh / issue |
|---|---|---|---|---|---|
| 1 | Repozitoriyni yuklab olish | git clone ... | 0,02 | ✅ | |
| 2 | Virtual muhit | python3 -m venv .venv | 0,04 | ✅ | |
| 3 | Kutubxonalar | pip install -r requirements.txt | 0,27 | ✅ | `-q` bilan, tez internet |
| 4 | Testlar | pytest -q | 0,14 | ✅ | 20 passed; `test_edge_cases.py` qo'shilgandan keyin 28 passed |
| 5 | Sintetik baholash | python -m src.evaluate --source synthetic | 0,06 | ✅ | score = 0.3253, u2i NDCG@10 = 0.1700, i2i NDCG@10 = 0.6877 |
| 6 | Takrorlanuvchanlik | python -m src.repro --save-env docs/qa_env.json | 0,10 | ✅ | REPRODUCIBLE, farq = 0.0000 (ruxsat 0.005) |
| 7 | .env va download bo'limi (faqat o'qish) | — | — | ✅ | tushunarli (ZAPUSK.md); izohlar pastda |

Jami (Claude serverida): buyruqlar taxminan 40 soniya oldi. Mac'da birinchi marta Python o'rnatish kerak bo'lsa, bu vaqt oshadi.

## Muhit va takrorlanuvchanlik

| | Etalon (ML engineer) | GitHub Actions (MLOps) | Claude serveri (Linux) | QA Mac (tekshirilmagan) |
|---|---|---|---|---|
| OS | Linux 6.18.44-fc-v819 | ubuntu-latest (Linux 7.0.0-1020-azure) | Linux 6.18.44-fc-v880 | macOS ... (to'ldirilishi kerak) |
| Python | 3.13.18 | 3.11.18 | 3.13.18 | |
| numpy / pandas / scikit-learn | 2.5.3 / 3.0.5 / 1.9.1 | 2.4.6 / 3.1.1 / 1.9.1 | 2.5.5 / 3.1.1 / 1.9.1 | |
| score (sintetik) | 0.3253 | 0.3253 | 0.3253 | |
| Bir ishga tushirish vaqti, s | — | 1,7 | 2,4 va 2,6 | |

GitHub Actions ma'lumoti: `tests` workflow, run 45692779467 (main, PR #24 birlashgandan keyin), natija: success,
20 passed, REPRODUCIBLE.

## Chekka holatlar (issue #17)

`tests/test_edge_cases.py`: 8 ta test, hammasi o'tdi.

| Holat | Natija |
|---|---|
| Tarixi yo'q yangi foydalanuvchi | 10 ta turli tavsiya oladi |
| Sarlavha/brend/rang/material bo'sh mahsulot | 10 ta o'xshash topiladi |
| Har bir event ikki marta | Tavsiyalar bor, takror yo'q |
| Mahsulot qatorlari ikki marta | O'xshashlarda takror yo'q |
| Bir nechta narx NaN | Xato yo'q, ro'yxatlar to'liq |
| Ko'rilgan mahsulotlar / mahsulotning o'zi | u2i va i2i ga tushmaydi |
| Ro'yxat uzunligi va rank | Aynan 10 ta turli mahsulot, rank 1..10 |
| Katalogda yo'q mahsulot (`product_id=123`) | Model uni jimgina tashlab ketadi (qator ham, xato ham yo'q) |

Oxirgi qator haqida: modelning o'zi jim, lekin `src/recommend.py` dagi `validate()` buni ushlaydi
("i2i covers N of M test items") va yozishdan oldin to'xtaydi, shuning uchun topshirish urinishi sarflanmaydi.
Demak jiddiy xavf yo'q. Faqat `--dry-run` ni topshirishdan oldin ishga tushirish kerak.

## Topilgan kamchiliklar (hujjatlar)

1. `README.md`, "Как устроена модель" bo'limi: hodisa og'irliklari (view 1, wishlist 2, cart 3, purchase 4) va
   30 kunlik so'nish ko'rsatilgan. `config.yaml` da hozir hammasi 1 va `half_life_days: 365` (run 43).
2. `ZAPUSK.md`: o'rnatish `t7_recsys.zip` va `~/Downloads/t7_recsys` bo'yicha yozilgan; GitHub'dan `git clone` varianti
   va parolsiz tekshiruvlar (`src.evaluate --source synthetic`, `src.repro`) yo'q.
3. `reports/REPORT.md`: 1, 2, 4, 5 va 7-bo'limlarda hali `TODO` bor (QA mas'uliyati emas, Zhenya'ga ma'lumot uchun).

## Xulosa
- Loyihani noldan ishga tushirish uchun jami taxminan 1 daqiqa kerak bo'ldi (Linux, tez internet).
- Natija etalon bilan Linux'da mos keldi (farq 0.0000, Python 3.11 va 3.13 da ham).
  macOS'da tekshiruv hali o'tkazilmagan, shuning uchun "boshqa kompyuterda ham ishlaydi" degan xulosa Mac natijasi qo'shilgach to'liq bo'ladi.
- Topilgan muammolar: kod xatosi topilmadi; hujjatlar bo'yicha 2 ta kamchilik (yuqorida).
- Tavsiya: README'dagi og'irliklarni `config.yaml` bilan tenglashtirish va ZAPUSK.md ga `git clone` hamda
  `python -m src.repro` ni qo'shish.
