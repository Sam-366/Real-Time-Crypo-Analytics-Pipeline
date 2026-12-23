FROM apache/airflow:2.10.5-python3.11

COPY --chown=airflow:root ingestion/requirements.txt /tmp/ingest-requirements.txt

RUN python -m venv /home/airflow/venvs/ingest \
 && /home/airflow/venvs/ingest/bin/pip install --no-cache-dir -r /tmp/ingest-requirements.txt \
 && python -m venv /home/airflow/venvs/dbt \
 && /home/airflow/venvs/dbt/bin/pip install --no-cache-dir "dbt-duckdb>=1.9,<2.0"
