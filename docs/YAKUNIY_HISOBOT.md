# T7 — Tavsiya tizimi: yakuniy hisobot

Yangilangan: 2026-12-14. Hisobotdagi raqamlar universitet bazasidan (`eval.results`, `ml.model_runs`), MLflow'dan va repodagi noutbuklardan olingan.

## 1. Qisqacha

| | Natija |
|---|---|
| Vazifa | Onlayn do'kon uchun 2 xil tavsiya: **u2i** (foydalanuvchiga 10 ta tovar) va **i2i** (har bir tovarga 10 ta o'xshash tovar) |
| Metrika | `score = 0.7 · nDCG@10(u2i) + 0.3 · nDCG@10(i2i)` |
| Model | Gibrid content-based model (v7): TF-IDF/BM25 + strukturaviy belgilar + co-view + mashhurlik |
| Eng yaxshi natija (raund 2) | Run 46: **0.1292**, baseline 0.0716 dan +80%, status **excellent** |
| Bugungi natija (raund 123) | Run 290: **0.1233**, baseline 0.0680 dan +81%, status **excellent** |
| Etalon yechim (raund 123) | 0.1008, status pass. Biznikidan 22% past |
| MLOps | MLflow (tajribalar tarixi) + Airflow DAG (pipeline), Docker'da bitta buyruq bilan ishga tushadi |
| CI | GitHub Actions: pytest, noutbuklarni bajarish, Docker build |

## 2. Ma'lumotlar

| | Raund 51 (11-dekabr sinovi) | Raund 123 (bugun) |
|---|---:|---:|
| Tovarlar | 7 035 | 8 142 |
| Hodisalar (view / add_to_cart / purchase) | 783 957 | 1 110 603 |
| Test foydalanuvchilar | 5 038 | 5 508 |
| Test tovarlar | 625 | 589 |

Raund 2 da test tovarlarning 38% i yangi tovarlar edi (647 tadan 247 tasi).

Ma'lumotlar har bir raundda yangilanadi. Pipeline uni `src.download` orqali bazadan oladi va `data/cache/` ga saqlaydi.
Auditda topilgan muammolar (takroriy sarlavhalar, brend va rangning turlicha yozilishi, kirill va lotin aralashmasi)
`src/text.py` dagi normallashtirish bilan tuzatildi.

## 3. Ishlatilgan modellar va usullar

Neyron tarmoq ishlatilmadi. Model klassik ML va IR (axborot qidirish) usullaridan iborat, hammasi `src/` da:

| # | Usul | Nima uchun kerak | Fayl |
|---|---|---|---|
| 1 | **TF-IDF / BM25** (so'z va belgi n-gram) | Tovar nomidan matn vektori | `src/vectors.py` |
| 2 | **One-hot strukturaviy belgilar** | Kategoriya, brend, narx oralig'i, rang, gender, material | `src/vectors.py` |
| 3 | **Kosinus o'xshashlik** | Tovar va tovar o'xshashligi: 0.4 × matn + 0.6 × struktura | `src/models.py` |
| 4 | **Co-view (item-based CF)** | Bir sessiyada birga ko'rilgan tovarlar. Yangi tovarlar uchun 2-hop varianti | `src/models.py` |
| 5 | **Foydalanuvchi profili** | Hodisalar vazni bo'yicha profil, o'xshashlik matritsasiga ko'paytiriladi | `src/profiles.py` |
| 6 | **Mashhurlik (popularity)** | Tarixi yo'q (cold) foydalanuvchilar uchun. Yangi tovarlarga mashhurlik o'xshash tovarlardan olinadi | `src/profiles.py` |
| 7 | **Yangi tovar kvotasi** | u2i tavsiyalarning 10% i yangi tovarlarga ajratilgan | `src/models.py` |

- **i2i** = 3 (kontent) + 4 (co-view) + mashhurlik
- **u2i** = 5 (profil) + 6 (mashhurlik) + 7 (kvota). Foydalanuvchi oldin ko'rgan tovarlar tavsiyaga qo'shilmaydi.

Kodda yana bitta variant bor: sentence-transformers embedding (`item_vector.w_emb`). U yakuniy config'da o'chirilgan (`w_emb = 0`).

## 4. Nega aynan shu model: variantlar solishtirmasi

Bugungi raund 123 ma'lumotida offline baholash qilindi (`notebooks/03_evaluation.ipynb`). Oxirgi 14 kun yashirilib, test sifatida ishlatildi:

| Variant | i2i nDCG | u2i nDCG | Offline score |
|---|---:|---:|---:|
| TF-IDF so'z | 0.187 | 0.054 | 0.0937 |
| BM25 so'z | 0.187 | 0.055 | 0.0942 |
| TF-IDF belgi n-gram | 0.182 | 0.058 | 0.0949 |
| TF-IDF so'z + belgi | 0.187 | 0.059 | 0.0978 |
| Faqat strukturaviy | 0.177 | 0.059 | 0.0942 |
| Matn + struktura | 0.194 | 0.064 | 0.1032 |
| **Yakuniy (+ co-view, mashhurlik)** | **0.302** | **0.064** | **0.1356** |

Xulosalar:
- Matnning o'zi ham, strukturaning o'zi ham yetarli emas. Ikkalasi birga ishlatilganda eng yaxshi kontent natija chiqadi (0.1032).
- Eng katta o'sishni **co-view** berdi: i2i 0.194 dan 0.302 gacha oshdi. Odamlar birga ko'radigan tovarlar faqat matnga qarab topiladigan o'xshashlikdan kuchliroq signal.
- BM25 va TF-IDF deyarli bir xil natija berdi.
- Raund 2 dagi `reports/REPORT.md` §2 da ham xuddi shu tartib chiqqan edi. Demak, xulosa barqaror.

## 5. Topshiriqlar tarixi (rasmiy leaderboard)

| Run | Raund | Model | O'zgarish | u2i | i2i | Score | Status |
|---|---|---|---|---:|---:|---:|---|
| 36 | 2 | baseline | kategoriya mashhurligi | — | — | 0.0716 | baseline |
| 37 | 2 | content_v1 | TF-IDF + struktura + co-view | 0.070 | 0.137 | 0.0900 | below_pass |
| 38 | 2 | content_v2 | co-view vaznlari | 0.075 | 0.168 | 0.1025 | below_pass |
| 39 | 2 | content_v3 | i2i co-view 4 | 0.077 | 0.172 | 0.1055 | pass |
| 40 | 2 | content_v4 | qisqa xotira (7 kun) | 0.063 | 0.186 | 0.0999 | below_pass |
| 41 | 2 | content_v5 | xotira 90 kun | 0.082 | 0.193 | 0.1150 | pass |
| 42 | 2 | content_v6 | xotira 365 kun | 0.082 | 0.194 | 0.1156 | pass |
| 43 | 2 | content_v7 | hodisa vaznlari = 1 | 0.093 | 0.196 | 0.1241 | excellent |
| 44 | 2 | content_v10_seen | ko'rilganlarni qaytarish | 0.033 | 0.196 | 0.0818 | below_pass |
| 45 | 2 | content_v13_combo | + i2i sozlamalari | 0.033 | 0.213 | 0.0869 | below_pass |
| **46** | 2 | **content_v14_i2i** | **v7 + i2i sozlamalari** | **0.093** | **0.213** | **0.1292** | **excellent** |
| **290** | **123** | **mlflow_v7** | **yangi ma'lumot, MLflow/Airflow orqali** | **0.087** | **0.208** | **0.1233** | **excellent** |

Tarixdan olingan saboqlar:
- **Foydalanuvchining butun tarixi muhim.** 7 kunlik xotira natijani tushirdi (0.0999), 365 kunlik xotira esa oshirdi (0.1156).
- **Ko'rilgan tovarlarni qayta tavsiya qilish u2i'ni buzdi** (0.093 dan 0.033 ga). Rasmiy metrika qaytishlarni hisoblamaydi.
- **i2i uchun** narx, kategoriya, 2-hop co-view va `alpha = 0.7` sozlamalari yordam berdi (0.196 dan 0.213 gacha).
- Kunlik limit 10 ta bo'lgani uchun har bir g'oya avval offline tekshirildi, rasmiy baholashga faqat eng yaxshilari topshirildi.

## 6. Bizniki boshqa modellar bilan solishtirganda (raund 123)

| Model | Score | u2i nDCG | i2i nDCG | Baseline'dan yaxshi | Status |
|---|---:|---:|---:|---:|---|
| Baseline (kategoriya mashhurligi) | 0.0680 | 0.037 | 0.140 | 0% | baseline |
| Etalon (mentor yechimi) | 0.1008 | 0.077 | 0.155 | +48% | pass |
| **Bizniki (run 290)** | **0.1233** | **0.087** | **0.208** | **+81%** | **excellent** |

Bizniki etalondan ikkala qismda ham yaxshi chiqdi. Ayniqsa i2i'da farq katta: 0.208 ga qarshi 0.155. Buning sababi co-view gibridi va yangi tovarlar uchun 2-hop co-view.

Run 290 ning raw score'i run 46 dan biroz past (0.1233 va 0.1292). Lekin bu boshqa raund, test foydalanuvchilari ham, baseline ham boshqa. To'g'ri solishtirish baseline'dan yaxshilanish bo'yicha bo'ladi, unda ikkalasi bir xil: +80% va +81%.

## 7. Model qayerda zaif (xatolar tahlili, raund 123)

| Segment | u2i nDCG |
|---|---:|
| Tarixi yo'q foydalanuvchilar (344 ta) | 0.008 |
| 1–3 hodisa | 0.027 |
| 4–10 hodisa | 0.041 |
| 11–50 hodisa | 0.064 |
| 51+ hodisa | 0.073 |

- **Cold-start eng zaif joy.** Tarixi yo'q foydalanuvchilarga faqat mashhur tovarlar beriladi.
- **i2i yangi tovarlar uchun ham yaxshi ishlaydi:** nDCG yangi tovarlarda 0.327, eskilarida 0.298. Bu 2-hop co-view samarasi.
- Ba'zi tovarlarda bizning tavsiyalar bir xil brend va bir xil kategoriyadan chiqadi, foydalanuvchilar esa boshqa kategoriyalarni ham birga ko'radi.

## 8. MLOps: pipeline, MLflow, Airflow

```
check_db → download → offline_eval → build (dry run + CSV) → write_gate → write_run (+score)
```

- **Airflow DAG** (`airflow/dags/t7_recsys.py`): yuqoridagi qadamlarni ketma-ket bajaradi. Standart holatda `write = false`, shuning uchun kvota tasodifan sarflanmaydi.
- **MLflow** (`src/tracking.py`): har bir run'ning parametrlari (`config.yaml`), metrikalari va bazadagi `run_id` si (`db_run_id` tegi) saqlanadi.
- **Ishga tushirish** (Docker Desktop, Tailscale va `.env` kerak): `docker compose -f airflow/docker-compose.yaml up -d --build`. Shundan keyin MLflow http://localhost:5000 da, Airflow http://localhost:8080 da ochiladi. To'liq yo'riqnoma `docs/MLOPS.md` da.
- **Tizim real-time emas, batch.** Tavsiyalar har bir raund uchun bir marta hisoblanib, `ml.recs_u2i` va `ml.recs_i2i` jadvallariga yoziladi.

## 9. Noutbuklar

| Noutbuk | Mazmuni |
|---|---|
| `notebooks/data_engineer.ipynb` | Ma'lumotlar auditi, normallashtirish |
| `notebooks/validation.ipynb` | Offline validatsiya, cold-start, vektorlash |
| `notebooks/02_model.ipynb` | Model qadamma-qadam: vektorlar, u2i, i2i, format tekshiruvi |
| `notebooks/03_evaluation.ipynb` | nDCG@10, xatolar tahlili, variantlar solishtirmasi |
| `notebooks/04_submission.ipynb` | Rasmiy yozish va score (standart holatda o'chirilgan) |

Noutbuklar `src/` dagi kodni chaqiradi. Shuning uchun noutbuk natijasi rasmiy pipeline natijasi bilan bir xil chiqadi.
CI barcha noutbuklarni har bir push'da sintetik ma'lumotda bajarib tekshiradi.

## 10. Keyingi qadamlar (agar vaqt bo'lsa)

- Cold-start: ro'yxatdan o'tgan foydalanuvchining hududi va jinsi bo'yicha segment mashhurligi.
- Sentence embedding'ni (`w_emb = 0.3`) offline sinab ko'rish.
- i2i'da narx va rang mosligini kuchaytirish (`reports/REPORT.md` §5).
