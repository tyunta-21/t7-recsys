# T7 · Taqdimot (презентация) — задание для Claude

> **Кто делает:** основные участники — Zhenya (ML engineer) и Data engineer, вместе. Issue #11.
> **Для человека:** загрузите этот файл в Claude и напишите: «Выполни задание из файла, объясняй каждый шаг».
> Файл `reports/REPORT.md` и графики возьмите из репозитория на GitHub (кнопка Download raw) или попросите у Zhenya.

---

## Проект (контекст)

Учебный командный проект T7 «Content-based tavsiya tizimi», команда «4» (5 человек).
Рекомендательная система для маркетплейса на Python:
- **u2i**: 10 товаров каждому пользователю из `raw.test_users`;
- **i2i**: 10 похожих товаров для каждого товара из `raw.test_items`, включая новые товары без истории.

Данные лежат в PostgreSQL `ml_t7_recsys_cb`, логин `t7_student`. Пароль находится только в файле `.env`,
его человек получает от ML engineer (Zhenya). База работает раундами, сдача идёт через `eval.score_run`,
не больше 10 сдач в день на команду. Лучший результат (run 43, 0.1241, статус excellent) уже получен ML engineer.

Код проекта лежит в GitHub-репозитории `t7-recsys` (и в архиве `t7_recsys_v13.zip`). Главное о нём:
- `README.md` — устройство;
- `ZAPUSK.md` — запуск на Mac;
- `config.yaml` — веса;
- `src/` — код;
- `reports/REPORT.md` — отчёт;
- `JAMOA.md` — роли.

Роли (5 человек): ML engineer — Zhenya (модель, сдачи, презентация), Data engineer (второй основной участник, данные и презентация), Аналитик, MLOps, QA (проверка запуска и словарь терминов).
Работа идёт в общем приватном репозитории GitHub `t7-recsys`. Каждый коммитит **со своего аккаунта в свою ветку**
и открывает Pull Request, Zhenya проверяет PR и сливает.

## Правила (обязательно)

- Никогда не коммитить и никуда не отправлять `.env`, пароли и папку `data/` (они в `.gitignore`).
  Перед каждым `git commit` проверять `git status`.
- Пароли не писать ни в код, ни в отчёт, ни в сообщения.
- Не отправлять данные каталога во внешние API и сервисы (правило ТЗ).
- `eval.score_run` и любые записи в базу не вызывать: сдачи делает только ML engineer.
- Не менять `config.yaml` и `src/models.py`: это зона ML engineer. Если нашлась ошибка, описать её человеку, чтобы он передал Zhenya.
- Сообщения коммитов — в формате Conventional Commits: `тип(область): что сделано`. Типы: `feat`, `fix`, `docs`, `ci`,
  `test`, `chore`. Пример: `docs(data): katalog audit`.
- Один PR закрывает свои issues: в описании `Closes #N`. Ревьюер — Zhenya. В `main` напрямую не пушить.
- Человек — новичок. **Объясняй простыми словами, что и зачем делаешь**: на защите он должен сам рассказать о своей части.
- Если у тебя нет доступа к терминалу и файлам человека, веди его по шагам: одна команда за раз,
  и проси прислать вывод.

## Твоя задача: Taqdimot (презентация)

Задача: собрать слайды для защиты (10 минут) по готовому отчёту команды. Делают два основных участника, ML engineer и Data engineer, примерно 2–3 часа.
Слайды делает человек вместе с тобой. Содержание берётся только из `REPORT.md` и материалов команды, цифры не выдумывать.

## Шаги

### 1. Подготовка
1. На странице репозитория: кнопка ветки `main` → вписать `docs/taqdimot` → **Create branch**.
2. Projects → доска `T7 — Jamoa 4`: карточка #11 → `In Progress`.

### 2. Слайды (8–10 штук, на узбекском)
Собери текст слайдов из `reports/REPORT.md`, `README.md` и `JAMOA.md`:
1. Vazifa: u2i va i2i, yangi mahsulotlar, metrika (score = 0.7·NDCG u2i + 0.3·NDCG i2i).
2. Ma'lumotlar: hajm, raundlar, test_users / test_items (REPORT, раздел 1).
3. Audit: 2 grafik Аналитика va asosiy xulosalar.
4. Model: mahsulot vektori (matn + struktura), i2i, u2i profil — README dagi sxema bo'yicha.
5. Vektorlash usullari solishtirmasi (REPORT, раздел 2).
6. Cold-start: yangi mahsulotlar va yangi foydalanuvchilar (REPORT, раздел 4).
7. Topshiriqlar tarixi: run 37 → 43, 0.090 → 0.1241, excellent (REPORT, раздел 3). Сделай простой график роста score.
   Сразу после него вставь 3 слайда об экспериментах из `komanda/8_TAJRIBALAR_SLAYD.md` (что пробовали, почему, итог).
8. i2i namunalari: 1–2 misol (REPORT, раздел 5).
9. Jamoa va ish jarayoni: rollar, GitHub (board, PR, avtotestlar).
10. Xulosa.

Если у тебя есть возможность создать файл презентации (pptx или Google Slides), сделай его. Если нет, дай человеку
готовый текст по слайдам и подскажи, как оформить их в Google Slides (тема «Simple Light», один слайд — одна мысль,
крупные цифры). Покажи черновик человеку и поправь вместе с ним.

### 3. Загрузка в GitHub (сайт, ветка `docs/taqdimot`)
1. Скачай презентацию в PDF (Google Slides: Файл → Скачать → PDF), имя `T7_taqdimot.pdf`.
2. В репозитории папка `reports` → **Add file → Upload files** → PDF → сообщение `docs(taqdimot): himoya slaydlari` → **Commit changes**.
3. **Compare & pull request** → в описании `Closes #11`, Reviewers: Zhenya, Labels: `role:ml`, `role:data`, `docs` → **Create pull request**.

### 4. Репетиция
Помоги человеку подготовить текст выступления на 10 минут: что говорить на каждом слайде (2–4 предложения).
Распредели слайды между участниками по их частям (Zhenya — модель и результаты, Data engineer — данные и проверка,
Аналитик — графики и примеры, MLOps — GitHub и тесты, QA — как проект запускается с нуля и что значат термины).
Вступление и выводы говорит Zhenya.

## Для защиты
Zhenya открывает презентацию, представляет команду и задачу и делает выводы. Data engineer рассказывает про данные и проверку. Остальные говорят про свои части.
