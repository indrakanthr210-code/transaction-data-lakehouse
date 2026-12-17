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

## Continuous integration
[![Python ETL checks](https://github.com/indrakanthr210-code/transaction-data-lakehouse/actions/workflows/ci.yml/badge.svg)](https://github.com/indrakanthr210-code/transaction-data-lakehouse/actions/workflows/ci.yml)

The initial GitHub Actions run passed the unit suite and two consecutive pipeline executions. [Run evidence](https://github.com/indrakanthr210-code/transaction-data-lakehouse/actions/runs/50123962787).

## Engineering decisions
- SHA-256 file fingerprints prevent repeat ingestion of identical files.
- Raw records retain file and row lineage; rejected records retain validation reasons.
- Staging uses transaction IDs and newest-update timestamps to resolve duplicates.
- Integer cents avoid floating-point settlement arithmetic.
- SQLite transactions protect ingestion and mart refresh from partial commits.
- Reconciliation checks raw versus accepted/rejected counts and settled staging versus mart totals.

## Limitations and next steps
Single-process local prototype, full mart refresh, no cloud deployment or performance benchmark. Equal-timestamp conflicting records require an explicit conflict policy before production use. Cloud migration design: [AWS and Snowflake](docs/cloud-design.md).

## Additional labs
- [DataOps quality gate](dataops/README.md): local release validation with automated tests.
- [Streaming integration](streaming/README.md): Kafka/NiFi design only.
- [Glue reference job](cloud/glue/validate.py) and [Snowflake reference SQL](cloud/snowflake/merge.sql): not cloud-tested.
