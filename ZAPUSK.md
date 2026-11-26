# Как запустить проект (Mac, пошагово)

Всё делается в приложении **Терминал** (Cmd + Пробел → «Терминал»). Команды копируйте по одной и жмите Enter.

## Один раз: установка

1. Проверьте Python: `python3 --version`. Нужна версия 3.10 или новее. Если Python нет, скачайте его с python.org.
2. Скачайте проект с GitHub (нужно принятое приглашение в репозиторий):
   ```
   cd ~/Documents
   git clone https://github.com/tyunta-21/t7-recsys.git
   cd t7-recsys
   ```
   Если у вас архив `t7_recsys.zip`, распакуйте его в «Загрузках» и вместо этого выполните `cd ~/Downloads/t7_recsys`.
   Дальше эта папка называется **папкой проекта**.
3. Установите зависимости и запустите тесты:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   pytest -q
   ```
   В конце должно быть написано `passed`.
4. Проверка без пароля и без сервера (на синтетических данных):
   ```
   python -m src.evaluate --source synthetic
   python -m src.repro
   ```
   Первая команда печатает score (на синтетике около 0.3253). Вторая считает модель дважды, сверяет с эталоном
   `reports/repro_reference.json` и в конце пишет `REPRODUCIBLE`.
5. Положите файл `.env` от ментора в папку проекта. Файлы с точкой Finder прячет, показать их можно сочетанием Cmd + Shift + точка.
   **`.env` никому не пересылайте.**

## Каждый раз

1. Откройте Терминал и активируйте проект (путь к вашей папке проекта):
   ```
   cd ~/Documents/t7-recsys
   source .venv/bin/activate
   ```
2. Проверьте подключение и текущий раунд:
   ```
   python -m src.download --check
   ```
   Все строки должны быть `OK`.
3. Скачайте данные **один раз** (так сказал учитель). Дальше все команды работают с этой копией в `data/cache/`:
   ```
   python -m src.download
   ```
   Повторно скачивайте, только когда учитель скажет обновить или когда сдача напишет `built for round N, current round is M`.
4. Офлайн-оценка (лимит не тратит):
   ```
   python -m src.evaluate
   ```
5. Соберите рекомендации, запишите их и получите оценку (тратит 1 из 10 попыток в день):
   ```
   python -m src.recommend --run-name content_v1 --score
   ```
   Для каждой новой версии давайте новое имя: `content_v2`, `content_v3` и так далее.

Вывод шагов 3–5 присылайте Claude: в нём только метрики, секретов нет.

## Аудит для отчёта (один раз)

```
python -m src.runsql sql/01_audit_catalog.sql --out reports/audit
python -m src.runsql sql/02_audit_events.sql --out reports/audit
```

## Если что-то пошло не так

| Сообщение | Что делать |
|---|---|
| `command not found: python` | сначала `source .venv/bin/activate` |
| `.env is missing [...]` | `.env` не лежит в папке проекта или в нём пустые значения |
| `could not connect` / `timeout` | нет доступа к серверу из этой сети: попробуйте Wi-Fi университета |
| `password authentication failed` | опечатка в `.env` |
| `built for round N, current round is M` | раунд сменился: заново `python -m src.download` и `recommend` |
| `No module named ...` | `pip install -r requirements.txt` |
