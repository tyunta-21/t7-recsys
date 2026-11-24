# Zhenya: GitHub-репозиторий, доска и правила (один раз, около 40 минут)

Цель: на сайте GitHub видна вся работа команды. Задачи лежат на доске, у каждой свой исполнитель,
каждый PR закрывает свою задачу, а в `main` код попадает только после ревью и зелёных тестов.
Этот файл можно тоже отдать Claude («выполни по шагам»), но кнопки на сайте нажимаете вы.

## 1. Загрузить код (Терминал, 10 минут)

1. На github.com: **New repository** → имя `t7-recsys`, **Private**, без README → **Create repository**.
2. Один раз представьтесь Git (почта та же, что в GitHub):
   ```
   git config --global user.name "Zhenya ..."
   git config --global user.email "ваша@почта"
   ```
3. Загрузка из вашей рабочей папки:
   ```
   cd ~/Downloads && unzip -o t7_recsys_v13.zip && cd t7_recsys
   git init
   git add .
   git status
   ```
   **В списке не должно быть `.env` и `data/`.** Если они есть, остановитесь.
   ```
   git commit -m "chore: T7 loyiha kodi (run 43, excellent)"
   git branch -M main
   git remote add origin https://github.com/ВАШ_ЛОГИН/t7-recsys.git
   git push -u origin main
   ```
   Вместо пароля Git попросит **токен**. Его делают так: github.com → фото профиля → Settings → Developer settings →
   Personal access tokens → Tokens (classic) → Generate new token, галочка `repo`. Скопируйте токен и вставьте его вместо пароля.
4. **Settings → Collaborators → Add people**: пригласите Data engineer, Аналитика, MLOps и QA.

## 2. Labels (2 минуты)
**Issues → Labels → New label**: `role:data`, `role:ml`, `role:analyst`, `role:mlops`, `role:qa`, `docs`, `ci`.

## 3. Issues: задачи (10 минут)
**Issues → New issue.** Создавайте строго в этом порядке, тогда номера совпадут с заданиями участников.
Справа выберите Assignees и Labels.

| # | Заголовок | Исполнитель | Labels | Описание (1–2 строки) |
|---|---|---|---|---|
| 1 | Repozitoriy, board va qoidalar | Zhenya | role:ml | Repo, labels, issues, board, branch protection |
| 2 | Katalog va eventlar audit | Data engineer | role:data | notebooks/data_engineer.ipynb, 2–5 qismlar; REPORT 1-bo'lim |
| 3 | Offline validatsiya va cold-start test | Data engineer | role:data | Notebook 6-qism; REPORT 4-bo'lim |
| 4 | Vektorlash usullari solishtirmasi | Data engineer | role:data | Notebook 7-qism; REPORT 2-bo'lim |
| 5 | Audit grafiklari | Analitik | role:analyst, docs | 2 ta grafik + 3 xulosa, REPORT 1-bo'lim |
| 6 | i2i namunalari tahlili (5 ta) | Analitik | role:analyst, docs | REPORT 5-bo'lim |
| 7 | CI: testlar, qamrov (coverage) va takrorlanuvchanlik | MLOps | role:mlops, ci | tests.yml: pytest, coverage, src.repro |
| 8 | README: badge va jamoa jadvali | MLOps | role:mlops, docs | README da tests badge va Jamoa bo'limi |
| 9 | Model va vaznlarni tanlash (run 37–43) | Zhenya | role:ml | Topshiriqlar jadvali, REPORT 3-bo'lim |
| 10 | Yakuniy run va REPORT | Zhenya | role:ml, docs | Yakuniy run_id, REPORT 6-bo'lim |
| 11 | Himoya taqdimoti (10 daqiqa) | Zhenya + Data engineer | role:ml, role:data, docs | 8–10 slayd PDF, reports/T7_taqdimot.pdf |
| 13 | QA: takrorlanuvchanlik hisoboti va atamalar lug'ati | QA | role:qa, docs | docs/QA_CHECKLIST.md, docs/qa_env.json, docs/GLOSSARY.md |
| 15 | Model xatolari tahlili: qayerda model zaif | Analitik | role:analyst, docs | src.error_analysis → 2 grafik, REPORT 7-bo'lim |
| 16 | Streamlit dashboard: tavsiyalarni ko'rish | Analitik | role:analyst | app/dashboard.py, skrinshot |
| 17 | Chegaraviy holatlar uchun avtotestlar | QA | role:qa, ci | tests/test_edge_cases.py |
| 18 | CI: notebooklarni tekshirish va Docker (bonus) | MLOps | role:mlops, ci | notebooks.yml, Dockerfile |

(#12 и #14 — это PR, поэтому номера задач идут с пропусками.)

Участников можно назначить исполнителями, только когда они приняли приглашение. Если кто-то ещё не принял, назначьте его позже.

## 4. Доска (Projects, 5 минут)
1. Вкладка **Projects → New project → Board**, имя `T7 — Jamoa 4`.
2. Колонки: `Todo`, `In Progress`, `Done`.
3. Внизу колонки **Add item** → наберите `#` и добавьте все issues из таблицы выше (#1–#11, #13, #15–#18; #12 и #14 — это PR).
4. **⋯ → Workflows**: включите «Item closed → Done» и «Pull request merged → Done».
5. Привяжите доску к репозиторию: в репозитории **Projects → Link a project**.

## 5. Правило для `main` (5 минут)
**Settings → Branches → Add branch protection rule** (или **Rulesets → New ruleset**), ветка `main`:
- ✅ Require a pull request before merging → Required approvals: **1**
- ✅ Require status checks to pass → проверка **`pytest`**. Она появится в списке после первого запуска CI от MLOps,
  до этого включите только первый пункт и вернитесь сюда позже.

Если GitHub пишет, что для приватного репозитория это доступно только на платном тарифе: подключите бесплатный
**GitHub Student Developer Pack** (education.github.com, нужна студенческая почта) или просто договоритесь,
что в `main` сливаете только вы после ревью.

Сами вы будете сливать свои PR без чужого одобрения: в правиле можно отметить «Allow specified actors to bypass» → себя.
Либо попросите любого участника нажать Approve.

## 6. Ваши задачи #9 и #10
- **#9**: таблица сдач 37–43 уже лежит в `reports/REPORT.md`, раздел 3. Вставьте её в комментарий issue и закройте его.
- **#10**: закройте, когда будут финальный run и отчёт.

Закройте #1, когда пункты 1–5 готовы.

## 7. Разослать задания
Каждому участнику отправьте его файл из папки `komanda/`: `1_DATA_ENGINEER.md`, `2_ANALITIK.md`, `3_MLOPS.md`, `6_QA.md`. `5_TAQDIMOT.md` — для вас и Data engineer.
Data engineer дополнительно получает `.env`, лично и вне GitHub.
Как ревьюить их PR, описано в `4_ZHENYA_REVIEW.md`.
