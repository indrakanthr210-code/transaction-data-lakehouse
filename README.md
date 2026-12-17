# Transaction Data Lakehouse — Local ETL prototype

Independent AI-assisted portfolio project using synthetic financial transactions. Local Python and SQLite implementation; AWS Glue and Snowflake deployment is planned, not implemented.

## Architecture
Synthetic CSV → raw lineage → validation / quarantine → deduplicated staging → daily settlement mart → reconciliation.

## Run
Requires Python 3.10+; no paid services or credentials.
```sh
python src/generate_data.py
python src/pipeline.py
python -m unittest discover -s tests -v
```

Design goals: file-level idempotency, timestamp-aware updates, integer cents, rejected-record tracking, source-to-target reconciliation. Local prototype is not a warehouse-scale benchmark.
