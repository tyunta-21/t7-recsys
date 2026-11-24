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

Задача: сделать так, чтобы GitHub автоматически проверял код при каждом изменении, и описать команду в README.
Объём небольшой, около 2 часов. Всё делается на сайте GitHub.

## Шаги

### 1. Подготовка
1. Человек регистрируется на github.com и принимает приглашение в репозиторий `t7-recsys`. Его присылает Zhenya.
2. На странице репозитория: кнопка ветки `main` → вписать `mlops/ci-tests` → **Create branch**.
3. Projects → доска `T7 — Jamoa 4`: свои карточки #7 и #8 переведи в `In Progress`.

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
        with: {python-version: "3.11"}
      - run: pip install -r requirements.txt   # библиотеки
      - run: pytest -q                         # тесты на синтетических данных, база не нужна
```
→ сообщение коммита `ci: pytest uchun GitHub Actions` → **Commit changes**. Объясни человеку каждую строку: это его материал для защиты.

Через 2–3 минуты во вкладке **Actions** должна быть зелёная галочка. Если там красный крестик, открой лог, найди причину
и объясни её человеку. В коде проекта ничего не меняй: если падает сам код, это сообщают Zhenya.

### 3. Pull Request
**Compare & pull request**. В шаблоне описания впиши `Closes #7` и `Closes #8`, Reviewers: Zhenya,
Labels: `role:mlops`, `ci` → **Create pull request**. В PR должна быть видна проверка **tests** с галочкой.
После первого зелёного запуска скажи Zhenya: теперь можно включить в правиле для `main` обязательную проверку `pytest`.

### 4. README: значок тестов и раздел «Jamoa»
В той же ветке `README.md` → карандаш.
Сразу под первым заголовком добавь значок, который показывает статус тестов (`<владелец>` — логин владельца репозитория):
```
![tests](https://github.com/<владелец>/t7-recsys/actions/workflows/tests.yml/badge.svg)
```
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

## Для защиты (подготовь человеку шпаргалку из 3–4 пунктов)
- Что такое CI и зачем он нужен: каждое изменение проверяется автоматически, сломанный код видно сразу.
- Что проверяют тесты: формат сдачи, отсутствие уже виденных товаров, квоту новых товаров, метрики (`tests/`).
- Показать вкладку Actions и зелёную галочку в PR.
