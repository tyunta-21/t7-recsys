# T7 · QA (проверка качества) — задание для Claude

> **Для человека:** загрузите этот файл в Claude и напишите: «Выполни задание из файла, объясняй каждый шаг».
> Нужен Mac (или любой компьютер) с интернетом. Пароль от базы и файл `.env` **не нужны**.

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

## Твоя роль: QA (проверка качества)

Задача: проверить, что проект можно запустить «с нуля» по инструкции `ZAPUSK.md` на чужом компьютере, записать результат
и помочь команде на защите понятным словарём терминов. Модель и код ты **не меняешь**. Объём примерно 2–3 часа. Issue #13.

Почему это важно: если инструкция работает только у автора, проект нельзя повторить. Ты первый «посторонний» пользователь.

## Шаги

### 1. Подготовка (15 минут)
1. Человек принимает приглашение в репозиторий `t7-recsys` (его присылает Zhenya).
2. На странице репозитория: кнопка ветки `main` → вписать `qa/checklist` → **Create branch**.
3. Projects → доска `T7 — Jamoa 4`: карточка #13 → `In Progress`.

### 2. Запуск с нуля по `ZAPUSK.md` (1–1,5 часа)
Иди строго по `ZAPUSK.md`, раздел «Один раз: установка», но вместо распаковки zip скачай репозиторий:
```
cd ~/Documents
git clone https://github.com/tyunta-21/t7-recsys.git
cd t7-recsys
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Дальше две проверки, которым **не нужна база**:
```
pytest -q
python -m src.evaluate --source synthetic
```
Первая должна закончиться словом `passed`. Вторая печатает метрики на искусственных данных (`score`, `u2i_ndcg_at_10` и т. д.).

Шаги с `.env`, `src.download` и `src.recommend` **не выполняй**: они требуют пароль и тратят попытки.
Просто прочитай их и отметь, понятно ли написано.

На каждом шаге записывай: сколько минут занял, получилось ли, какая ошибка (текст ошибки скопируй целиком,
без паролей и путей с личным именем, если не хочется их показывать).

### 3. Issue на каждую найденную проблему (15–30 минут)
Если что-то не сработало или в инструкции непонятно: **Issues → New issue**.
- Заголовок: коротко, что не так (например «ZAPUSK: pytest o'rnatilmagan»).
- Текст: шаг, команда, что ожидали, что получили, версия Python (`python3 --version`), macOS.
- Labels: `role:qa` и `bug` (если ошибка) или `docs` (если непонятно написано).

Чинить код не нужно, этим займётся Zhenya. Если всё прошло гладко, это тоже результат: так и запиши.

### 4. Файл `docs/QA_CHECKLIST.md` (20 минут)
В ветке `qa/checklist`: **Add file → Create new file**, имя `docs/QA_CHECKLIST.md`. Шаблон (на узбекском):
```markdown
# QA: toza o'rnatish tekshiruvi

Sana: ...  ·  Kompyuter: macOS ..., Python ...  ·  Tekshiruvchi: ...

| # | Qadam | Buyruq | Vaqt (daq) | Natija | Izoh / issue |
|---|---|---|---|---|---|
| 1 | Repozitoriyni yuklab olish | git clone ... | | ✅ | |
| 2 | Virtual muhit | python3 -m venv .venv | | | |
| 3 | Kutubxonalar | pip install -r requirements.txt | | | |
| 4 | Testlar | pytest -q | | | N passed |
| 5 | Sintetik baholash | python -m src.evaluate --source synthetic | | | score = ... |
| 6 | .env va download bo'limi (faqat o'qish) | — | | | tushunarli / tushunarsiz |

## Xulosa
- Loyihani noldan ishga tushirish uchun jami ... daqiqa kerak bo'ldi.
- Topilgan muammolar: #.., #.. (yoki: muammo topilmadi).
- Tavsiya: ...
```
Заполни таблицу реальными результатами из шага 2 → сообщение `docs(qa): toza o'rnatish tekshiruvi` → **Commit changes**.

### 5. Файл `docs/GLOSSARY.md` — словарь терминов (40 минут)
12–15 терминов проекта, каждый **1–2 предложения простым узбекским языком** и, где можно, пример из нашего проекта.
Источники: `README.md`, `reports/REPORT.md`, `config.yaml`. Обязательно:
NDCG@10, recall, u2i, i2i, content-based, TF-IDF, BM25, char n-gram, vektor va kosinus o'xshashlik, cold-start,
yangi mahsulotlar kvotasi, co-view (birga ko'rilgan), mashhurlik (popularity), offline validatsiya, raund va `score_run`.

Формат:
```markdown
# Atamalar lug'ati

**NDCG@10** — tavsiya ro'yxatining birinchi 10 ta o'rnida kerakli mahsulotlar qanchalik yuqorida turganini o'lchaydi (0 dan 1 gacha). Bizda: score = 0.7·NDCG u2i + 0.3·NDCG i2i.
```
Покажи человеку черновик, пусть он перефразирует своими словами, где хочет. Цифры бери только из REPORT, не выдумывай.
Сообщение `docs(qa): atamalar lug'ati` → **Commit changes**.

### 6. Pull Request
**Compare & pull request** → в описании `Closes #13` и 2–3 строки, что проверено.
Reviewers: Zhenya, Labels: `role:qa`, `docs` → **Create pull request**.

## Для защиты (подготовь человеку шпаргалку из 3–4 пунктов)
- Зачем нужна проверка «с нуля»: проект должен повторяться на любом компьютере, а не только у автора.
- Сколько заняла установка и что нашли (ссылки на issues или «всё работает»).
- 2–3 термина из словаря, которые помогут слушателям: NDCG, cold-start, content-based.
