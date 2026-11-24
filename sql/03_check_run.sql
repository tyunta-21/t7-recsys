-- Run tekshiruvi va natijalar. python -m src.runsql sql/03_check_run.sql --param run_id=123

SELECT run_id, round_id, student_name, model_name, created_at FROM ml.model_runs WHERE run_id = :run_id;

SELECT count(*) AS rows, count(DISTINCT user_id) AS users,
       (SELECT count(*) FROM raw.test_users) AS test_users
  FROM ml.recs_u2i WHERE run_id = :run_id;

SELECT count(*) AS rows, count(DISTINCT source_product_id) AS items,
       count(*) FILTER (WHERE source_product_id = product_id) AS self_links
  FROM ml.recs_i2i WHERE run_id = :run_id;

SELECT run_id, round_id, status, primary_metric, baseline_metric, improvement, metrics, message
  FROM eval.results WHERE run_id = :run_id;

SELECT * FROM eval.my_quota;
SELECT * FROM eval.leaderboard_round ORDER BY rank LIMIT 20
