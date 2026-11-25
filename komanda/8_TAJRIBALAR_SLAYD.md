# T7 · Слайды «Эксперименты» для защиты (Zhenya + Data engineer)

> Это 3 готовых слайда для презентации из `5_TAQDIMOT.md`, их можно вставить после слайда 7 («Topshiriqlar tarixi»).
> Текст слайдов на узбекском, как и вся презентация. Под каждым слайдом есть заметка для выступающего на русском.
> Цифры взяты из реальных сдач (round 2) и офлайн-прогонов 24–25.11. Не округляйте их «в лучшую сторону».

**Как читать цифры.** Офлайн-проверка — это последние 14 дней скачанных данных, лимит она не тратит. Реальная сдача — это `eval.score_run`.
Офлайн i2i завышен: офлайн 0.32, а в реальности 0.196. Поэтому офлайн нужен, чтобы **сравнивать варианты между собой**,
а финальное слово всегда за реальной сдачей.

---

## Slayd A. Nimalarni sinab ko'rdik (gipoteza → tekshiruv → natija)

| Gipoteza | Qanday tekshirdik | Natija |
|---|---|---|
| Co-view (birga ko'rilgan) i2i ni kuchaytiradi | real: i2i.w_coview 0.5 → 4 (run 37–39) | ✅ i2i 0.137 → 0.172 |
| Mashhurlik yangi mahsulotlarga yordam beradi | real: i2i.w_pop 0 → 1.2 (run 40–42) | ✅ i2i 0.172 → 0.194 |
| Foydalanuvchi didi uzoq vaqt saqlanadi | real: half_life 7 / 90 / 365 kun | ✅ 365 eng yaxshi, 7 kun yomon (u2i 0.063) |
| Barcha event turlari teng muhim (+ u2i co-view o'chirildi) | real: run 43, ikki o'zgarish birga | ✅ u2i 0.082 → 0.093, **0.1241 — excellent** (qaysi biri ko'proq ta'sir qilgani alohida tekshirilmagan) |
| Oxirgi sessiya qiziqishi muhim | offline: u2i.w_recent 0.1–0.5 | ❌ bazadan past (0.1408 → 0.1350…0.1402) |
| Mashhurlik oynasi, co-view parametrlari | offline: pop_days 7/14/60, w_coview 6/8 | ❌ yutuq yo'q (eng yaxshisi 0.140826 ≈ baza) |
| Odamlar ko'rgan mahsulotiga qaytadi | offline: u2i.exclude_seen=false | ✅ u2i 0.063 → 0.104 (*boshqa haqiqat bilan*, pastga qarang) |
| i2i: narx, kategoriya, qo'shnilar co-view'i | offline, bittadan | ✅ narx 0.3: 0.1437; kategoriya 0.3: 0.1430; 2-hop 2: 0.1426; alpha 0.7: 0.1413 |
| i2i: yangi sessiyalar og'irroq, mashhurlarga jarima | offline: half_life 30, alpha 0.3–0.4 | ❌ bazadan past (0.1391, 0.1396) |
| Narx bonusi qanchalik katta bo'lsa yaxshi | offline: w_price 0.5 / 0.8 | ❌ 0.3 dan yomon |
| Sovuq foydalanuvchilarga alohida signal | offline: cold co-view / pop / trend / kategoriya | ➖ +0.00005, shovqin darajasida |

> **Заметка для выступающего.** Каждая строка — это одна гипотеза и одна проверка. Мы честно показываем и то, что не сработало:
> это доказывает, что веса подобраны экспериментом, а не угаданы. Сначала проверяли офлайн (бесплатно),
> в реальную сдачу шло только то, что выигрывало офлайн хотя бы на 0.002.

---

## Slayd B. Nega shunday chiqdi

- **Co-view va mashhurlik matndan kuchliroq.** Mahsulot tavsifi qisqa (faqat sarlavha va belgilar), odamlarning xatti-harakati esa ko'proq ma'lumot beradi.
  Shuning uchun gibrid: kontent + co-view + mashhurlik.
- **Uzoq profil yaxshi, oxirgi sessiya yomon.** Foydalanuvchilarda event kam, bitta sessiya — tasodifiy shovqin; 365 kunlik profil barqarorroq.
- **Event vaznlari 1/1/1 yaxshiroq (ehtimol).** Xaridlar juda kam; ularga katta vazn bersak, profil bir-ikki mahsulotga "yopishib" qoladi.
  Run 43 da u2i co-view ham o'chirilgan, shuning uchun bu ikki sabab birga ta'sir qilgan.
- **Ko'rilgan mahsulotlar.** Marketplace'da odamlar bir mahsulotga qayta-qayta qaytadi. Ammo bu metrika qaytishlarni hisoblaydimi —
  faqat real topshiriq ko'rsatadi (offline'da bu ikki xil "haqiqat" bilan o'lchanadi).
- **Narx va kategoriya i2i ga yordam beradi.** "O'xshash mahsulot" odatda o'sha kategoriyada va o'xshash narxda bo'ladi; lekin bonus katta bo'lsa,
  hamma tavsiyalar bir xil narxga yopishadi (0.5 va 0.8 yomonroq).
- **Sovuq foydalanuvchilar.** Ular atigi ~10 %, ularga allaqachon segment mashhurligi beriladi, shuning uchun qo'shimcha signal deyarli ta'sir qilmadi.

> **Заметка для выступающего.** Здесь объясняем «почему», а не повторяем цифры. Важная честная оговорка:
> офлайн-цифры для «просмотренных товаров» считались по другой офлайн-истине, где возвраты к товарам тоже засчитываются (`offline.truth_include_seen=true`).
> Базу 0.1408 считали по обычной истине. Поэтому 0.1743 и 0.1408 **нельзя напрямую сравнивать**,
> ответ даст только реальная сдача `content_v13_combo`.

---

## Slayd C. Yakun

| | Offline score | Real score | u2i | i2i | Holat |
|---|---|---|---|---|---|
| Baseline (o'qituvchi) | — | 0.0716 | — | — | — |
| Run 37 (birinchi gibrid) | — | 0.0900 | 0.0699 | 0.1368 | |
| Run 39 | — | 0.1055 | 0.0770 | 0.1719 | pass |
| **Run 43 (hozirgi config)** | 0.1408 | **0.1241** | 0.0934 | 0.1959 | **excellent** (chegara 0.1239) |
| content_v13_combo: ko'rilganlar + i2i (2-hop 2, narx 0.3, kategoriya 0.3, alpha 0.7) | 0.1743* | ___ | ___ | ___ | ___ |

\* offline: `truth_include_seen=true` bilan; i2i offline 0.322 → 0.337.

**Xulosa (2–3 qator):**
- Content-based model + co-view + mashhurlik bilan **excellent** darajaga chiqdik (0.0716 → 0.1241, baseline'dan 1.73 baravar).
- Har bir o'zgarish avval offline'da, keyin real topshiriqda tekshirildi; ishlamagan g'oyalar ham hujjatlashtirildi.
- Keyingi qadam: content_v13_combo natijasi (server ishga tushgach), yangi raundda eng yaxshi config'ni qayta topshirish.

> **Заметка для выступающего.** Когда сервер учителя заработает и `content_v13_combo` будет сдан, впишите в последнюю строку
> score, u2i и i2i из вывода `--score`. Если результат хуже 0.1241, так и напишите: это тоже результат, финальным остаётся run 43.
> Выводы делайте **по частям**, а не по общему score: «просмотренные товары» меняют только u2i, а четыре настройки i2i — только i2i.
> u2i ниже 0.0934 → метрика не засчитывает возвраты к товарам; i2i ниже 0.1959 → i2i-настройки не перенеслись с офлайна.
> Если упали оба, вывод о каждой части неточный — лучше так и сказать (или проверить отдельной сдачей `content_v10_seen`).
>
> График для слайда C: по оси X сдачи 37 → 43 (+ v13), по оси Y score, пунктиром порог excellent 0.1239.
