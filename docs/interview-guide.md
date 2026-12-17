# Interview preparation

This is an AI-assisted independent lab, not employer work. Run it yourself before discussing it.

1. Why hash input files? Identical byte streams are skipped; different files with overlapping records still require key-based deduplication.
2. Why integer cents? Exact arithmetic for USD settlement totals.
3. What happens on failure? SQLite rolls back the transaction; the report is written after commit and can be regenerated on retry.
4. How is data quality measured? Raw = accepted + rejected, quarantine count matches rejects, and settled staging totals match the mart.
5. What does CI prove? The tested local scenarios, not production scalability or cloud compatibility.
6. How would you scale? Partition immutable S3 inputs, validate with Glue, load Snowflake landing tables, serialize MERGE operations and reconcile before promotion.
7. What about streaming? At-least-once delivery requires durable sink writes before offset commits and idempotent keys.

Practice: run the pipeline twice, inspect SQLite tables, inject an invalid row, explain the quality gate, and identify one limitation. Do not claim cloud deployment or Kafka/NiFi execution until verified.
