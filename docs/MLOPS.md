# MLflow + Airflow (T7)

Loyiha avvalgidek bitta buyruq bilan ishlaydi (`python -m src.recommend --run-name ...`).
MLflow va Airflow uning ustiga qo'shilgan, kodni o'zgartirmasdan ham ishlatish mumkin.

| Qism | Nima qiladi | Qayerda |
|---|---|---|
| MLflow | har bir `recommend` va `evaluate` ishga tushishining parametrlari (`config.yaml`), metrikalari (offline score, nDCG, recall, `eval.score_run` natijasi) va bazadagi `run_id` ni saqlaydi | `src/tracking.py`, http://localhost:5000 |
| Airflow | zanjirni ketma-ket ishga tushiradi: `check_db → download → offline_eval → build → write_gate → write_run` | `airflow/dags/t7_recsys.py`, http://localhost:8080 |

## Boshqa noutbukda ko'rsatish (Windows yoki Mac)

1. **Docker Desktop** o'rnating va ishga tushiring: https://www.docker.com/products/docker-desktop/
2. **Tailscale** o'rnating va mentor bergan auth-key bilan ulang (o'z akkaunt bilan kirmang):
   `tailscale up --auth-key=<mentor bergan kalit>`
   Tekshirish: `Test-NetConnection 100.80.7.3 -Port 5434` → `TcpTestSucceeded : True` (Mac: `nc -zv 100.80.7.3 5434`).
3. Kodni oling:
   ```
   git clone https://github.com/tyunta-21/t7-recsys.git
   cd t7-recsys
   git switch feat/mlflow-airflow     # merge bo'lgandan keyin: main
   ```
4. `.env.example` ni `.env` ga nusxalang va to'ldiring. Uydan ulanganda manzil `100.80.7.3`, port `5434`:
   ```
   PGHOST=100.80.7.3
   PGPORT=5434
   PGDATABASE=ml_t7_recsys_cb
   PGUSER=t7_student
   PGPASSWORD=<mentor bergan parol>
   ```
   `.env` hech qachon commit qilinmaydi (`.gitignore` da bor).
5. Ishga tushiring (repo ildizidan):
   ```
   docker compose -f airflow/docker-compose.yaml up -d --build
   ```
   Birinchi marta 5-10 daqiqa oladi. Docker'ga kamida 4 GB xotira kerak (8 GB'li noutbukda ishladi:
   MLflow ~0.4 GB, Airflow ~1 GB, pipeline ~0.5 GB). Keyin:
   - MLflow: http://localhost:5000 → `t7-recsys` experiment
   - Airflow: http://localhost:8080 (login so'ramaydi, faqat lokal demo uchun) → `t7_recsys` DAG

## Demo ssenariysi

1. Airflow'da `t7_recsys` → **Trigger** (parametrlar bilan). Standart holatda `write=false`:
   bazaga hech narsa yozilmaydi va kvota sarflanmaydi.
2. Graph ko'rinishida vazifalar yashil bo'lishini ko'rsating, `build` logida
   `round ..., k=10: ... test users` va `dry run: nothing written` chiqadi.
3. MLflow'da bitta ota run `airflow_v7 (pipeline)` paydo bo'ladi, uni ochsangiz ichida qadamlar:
   `offline_eval` (offline score, nDCG, recall), `airflow_v7` (parametrlar, `new_items_share`,
   `build_seconds`) va `write=true` bo'lsa `airflow_v7-write`. Ikki run'ni tanlab **Compare** qiling.
4. Haqiqiy topshirish kerak bo'lsa: `write=true` (va kerak bo'lsa `score=true`, kuniga 10 marta).
   Shunda `ml.model_runs`, `ml.recs_u2i`, `ml.recs_i2i` bitta `run_id` bilan yoziladi va bu `run_id`
   MLflow'da `db_run_id` tegi sifatida ko'rinadi.

## Sinov natijasi (2026-12-11, raund 51, Windows, 8 GB RAM)

DAG `t7_recsys` ishga tushirildi, `write=false` (bazaga yozilmadi, kvota sarflanmadi).

| Qadam | Holat | Natija |
|---|---|---|
| check_db | ✅ | `t7_student`, raund 51, 7 035 tovar, 783 957 hodisa, kvota 0/10 |
| download | ✅ | ma'lumotlar `data/cache/` ga yuklandi (as_of 2026-12-20) |
| offline_eval | ✅ | score **0.1506**, u2i nDCG@10 0.0685, i2i nDCG@10 0.3422 |
| build | ✅ | 5 038 foydalanuvchi, 625 tovar, k=10, 28 s, yangi tovarlar ulushi 0.100, format xatosi 0 |
| write_gate → write_run | ⏭ | `write=false` bo'lgani uchun o'tkazib yuborildi |

MLflow'da ikkita run paydo bo'ldi: `offline_eval` va `airflow_v7` (75 ta parametr, `round_id=51` tegi).

Agar `download` qadami `return code -9` bilan to'xtasa, Docker'ga xotira yetmagan:
Docker Desktop → Settings → Resources'da xotirani oshiring yoki boshqa dasturlarni yoping.

## Docker'siz (faqat MLflow)

```
pip install -r requirements.txt mlflow
mlflow server --port 5000                       # alohida oynada
python -m src.evaluate --mlflow
python -m src.recommend --run-name v7 --dry-run --mlflow
```
Server manzili `MLFLOW_TRACKING_URI` orqali o'zgartiriladi (standart: http://localhost:5000).
Server ishlamasa yoki `mlflow` o'rnatilmagan bo'lsa, `--mlflow` shunchaki o'chadi va run odatdagidek davom etadi.
`MLFLOW_STRICT=1` bo'lsa esa (Airflow'da shunday) xato beradi: loglar jimgina yo'qolmaydi.

## Xatolar va ogohlantirish (Airflow)

- Har bir qadam xato bo'lsa **2 marta qayta urinadi** (2 daqiqa oraliq). `write_run` qayta urinmaydi:
  bazaga ikki marta yozish yoki `eval.score_run` limitini sarflash xavfi bor.
- Oxirgi urinish ham xato bo'lsa `src/alerts.py` logga `ALERT: T7 pipeline FAILED ...` yozadi.
  `.env` da `ALERT_WEBHOOK_URL` (Slack/Mattermost) yoki `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`
  berilsa, xabar o'sha yerga ham yuboriladi (namuna: `.env.example`).
- Airflow ichida `MLFLOW_STRICT=1`: MLflow server ishlamasa qadam qizaradi va ogohlantirish keladi.

## Bitta DAG ishga tushishi = bitta MLflow daraxti

DAG har bir qadamga `T7_PIPELINE_RUN={{ run_id }}` beradi. `src/tracking.py` birinchi qadamda ota run
`<run_name> (pipeline)` ochadi, keyingi qadamlar uni teg orqali topib, ichiga joylashadi (nested run).
Har bir run'da `pipeline_run_id` tegi bor: MLflow qidiruvida
`tags.pipeline_run_id = 'manual__...'` butun ishga tushishni topadi. Ota run holati oxirgi qadamni
ko'rsatadi (`FAILED` bo'lsa, qaysi qadam qizarganini ichidan ko'rasiz). Airflow'siz qo'lda ham
guruhlash mumkin: `T7_PIPELINE_RUN=test1 python -m src.evaluate --mlflow`.

## To'xtatish

```
docker compose -f airflow/docker-compose.yaml down        # ma'lumotlar saqlanib qoladi
docker compose -f airflow/docker-compose.yaml down -v     # MLflow tarixini ham o'chiradi
```

## Rasmiy run (2026-12-14, raund 123)

Yangi ma'lumot yuklandi (8 142 tovar, 1 110 603 hodisa), `offline_eval` va `mlflow_v7` MLflow'da.
`python -m src.recommend --run-name mlflow_v7 --mlflow --score` → run_id **290**:
score **0.1233** (baseline 0.0680, +81%), u2i nDCG 0.087, i2i nDCG 0.208, coverage 1.0, status **excellent**.
Shu raunddagi etalon yechim: 0.1008 (pass).

Noutbuklar: `notebooks/02_model.ipynb` (model), `03_evaluation.ipynb` (baholash), `04_submission.ipynb` (yozish/score).

## Model Registry: eng yaxshi config "javonda" (`champion`)

Har safar `python -m src.evaluate --mlflow` (Airflow'da `offline_eval` qadami) ishlaganda:

1. Shu ishga tushishning eng yaxshi config'i (`--grid`/`--sweep` bo'lsa, eng yuqori `score`li variant)
   run'ga `model/config.yaml` va `model/metrics.json` sifatida saqlanadi.
2. U MLflow Model Registry'da `t7-recsys` modelining yangi versiyasi bo'ladi
   (teglar: `score`, `round_id`, `as_of`, `overrides`, `pipeline_run_id`).
3. Agar uning offline `score`i hozirgi `champion` versiyasidan yuqori bo'lsa (yoki champion hali yo'q bo'lsa),
   `champion` aliasi yangi versiyaga o'tadi. Aks holda champion joyida qoladi.

Ko'rish: MLflow → **Models** → `t7-recsys` → `@champion`. Kodda:
```
mlflow artifacts download -u models:/t7-recsys@champion -d champion/
python -m src.recommend --config champion/config.yaml --run-name v8 --dry-run
```
Model har safar `config.yaml` dan qaytadan quriladi, shuning uchun javonda faqat config va metrikalar turadi
(og'ir fayllar emas). Diqqat: har xil raundlar (`round_id`) — har xil imtihon, ularning `score`ini
to'g'ridan-to'g'ri solishtirish taxminiy. Champion'ni o'zgartirishdan oldin versiyaning `round_id` tegiga qarang.
O'chirish: `--no-register`. Registry ishlamasa (masalan, file store), faqat xabar chiqadi, run to'xtamaydi.
Registry uchun MLflow serveri baza bilan ishlashi kerak (`airflow/docker-compose.yaml` da sqlite bor).
