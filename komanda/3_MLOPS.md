# T7 · MLOps — задание для Claude

> **Для человека:** загрузите этот файл в Claude и напишите: «Выполни задание из файла, объясняй каждый шаг».
> Всё делается на сайте GitHub, устанавливать ничего не нужно.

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

## Твоя роль: MLOps

Задача: сделать так, чтобы GitHub автоматически проверял код при каждом изменении: тесты, **покрытие кода тестами**
и **воспроизводимость результата**, проверять блокноты, по желанию собрать Docker-образ. Потом описать команду в README.
Объём примерно 5–6 часов, задачи #7, #8 и #18. Всё делается на сайте GitHub.

## Шаги

### 1. Подготовка
1. Человек регистрируется на github.com и принимает приглашение в репозиторий `t7-recsys`. Его присылает Zhenya.
2. На странице репозитория: кнопка ветки `main` → вписать `mlops/ci-tests` → **Create branch**.
3. Projects → доска `T7 — Jamoa 4`: свои карточки #7, #8 и #18 переведи в `In Progress`.

### 2. Автотесты (GitHub Actions)
В ветке `mlops/ci-tests`: **Add file → Create new file**, имя `.github/workflows/tests.yml`, содержимое:
```yaml
name: tests                      # имя проверки
on: [push, pull_request]         # запускать при каждом изменении
jobs:
  pytest:
    runs-on: ubuntu-latest       # чистый компьютер GitHub
    steps:
      - uses: actions/checkout@v4          # скачать код
      - uses: actions/setup-python@v5      # поставить Python
        with:
          python-version: "3.11"
          cache: pip                       # кэш библиотек: следующие запуски быстрее
      - run: pip install -r requirements.txt pytest-cov   # библиотеки + замер покрытия
      - name: Testlar va qamrov            # тесты на синтетических данных, база не нужна
        run: |
          pytest -q --cov=src --cov-report=term --cov-report=xml
          echo "## Test qamrovi (coverage)" >> $GITHUB_STEP_SUMMARY
          python -m coverage report --format=markdown >> $GITHUB_STEP_SUMMARY
      - name: Takrorlanuvchanlik           # тот же результат, что у ML engineer?
        run: |
          echo '## Takrorlanuvchanlik' >> $GITHUB_STEP_SUMMARY
          python -m src.repro --save-env repro.json | tee -a $GITHUB_STEP_SUMMARY
      - uses: actions/upload-artifact@v4   # сохранить отчёты к запуску
        if: always()
        with:
          name: ci-reports
          path: |
            coverage.xml
            repro.json
```
→ сообщение коммита `ci: pytest, coverage va takrorlanuvchanlik` → **Commit changes**. Объясни человеку каждую строку: это его материал для защиты.

Что здесь три проверки:
- **pytest**: все тесты проходят;
- **coverage (покрытие)**: какой процент строк кода `src/` выполняется тестами. Таблица появляется на странице запуска в **Actions → Summary**;
- **воспроизводимость** (`python -m src.repro`): модель два раза считается на синтетических данных. Результат должен совпасть
  между запусками и с эталоном ML engineer из `reports/repro_reference.json`. Если не совпал, шаг станет красным.

Запиши в описание PR 3 цифры из Summary: процент покрытия, `score` на синтетике и время одного запуска.

Через 2–3 минуты во вкладке **Actions** должна быть зелёная галочка. Если там красный крестик, открой лог, найди причину
и объясни её человеку. В коде проекта ничего не меняй: если падает сам код, это сообщают Zhenya.

### 3. Pull Request
**Compare & pull request**. В шаблоне описания впиши `Closes #7`, `Closes #8` и `Closes #18`, Reviewers: Zhenya,
Labels: `role:mlops`, `ci` → **Create pull request**. В PR должна быть видна проверка **tests** с галочкой.
После первого зелёного запуска скажи Zhenya: теперь можно включить в правиле для `main` обязательную проверку `pytest`.

### 4. Проверка блокнотов (issue #18, 1 час)
Блокноты Data engineer тоже код, и они могут сломаться после изменений. Проверим, что они выполняются от начала до конца.
В блокнотах уже есть переключатель: при `T7_SOURCE=synthetic` они берут игрушечные данные, база не нужна.

В ветке `mlops/ci-tests` создай `.github/workflows/notebooks.yml`:
```yaml
name: notebooks
on:
  push:
    paths: ["notebooks/**", "src/**", "config.yaml"]   # только когда меняются блокноты или код
  pull_request:
    paths: ["notebooks/**", "src/**", "config.yaml"]
  workflow_dispatch:                                    # кнопка ручного запуска во вкладке Actions
jobs:
  execute:
    runs-on: ubuntu-latest
    env:
      T7_SOURCE: synthetic          # блокноты берут синтетические данные
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: pip
      - run: pip install -r requirements.txt
      - name: Notebooklarni bajarish
        run: |
          mkdir -p executed
          for nb in notebooks/*.ipynb; do
            jupyter nbconvert --to notebook --execute "$nb" --output-dir executed \
              --ExecutePreprocessor.timeout=600
          done
      - uses: actions/upload-artifact@v4   # выполненные блокноты с графиками
        with:
          name: executed-notebooks
          path: executed/
```
Сообщение `ci: notebooklarni tekshirish`. Во вкладке **Actions** нажми **notebooks → Run workflow**, дождись зелёной галочки
и скачай артефакт `executed-notebooks`: внутри блокноты с построенными графиками.

### 5. Бонус по желанию: Docker (issue #18, 1–2 часа)
Docker упаковывает проект с нужной версией Python и библиотек в «контейнер», который одинаково работает на любом компьютере.
Docker Desktop ставить **не обязательно**: образ соберёт сам GitHub.

1. Файл `Dockerfile` в корне:
   ```dockerfile
   FROM python:3.11-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY . .
   # по умолчанию: тесты и проверка воспроизводимости, база не нужна
   CMD ["sh", "-c", "pytest -q && python -m src.repro"]
   ```
2. Файл `.dockerignore`, чтобы в образ не попали секреты и данные:
   ```
   .env
   data/
   .venv/
   .git/
   **/__pycache__
   ```
3. В `.github/workflows/tests.yml` добавь второй job:
   ```yaml
     docker:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - run: docker build -t t7-recsys .
         - run: docker run --rm t7-recsys
   ```
   Отступ `docker:` — такой же, как у `pytest:`.
4. Сообщение `ci: Docker obrazi`. В Actions должны быть зелёными оба job.

Если Docker не заработает, это нормально: опиши в PR, что пробовал и какая ошибка. Бонус не обязателен.

### 6. README: значок тестов и раздел «Jamoa»
В той же ветке `README.md` → карандаш.
Сразу под первым заголовком добавь два значка: статус тестов и процент покрытия (`<владелец>` — логин владельца, `NN` — процент из Summary):
```
![tests](https://github.com/<владелец>/t7-recsys/actions/workflows/tests.yml/badge.svg)
![coverage](https://img.shields.io/badge/coverage-NN%25-brightgreen)
![notebooks](https://github.com/<владелец>/t7-recsys/actions/workflows/notebooks.yml/badge.svg)
```
Значок покрытия статический (shields.io только рисует картинку по тексту из ссылки, код и данные туда не уходят). Цифру обнови, если она заметно изменится.
В конец файла:
```
## Jamoa

| Ishtirokchi | Rol | Nima qildi |
|---|---|---|
| Zhenya | ML engineer | repozitoriy va board, model, vazn tanlash, topshiriqlar (eng yaxshi run 43 — 0.1241, excellent), code review, himoya taqdimoti |
| ... | Data engineer | data audit, offline validatsiya, cold-start test, vektorlash solishtirmasi, himoya taqdimoti |
| ... | Analitik | audit grafiklari, i2i namunalari tahlili |
| ... | MLOps | GitHub Actions avtotestlari, README |
| ... | QA | toza o'rnatish tekshiruvi (QA_CHECKLIST), atamalar lug'ati (GLOSSARY) |
```
Имена спроси у человека → сообщение `docs(mlops): README badge va jamoa jadvali` → **Commit changes**.
Если PR ещё открыт, изменение попадёт в него само.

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
- Что такое CI и зачем он нужен: каждое изменение проверяется автоматически, сломанный код видно сразу.
- Что проверяют тесты: формат сдачи, отсутствие уже виденных товаров, квоту новых товаров, метрики (`tests/`).
- Показать вкладку Actions и зелёную галочку в PR.
- Coverage: сколько процентов кода покрыто тестами и какие файлы не покрыты (например, `recommend.py` пишет в базу, его в CI не запускаем).
- Блокноты проверяются автоматически: если кто-то сломает код, красный крестик появится до слияния.
- Docker (если сделали): один и тот же контейнер работает везде, версия Python и библиотек зафиксированы.
- Воспроизводимость: на «чистом» компьютере GitHub модель даёт тот же `score`, что и у ML engineer. Значит, результат не зависит от одного ноутбука.
