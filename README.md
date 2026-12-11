# T7 — Content-based tavsiya tizimi (jamoa «4»)

![tests](https://github.com/tyunta-21/t7-recsys/actions/workflows/tests.yml/badge.svg)
![notebooks](https://github.com/tyunta-21/t7-recsys/actions/workflows/notebooks.yml/badge.svg)

Рекомендации для маркетплейса по содержанию товаров (заголовок, категория, бренд, цвет, пол, материал, цена):
**u2i** — список товаров каждому пользователю из `raw.test_users`,
**i2i** — список похожих товаров для каждого товара из `raw.test_items`, включая новые товары без истории.

База работает раундами: данные публикуются по дням до `raw.data_clock.as_of`, а текущий раунд
(`raw.current_round`) оценивается на следующих 14 днях. Каждый новый раунд требует новой сборки.
Оценка через `eval.score_run(run_id)`, не больше 10 раз в день (`eval.my_quota`).

Пошаговая инструкция для Mac: [ZAPUSK.md](ZAPUSK.md). Распределение ролей: [JAMOA.md](JAMOA.md).
MLflow + Airflow (Docker, одна команда): [docs/MLOPS.md](docs/MLOPS.md).

## Команды

```bash
python -m src.download --check                        # проверить подключение и текущий раунд
python -m src.download                                # скачать данные в data/cache/ (один раз; повторно — по указанию учителя)
python -m src.evaluate                                # офлайн-оценка (последние 14 дней данных)
python -m src.recommend --run-name content_v1 --dry-run   # собрать и проверить, без записи
python -m src.recommend --run-name content_v1 --score     # записать ml.recs_u2i + ml.recs_i2i и оценить
pytest -q                                             # тесты на синтетике, база не нужна
```

Любой параметр из `config.yaml` можно поменять без правки файла: `--set u2i.w_pop=0.5`.
Перебор весов: `python -m src.evaluate --grid u2i.w_pop=0.1,0.3,0.6 --grid i2i.w_coview=0,0.5,1`.

## Структура

| Путь | Что внутри |
|---|---|
| `config.yaml` | все веса; имя команды, длина списка `k` |
| `src/text.py` | нормализация узбекского текста: апострофы o'/g', регистр, кириллица → латиница |
| `src/data.py` | загрузка из Postgres (только опубликованные данные), кэш, синтетический датасет |
| `src/vectors.py` | векторы товаров: (a) TF-IDF / BM25 по словам и символьным n-граммам, (b) структурные one-hot, (c) опционально эмбеддинги |
| `src/profiles.py` | профиль пользователя (веса событий и затухание по времени), популярность |
| `src/models.py` | u2i и i2i, популярность новых товаров по категории, квота новых товаров |
| `src/evaluate.py` | офлайн-валидация, сегменты warm/cold, cold-start тест, grid search |
| `src/recommend.py` | итоговый прогон, проверка формата, запись обеих таблиц одним run_id, `eval.score_run` |
| `src/compare.py` | таблица сравнения векторизаций и 5 примеров i2i для отчёта |
| `src/error_analysis.py` | анализ ошибок: качество по группам пользователей, категориям, новым/старым товарам → `reports/error_analysis/` |
| `src/repro.py` | проверка воспроизводимости на синтетике (2 прогона + эталон `reports/repro_reference.json`), используется в CI |
| `src/download.py` | проверка подключения, скачивание данных |
| `src/runsql.py` | запуск `.sql` файлов без psql, результаты в CSV |
| `sql/` | аудит каталога и событий, проверка run |
| `tests/` | pytest |
| `reports/REPORT.md` | отчёт |

## Как устроена модель

1. **Вектор товара** = `√w_text·text ⊕ √w_struct·struct`, каждый блок L2-нормирован, поэтому
   `cos = w_text·cos_text + w_struct·cos_struct`.
   Текст: заголовок ×2 + категория, бренд, цвет, пол, материал. Структура: те же поля one-hot + ценовой сегмент внутри категории.
2. **i2i:** косинус по вектору товара, сам товар исключён. Бонус: гибрид с co-view из сессий (`i2i.w_coview`).
   С run 46 (0.1292) добавлены бонусы за ту же категорию (`w_same_cat` 0.3), близкую цену (`w_price` 0.3),
   co-view ближайших соседей для новых товаров (`w_coview_2hop` 2) и `coview_alpha` 0.7: i2i 0.1959 → 0.2128.
3. **u2i:** `score = w_content·cos(профиль, товар) + w_pop·популярность + w_demo_pop·популярность в сегменте (пол)`.
   Профиль = взвешенная сумма векторов товаров пользователя. Все типы событий имеют вес 1 (`event_weights`),
   затухание по времени с периодом полураспада 365 дней (`u2i.half_life_days`). Так настроен run 43:
   равные веса описывают вкус лучше, чем 1/2/3/4 из метрики (u2i 0.082 → 0.093).
   Уже виденные товары исключаются.
4. **Cold-start:** пользователи без истории получают популярное в своём сегменте;
   новые товары получают популярность = средняя по категории × `new_item_pop_factor` и квоту `new_items_quota` в каждом списке.

## Офлайн-валидация

Train = всё до `as_of − 14 дней`, тест = последние 14 дней опубликованных данных.
A: товары из теста, которых пользователь не видел в train, gain = 2^w − 1. B: товары из той же сессии теста.
Cold-start тест: `--set offline.hide_items_frac=0.1` скрывает историю 10 % товаров.
Результаты дописываются в `reports/offline_results.csv`.

## Правила

Пароль только в `.env` (он в `.gitignore`); данные каталога не отправляются во внешние API;
`data/` не коммитится.

## Команда

| Участник | Роль | Зона ответственности |
|---|---|---|
| Хафизулло | ML Engineer | Создание репозитория и board, разработка модели, подбор весов, постановка задач (лучший run 46 — 0.1292, excellent), code review, подготовка презентации к защите |
| Азиз | Data Engineer | Аудит данных, офлайн-валидация, тестирование cold-start, сравнение методов векторизации, подготовка презентации к защите |
| Абдуллох | Аналитик | Анализ графиков аудита, анализ примеров i2i-рекомендаций |
| Озода | MLOps | Настройка автоматизированных тестов через GitHub Actions, подготовка README |
| Асад | QA Engineer | Проверка чистой установки (QA_CHECKLIST), подготовка глоссария терминов (GLOSSARY) |

## Dashboard

Lokal dashboard, faqat jamoa kompyuterida ishlaydi (Streamlit Cloud ga joylamang):

```
pip install -r requirements.txt -r requirements-app.txt
streamlit run app/dashboard.py
```

Brauzerda http://localhost:8501 oching: Foydalanuvchi, Mahsulot va Statistika sahifalari.

![Dashboard](reports/figures/dashboard.png)
