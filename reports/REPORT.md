# T7 — Content-based tavsiya tizimi: hisobot

Jamoa: `4` · Yakuniy run_id: **46** (raund 2) · score: **0.1292** — status **excellent** (chegara 0.1239)

## 1. Katalog audit

Manba — jamoa yuklagan 2-raund keshi (`as_of=2026-11-01`). Tafsilotlar `reports/audit/` papkasida.

| Ko'rsatkich | Qiymat |
|---|---:|
| Katalog mahsulotlari / foydalanuvchilar | 6 258 / 11 627 |
| i2i test mahsulotlari / yangi | 647 / 247 (38.2%) |
| Katalogda event tarixi yo'q | 252 |
| Kategoriyalar / brendlar / ranglar | 15 / 40 / 9 |
| Brendsiz / rangsiz / materialsiz | 0 / 304 / 917 |
| Narxi bo'sh yoki 0 dan kichik yoki teng | 0 |
| Takroriy sarlavhalar / shu guruhlardagi mahsulotlar | 1 139 / 2 482 |
| Test foydalanuvchilari — 0 / 1–3 / 4+ event | 0 / 88 / 4 556 |
| View / add_to_cart / purchase | 520 252 / 46 678 / 13 931 |

Bir xil sarlavha mahsulotlar dublikat ekanini o'zi tasdiqlamaydi. Rang 4.9%, material 14.7% mahsulotda bo'sh. Cold foydalanuvchilar (uchtagacha event) test ro'yxatining 1.9 foizini tashkil etadi. Eventlarning 89.6 foizi ko'rish.

Normalizatsiya sinovida `O‘zbekiston` → `o'zbekiston` va `Қора кўйлак` → `qora ko'ylak`. Keshdagi sarlavhalar kichik harfga o'tkazish va chekka bo'shliqlarni olishdan keyin normalizatsiya bilan bir xil chiqdi. Brend, rang, material, jins va kategoriyada normalizatsiya birlashtiradigan yozilish guruhlari topilmadi.

![Kategoriyalar](figures/kategoriyalar.png)
![Eventlar](figures/eventlar.png)

**Xulosalar (Analitik):**

1. Kategoriyalar bo'yicha mahsulotlar deyarli teng taqsimlangan: eng kattasi soat (465 ta), eng kichigi aksessuar (371 ta), farq atigi 1,25 baravar.
2. Eventlar keskin nomutanosib: 520 252 ta ko'rishga atigi 13 931 ta xarid to'g'ri keladi (~37 baravar kam), qo'shishdan xaridga o'tishda ham yo'qotish ~3,4 baravar.
3. Narx kategoriyalar orasida juda farq qiladi: median narx noutbukda 6 782 000, aksessuarda 92 000 so'm (~74 baravar), shuning uchun narx o'xshashligi faqat kategoriya ichida ma'noli.

### Auditni qayta bajarish

Repo ildizida `requirements.txt` dagi paketlarni o'rnating. Jamoa tasdiqlagan keshni `data/cache/` ga joylang va `meta.json` orqali raund hamda `as_of` sanasini tekshiring. Real audit uchun `T7_SOURCE` o'zgaruvchisi o'rnatilmagan bo'lishi kerak.

```sh
python -m jupyter nbconvert --to notebook --execute notebooks/data_engineer.ipynb --output-dir data/cache --output data_engineer_executed.ipynb --ExecutePreprocessor.timeout=1800
```

Bloknot audit CSV'larini `reports/audit/` ga yozadi. Cold-start va vektorlash jadvallari bajarilgan bloknotda chiqadi. Bajarilgan bloknot hamda xom kesh lokal saqlanadi.

## 2. Vektorlash usullari solishtirmasi

Barcha variantlar 2-raund keshi, 2026-10-19–2026-11-01 offline oynasi va bir xil seed bilan hisoblandi. Kontent variantlarida i2i co-view va mashhurlik hamda u2i co-view o'chirildi. u2i mashhurligi va yangi mahsulot kvotasi barcha variantlarda saqlandi.

| Variant | i2i NDCG@10 | u2i NDCG@10 | Offline score |
|---|---:|---:|---:|
| TF-IDF so'z | 0.17364 | 0.05667 | 0.09177 |
| BM25 so'z | 0.17116 | 0.05732 | 0.09148 |
| TF-IDF char n-gram | 0.18311 | 0.05927 | 0.09642 |
| TF-IDF so'z + char n-gram | 0.18926 | 0.06115 | 0.09958 |
| Strukturaviy | 0.19853 | 0.05924 | 0.10103 |
| Aralash matn + struktura | 0.21104 | 0.06321 | 0.10756 |
| Yakuniy konfiguratsiya | 0.32185 | 0.06321 | 0.14080 |

- Kontent variantlari orasida matn + struktura eng yuqori u2i (0.06321) va i2i (0.21104) NDCG@10 berdi.
- Faqat strukturaviy belgilar i2i'da matn variantlaridan yuqori natija berdi, u2i'da esa so'z + char modeli yuqoriroq.
- Yakuniy konfiguratsiya i2i co-view va mashhurlik signallari bilan i2i NDCG@10 ni 0.32185 gacha oshirdi. u2i natijasi 0.06321 bo'lib qoldi.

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
| 43 | profil uchun barcha event og'irligi = 1; u2i co-view o'chirildi | 0.0934 | 0.1959 | 0.1241 | excellent |
| 44 | run 43 + u2i ko'rilgan mahsulotlarni qaytarish (`exclude_seen=false`) | 0.0329 | 0.1959 | 0.0818 | below_pass |
| 45 | run 44 + i2i: 2-hop 2, narx 0.3, kategoriya 0.3, alpha 0.7 | 0.0329 | 0.2128 | 0.0869 | below_pass |
| **46** | **run 43 + faqat i2i sozlamalari (run 45 dagi)** | **0.0934** | **0.2128** | **0.1292** | **excellent** |

Xulosalar:
- **Offline baholash leaderboard bilan to'liq mos emas.** Dastlab offline i2i (0.22) real natijadan (0.137) ancha yuqori edi:
  test_items ning 38 % i yangi mahsulotlar (247 / 647), ularda co-view tarixi yo'q. Offline tanlovda yangi mahsulotlar ulushi
  real raund bilan tenglashtirildi va i2i yangi / eski bo'yicha alohida hisoblandi.
- **Metrika og'irliklari va model og'irliklari aralashib ketmasligi kerak.** Bir paytda offline relevance og'irliklari
  model sozlamasidan olinardi va parametr o'zgarsa, "chizg'ich" ham o'zgarardi; bu tuzatildi (`EVAL_WEIGHTS`).
- **i2i:** co-view gibridi va mashhurlik eng katta o'sishni berdi (0.137 → 0.196); yangi mahsulotlar uchun faqat kontent + mashhurlik.
- **u2i:** foydalanuvchining butun tarixi muhim (qisqa xotira yomonlashtirdi), xarid va savat ko'rishdan kuchliroq og'irlik
  olmasligi kerak — ehtimol, sotib olingan mahsulot turiga qiziqish xaridan keyin pasayadi.
- **Score = 0.7·u2i + 0.3·i2i** (run 43–46 bo'yicha tekshirildi), shuning uchun u2i dagi o'zgarish uch baravar og'irroq.
- **Ko'rilgan mahsulotlarni qaytarish u2i ni buzdi** (0.0934 → 0.0329): offline'da "qaytishlar bilan" haqiqat 0.104 ko'rsatgan edi,
  lekin real metrika qaytishlarni hisoblamaydi. Offline haqiqat tanlovi xulosani teskari qilishi mumkin.
- **i2i sozlamalari offline'dan real'ga o'tdi** (0.1959 → 0.2128): narx, kategoriya, qo'shnilar co-view'i va alpha 0.7.
- Kunlik limit (10) sababli parametrlar avval offline `--sweep` bilan saralandi, keyin faqat eng yaxshilari topshirildi.

## 4. Cold-start strategiyasi va natijasi

Cold foydalanuvchilar uchun model segment (jins) va umumiy mashhurlikdan foydalanadi. Yangi mahsulotlar uchun kategoriya bo'yicha mashhurlik bahosi va u2i top-10 kvotasi ishlatiladi.

Offline oyna 2026-10-19–2026-11-01. Train tarixiga ega mahsulotlarning 10 foizi tasodifiy tanlanib, train eventlari yashirildi. Ikki variantda seed, ajratilgan davr va boshqa parametrlar bir xil. Yangi mahsulot Recall@10 metrikasi train tarixisiz, yangi deb belgilangan yoki tajribada tarixi yashirilgan mahsulotlarni qamrab oladi.

| Kvota | Offline score | u2i NDCG@10 | Yangi mahsulot Recall@10 | Cold user Recall@10 | Tavsiyalarda yangi mahsulot ulushi |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.12787 | 0.05728 | 0.00059 | 0.01470 | 0.07% |
| 1 | 0.12960 | 0.05976 | 0.04606 | 0.01238 | 10.01% |

- Bitta yangi mahsulot kvotasi yangi mahsulotlar Recall@10 ko'rsatkichini 0.06% dan 4.61% gacha oshirdi.
- Umumiy offline ball 0.12787 dan 0.12960 gacha ko'tarildi.
- Cold foydalanuvchilar Recall@10 ko'rsatkichi 1.47% dan 1.24% gacha tushdi. Kvotaning ta'sirini ushbu segmentda alohida kuzatish kerak.

## 5. i2i namunalari (5 ta mahsulot)
| Mahsulot | O'xshash top-5 | Izoh |
|---|---|---|
| sport soat Brand39 pushti (755k) | Brand30 pushti 765k; Brand34 ko'k 1 152k; Brand28 pushti 655k; Brand39 pushti 807k; Brand37 jigarrang 1 060k | Kategoriya to'g'ri. Eng yaqin mahsulot (bir xil brend va rang, narx +7%) faqat 4-o'rinda; 2- va 5-o'rinlarda boshqa rang va narx 53% va 40% yuqori. |
| zamonaviy ko'ylak Brand10 qizil (138k) | Brand10 kulrang 134k; Brand10 yashil 199k; Brand10 oq 80k; Brand10 yashil 151k; Brand02 qizil 84k | Kategoriya va brend to'g'ri (5 tadan 4 tasi Brand10), lekin rang mos emas: Brand10 qizil faqat 8–9-o'rinda. Narx 42% arzondan 44% qimmatgacha. |
| yangi smartfon Brand03 (2 090k) | Brand03 3 855k; Brand03 oq 4 968k; Brand03 oq 2 608k; Brand03 3 092k; Brand03 ko'k 2 382k | Kategoriya va brend to'g'ri, lekin narx farqi katta: 1- va 2-o'rinda +84% va +138%. Narxi eng yaqin mahsulotlar (2 382k, 2 086k) 5–6-o'rinda. Smartfon narxi 771k dan 8 899k gacha, shuning uchun xato sezilarli. |
| qulay idish Brand07 qizil (238k) | Brand07 qora 205k; Brand06 qizil 199k; Brand07 qora 146k; Brand07 qizil 424k; Brand07 qizil 209k | Top-5 yaxshi: hammasi idish, brend yoki rang mos. Xato 8-o'rinda: klassik choyshab Brand07 qizil — boshqa kategoriya, brend va rang mos kelgani uchun tushgan bo'lishi mumkin. 4-o'rinda narx +78%. |
| premium parfyum Brand32 yashil (500k) | Brand32 yashil 348k; Brand32 yashil 304k; Brand32 oq 761k; Brand28 yashil 430k; Brand25 ko'k 494k | Kategoriya to'g'ri. 1- va 2-o'rinda bir xil sarlavha, faqat narx farq qiladi: ehtimol dublikat (auditda 1 139 takroriy sarlavha guruhi). 3-o'rinda narx +52%. 9–10-o'rinda rangsiz va boshqa brend (Brand27, Brand34). |

Narxlar ming so'mda (k). Umumiy xulosa: kategoriya deyarli hamma joyda to'g'ri (top-10 da bitta istisno), asosiy zaiflik — rang va narx mosligi.

## 6. Xulosa va yakuniy run
Yakuniy model: matn (TF-IDF so'z + char n-gram) va struktura (kategoriya, brend, rang, jins, material, narx segmenti) vektorlari,
i2i da co-view gibridi va mashhurlik, u2i da butun tarix bo'yicha profil + mashhurlik + yangi mahsulotlar kvotasi.
Run 46: score 0.1292 (baseline 0.0716 dan +80 %), status excellent (u2i 0.0934, i2i 0.2128).
u2i run 43 dagidek; i2i ga narx (0.3), kategoriya (0.3), qo'shnilar co-view'i (2-hop 2) va `coview_alpha` 0.7 qo'shildi. Sozlamalar `config.yaml` da, qayta ishga tushirish:
`python -m src.recommend --run-name <nom> --score`.

## 7. Xatolar tahlili: model qayerda zaif

![Xatolar tarix](figures/xatolar_tarix.png)
![Xatolar kategoriya](figures/xatolar_kategoriya.png)

1. Yangi foydalanuvchilar. Tarixi yo'q foydalanuvchilarda NDCG 0.0086, tarixi 51+ bo'lganlarda 0.072 (8 baravar farq). Sabab: profil bo'sh, content-based model hech narsaga tayana olmaydi. Ular 8.7% → ularga segment bo'yicha mashhur mahsulotlarni ko'proq berish mumkin.
2. Tarix ko'paysa sifat oshadi. NDCG 1–3 ta harakatda 0.021, 11–50 da 0.069. Foydalanuvchilarning 84% da tarix 11+ bo'lgani uchun umumiy natija yaxshi.
3. Yangi mahsulotlar. i2i NDCG yangilarda 0.287, eskilarida 0.329. Sabab: yangi mahsulotda ko-view yo'q, faqat sarlavha va belgilar bor. Ular 17% → sarlavhaga ko'proq vazn berish mumkin.
4. Eng zaif kategoriya: noutbuk (NDCG 0.279, eng yaxshisi kosmetika 0.415). i2i_worst.csv: model ko'pincha bir xil brendni beradi, odamlar esa boshqa brendlarni solishtiradi → brend vaznini kamaytirish mumkin.


5. Yangi mahsulotlarda mashhurlik aralashadi. i2i_worst.csv: uchta yangi mahsulotda (shim, noutbuk, quloqchin) top-3 ga bir xil "kundalik soat Brand34 ko'k" tushgan, ya'ni boshqa kategoriyadagi soat. Sabab: yangi mahsulotda tarix yo'q va mashhurlik signali ustun keladi → yangi mahsulotlar uchun kategoriya filtrini qattiqroq qilish mumkin.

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
versiyalari turlicha bo'lsa ham score bir xil chiqdi. macOS va Windows'da tekshiruv o'tkazilmagan.
