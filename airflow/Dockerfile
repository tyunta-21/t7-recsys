# Airflow image with the project's own dependencies, so the DAG runs `python -m src...` as is.
FROM apache/airflow:3.4.0-python3.11
COPY requirements.txt /tmp/requirements.txt
# notebook/pytest are not needed inside Airflow; mlflow-skinny = MLflow client without the server
RUN grep -v -E '^(notebook|pytest)' /tmp/requirements.txt > /tmp/req.txt \
 && pip install --no-cache-dir -r /tmp/req.txt "mlflow-skinny==3.18.1"
