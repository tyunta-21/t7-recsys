# T7 — Content-based tavsiya tizimi: hisobot

Jamoa: `4` · Yakuniy run_id: **43** (raund 2) · score: **0.1241** — status **excellent** (chegara 0.1239)

## 1. Katalog audit
<!-- sql/01_audit_catalog.sql, sql/02_audit_events.sql natijalari -->
| Ko'rsatkich | Qiymat |
|---|---|
| Mahsulotlar / yangi (test_items.is_new) | TODO |
| Brendsiz / rangsiz | TODO |
| Kategoriyalar / brendlar / ranglar | TODO |
| Test foydalanuvchilar: 0 / 1-3 / 4+ event | TODO |

Matn tozalash: o'/g' apostroflari birxillashtirildi, registr, kirill → lotin (`src/text.py`). Misollar: TODO.

## 2. Vektorlash usullari solishtirmasi
| Variant | i2i NDCG@10 | u2i NDCG@10 | score (offline) |
|---|---|---|---|
| TF-IDF so'z | TODO | | |
| BM25 so'z | TODO | | |
| TF-IDF so'z + char n-gram | TODO | | |
| Strukturaviy | TODO | | |
| Aralash (matn 0.4 / struktura 0.6, config) | TODO | | |
| + co-view gibrid | TODO | | |

## 3. Offline vs leaderboard

Raund 2: ma'lumotlar 2026-11-01 gacha, test 2026-11-02..11-15. Baseline 0.0716, o'tish 0.1033, a'lo 0.1239.
Har bir topshiriqda bitta-ikkita parametr o'zgartirildi; u2i va i2i alohida baholangani uchun har bir o'zgarish ta'sirini ajratib ko'rish mumkin.

| run_id | O'zgarish (oldingi run ga nisbatan) | u2i NDCG | i2i NDCG | score | Status |
|---|---|---|---|---|---|
| 36 | __baseline__ (kategoriya mashhurligi) | | | 0.0716 | baseline |
| 37 | content (TF-IDF + struktura) + co-view: u2i 1, i2i 0.5 | 0.0699 | 0.1368 | 0.0900 | below_pass |
| 38 | u2i co-view 0.5; i2i co-view 2, yangi mahsulotlarga mashhurlik 1 | 0.0746 | 0.1678 | 0.1025 | below_pass |
| 39 | u2i co-view 0.25; i2i co-view 4 | 0.0770 | 0.1719 | 0.1055 | pass |
| 40 | u2i half-life 30 → 7 kun; i2i mashhurlik 0.3 | 0.0630 | 0.1860 | 0.0999 | below_pass |
| 41 | u2i half-life 90 kun; i2i mashhurlik 0.6 | 0.0817 | 0.1925 | 0.1150 | pass |
| 42 | u2i half-life 365 kun; i2i mashhurlik 1.2 | 0.0822 | 0.1936 | 0.1156 | pass |
| **43** | **profil uchun barcha event og'irligi = 1; u2i co-view o'chirildi** | **0.0934** | **0.1959** | **0.1241** | **excellent** |

Xulosalar:
- **Offline baholash leaderboard bilan to'liq mos emas.** Dastlab offline i2i (0.22) real natijadan (0.137) ancha yuqori edi:
  test_items ning 38 % i yangi mahsulotlar (247 / 647), ularda co-view tarixi yo'q. Offline tanlovda yangi mahsulotlar ulushi
  real raund bilan tenglashtirildi va i2i yangi / eski bo'yicha alohida hisoblandi.
- **Metrika og'irliklari va model og'irliklari aralashib ketmasligi kerak.** Bir paytda offline relevance og'irliklari
  model sozlamasidan olinardi va parametr o'zgarsa, "chizg'ich" ham o'zgarardi; bu tuzatildi (`EVAL_WEIGHTS`).
- **i2i:** co-view gibridi va mashhurlik eng katta o'sishni berdi (0.137 → 0.196); yangi mahsulotlar uchun faqat kontent + mashhurlik.
- **u2i:** foydalanuvchining butun tarixi muhim (qisqa xotira yomonlashtirdi), xarid va savat ko'rishdan kuchliroq og'irlik
  olmasligi kerak — ehtimol, sotib olingan mahsulot turiga qiziqish xaridan keyin pasayadi.
- Kunlik limit (10) sababli parametrlar avval offline `--sweep` bilan saralandi, keyin faqat eng yaxshilari topshirildi.

## 4. Cold-start strategiyasi va natijasi
- Cold foydalanuvchilar: segment (jins) mashhurligi va umumiy mashhurlik.
- Yangi mahsulotlar: kategoriya o'rtacha mashhurligi × koeffitsient, top-10 da kvota.
- Test (`offline.hide_items_frac=0.1`): u2i_recall_new_items = TODO.

## 5. i2i namunalari (5 ta mahsulot)
| Mahsulot | O'xshash top-5 | Izoh |
|---|---|---|
| TODO | | |

## 6. Xulosa va yakuniy run
Yakuniy model: matn (TF-IDF so'z + char n-gram) va struktura (kategoriya, brend, rang, jins, material, narx segmenti) vektorlari,
i2i da co-view gibridi va mashhurlik, u2i da butun tarix bo'yicha profil + mashhurlik + yangi mahsulotlar kvotasi.
Run 43: score 0.1241 (baseline 0.0716 dan +73 %), status excellent. Sozlamalar `config.yaml` da, qayta ishga tushirish:
`python -m src.recommend --run-name <nom> --score`.

## 7. Xatolar tahlili: model qayerda zaif

> TODO (Analitik, issue #15). Ma'lumot: `python -m src.error_analysis` → `reports/error_analysis/*.csv`.
> 1–2 grafik (`reports/figures/xatolar_*.png`) va 3–4 xulosa: tarixi kam foydalanuvchilar, yangi va eski mahsulotlar,
> eng zaif kategoriyalar, `i2i_worst.csv` dagi 2–3 misol. Har bir xulosaga bitta yaxshilash g'oyasi.

## 8. Takrorlanuvchanlik

`python -m src.repro` sintetik ma'lumotda modelni ikki marta hisoblaydi va `reports/repro_reference.json` bilan solishtiradi
(ruxsat etilgan farq 0.005). To'liq jadval: `docs/QA_CHECKLIST.md`, muhit: `docs/qa_env.json`.

| | Etalon (ML engineer) | GitHub Actions | Claude serveri (Linux) |
|---|---|---|---|
| OS | Linux 6.18.44 | ubuntu-latest | Linux 6.18.44 |
| Python | 3.13.18 | 3.11.18 | 3.13.18 |
| numpy / pandas / scikit-learn | 2.5.3 / 3.0.5 / 1.9.1 | 2.4.6 / 3.1.1 / 1.9.1 | 2.5.5 / 3.1.1 / 1.9.1 |
| score (sintetik) | 0.3253 | 0.3253 | 0.3253 |
| Bir ishga tushirish, s | n/a | 1.7 | 2.4 / 2.6 |

Natija: ikki ishga tushirish bir xil, etalondan farq 0.0000, javob `REPRODUCIBLE`. Python 3.11 va 3.13 hamda numpy/pandas
versiyalari turlicha bo'lsa ham score bir xil chiqdi. macOS'da tekshiruv hali o'tkazilmagan, natijasi QA tomonidan qo'shiladi.
