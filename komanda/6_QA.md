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

Задача: проверить, что проект можно запустить «с нуля» по инструкции `ZAPUSK.md` на чужом компьютере, **замерить время и
окружение, проверить, что результат совпадает с эталоном** (воспроизводимость), записать результат
и помочь команде на защите понятным словарём терминов. Ещё ты пишешь **автотесты на крайние случаи**. Модель и код в `src/` ты **не меняешь**. Объём примерно 5 часов, issues #13 и #17.

Почему это важно: если инструкция работает только у автора, проект нельзя повторить. Ты первый «посторонний» пользователь.

## Шаги

### 1. Подготовка (15 минут)
1. Человек принимает приглашение в репозиторий `t7-recsys` (его присылает Zhenya).
2. На странице репозитория: кнопка ветки `main` → вписать `qa/checklist` → **Create branch**.
3. Projects → доска `T7 — Jamoa 4`: карточки #13 и #17 → `In Progress`.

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
Дальше три проверки, которым **не нужна база**:
```
pytest -q
python -m src.evaluate --source synthetic
python -m src.repro --save-env docs/qa_env.json
```
Первая должна закончиться словом `passed`. Вторая печатает метрики на искусственных данных (`score`, `u2i_ndcg_at_10` и т. д.).
Третья — **проверка воспроизводимости**: модель считается два раза, результат сравнивается с эталоном ML engineer
(`reports/repro_reference.json`, score 0.3253). В конце должно быть `REPRODUCIBLE`. В файл `docs/qa_env.json`
сохраняются версии Python и библиотек, время и результаты: это данные для твоего отчёта.

Замеряй время каждого шага: перед командой `date +%T`, после неё снова `date +%T`. Для `pip install` и `pytest` удобно
`time pip install -r requirements.txt` и `time pytest -q` (смотри строку `real`).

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
| 6 | Takrorlanuvchanlik | python -m src.repro --save-env docs/qa_env.json | | | REPRODUCIBLE? farq = ... |
| 7 | .env va download bo'limi (faqat o'qish) | — | | | tushunarli / tushunarsiz |

## Muhit va takrorlanuvchanlik

| | Etalon (ML engineer) | GitHub Actions (MLOps) | QA kompyuteri |
|---|---|---|---|
| OS | | ubuntu-latest | macOS ... |
| Python | | 3.11 | |
| numpy / pandas / scikit-learn | | | |
| score (sintetik) | 0.3253 | | |
| Bir ishga tushirish vaqti, s | | | |

## Xulosa
- Loyihani noldan ishga tushirish uchun jami ... daqiqa kerak bo'ldi.
- Natija etalon bilan mos keldimi (farq ...), demak model boshqa kompyuterda ham bir xil ishlaydi / ishlamaydi.
- Topilgan muammolar: #.., #.. (yoki: muammo topilmadi).
- Tavsiya: ...
```
Заполни таблицы реальными результатами из шага 2. Колонку «Etalon» возьми из `reports/repro_reference.json`,
колонку GitHub Actions — со страницы последнего запуска MLOps (**Actions → запуск → Summary**); если CI ещё не готов, оставь «—».
Загрузи и `docs/qa_env.json`. Эти же цифры коротко перенеси в `reports/REPORT.md`, **раздел 8**.
Затем сообщение `docs(qa): toza o'rnatish tekshiruvi` → **Commit changes**.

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

### 6. Автотесты на крайние случаи (issue #17, 2–3 часа)
Тесты проекта проверяют обычную ситуацию. Задача QA — проверить **необычные**: что будет, если данные кривые.
Файл `tests/test_edge_cases.py`, его пишет человек вместе с тобой. Нужен Python на компьютере (окружение из шага 2).

Как устроен тест (образец, его можно взять первым):
```python
import numpy as np
import pandas as pd
from dataclasses import replace

from src.config import load_config
from src.data import make_synthetic, to_ts
from src.models import run_all

K = 10
CFG = load_config("config.yaml")
DATA = make_synthetic(n_products=200, n_users=300, seed=1)   # маленькие игрушечные данные
NOW = to_ts(DATA.meta["as_of"], end_of_day=True)


def recs(data, users, targets):
    u2i, i2i, _ = run_all(data, CFG, NOW, np.array(users), np.array(targets), K)
    return u2i, i2i


def test_new_user_gets_10_recs():
    """Yangi foydalanuvchi (tarixi yo'q) ham 10 ta tavsiya oladi."""
    u2i, _ = recs(DATA, [999999], DATA.test_items.product_id[:1])
    assert len(u2i) == K and u2i.product_id.nunique() == K
```
Допиши ещё 6–7 тестов, по одному на случай, у каждого docstring на узбекском:
1. Товар с пустым названием, брендом, цветом (`products.loc[0, ["title", "brand", "color", "material"]] = ""`) → у него есть 10 похожих.
2. Каждое событие повторено дважды (`pd.concat([events, events])`) → рекомендации есть, без дублей.
3. Строки товаров продублированы → в списке похожих нет повторов.
4. Цена `NaN` у нескольких товаров → ошибки нет.
5. Уже просмотренные товары не попадают в u2i пользователя; в i2i нет самого товара.
6. В каждом списке ровно 10 разных товаров, `rank` идёт 1..10.
7. Товара нет в каталоге (например `product_id = 123`) → что должно быть? Подумай с человеком, проверь, что происходит,
   и опиши в issue: молча пустой ответ — это хорошо или плохо для сдачи?

Изменённые данные делай через `replace(DATA, products=...)` или `replace(DATA, events=...)`, исходный `DATA` не меняй.
Запуск: `pytest -q tests/test_edge_cases.py`.

**Если тест упал, потому что код ведёт себя неправильно, код не чини.** Это находка QA:
- заведи issue с меткой `bug` и `role:qa`: что проверял, что ожидал, что получилось;
- пометь тест `@pytest.mark.xfail(reason="#N")` с номером issue, чтобы остальные видели известную проблему; Zhenya её исправит.

Коммиты по одному-два теста: `test(qa): yangi foydalanuvchi`, `test(qa): bo'sh sarlavha va NaN narx` и т. д.
После push тесты автоматически запустятся в GitHub Actions (если MLOps уже настроил CI).

### 7. Pull Request
**Compare & pull request** → в описании `Closes #13`, `Closes #17`, 2–3 строки, что проверено, сколько тестов добавлено и какие баги найдены.
Reviewers: Zhenya, Labels: `role:qa`, `docs`, `ci` → **Create pull request**.

## Чтобы работу было видно в GitHub (важно для оценки)
Учитель смотрит не только на результат, но и на то, **как шла работа**. Поэтому:
- **Один шаг — один коммит** со своего аккаунта, с понятным сообщением (`docs(...)`, `ci(...)`). Не загружай всё одним коммитом в конце.
  Хорошо, когда в PR 4–6 коммитов.
- **Описание PR** — не пустое: что сделано, 2–3 цифры результата, картинка или ссылка на файл, `Closes #N`.
- **Ревью-диалог**: Zhenya оставит замечание. Ответь на него в PR своими словами («Tuzatdim, commit ...»), исправь отдельным коммитом
  и нажми **Resolve conversation**.
- **Issues**: если нашёл проблему или вопрос, заведи issue с меткой своей роли, а не пиши в мессенджер. Своими issue-комментариями
  отмечай прогресс («grafiklar tayyor, xulosalar ustida ishlayapman»).
- **Доска**: карточка `Todo → In Progress` в начале работы; в `Done` она уедет сама после слияния PR.
- Перед каждым `git commit` или **Commit changes** проверь, что в коммите нет `.env`, паролей и папки `data/`.

## Для защиты (подготовь человеку шпаргалку из 3–4 пунктов)
- Зачем нужна проверка «с нуля»: проект должен повторяться на любом компьютере, а не только у автора.
- Сколько заняла установка и что нашли (ссылки на issues или «всё работает»).
- Воспроизводимость: на трёх разных компьютерах (ML engineer, GitHub, ваш Mac) score одинаковый (или отличается на столько-то, и почему).
- Крайние случаи: какие проверили, какой баг нашли (если нашли) и как тест его ловит.
- 2–3 термина из словаря, которые помогут слушателям: NDCG, cold-start, content-based.
