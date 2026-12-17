# Proposed AWS and Snowflake architecture

Status: design only; not deployed or tested in cloud.

```mermaid
flowchart LR
 A[Synthetic CSV] --> B[S3 raw prefix]
 B --> C[AWS Glue validation job]
 C --> D[S3 curated Parquet]
 C --> E[S3 quarantine]
 D --> F[Snowflake external stage]
 F --> G[Landing table]
 G --> H[MERGE into transaction fact]
 H --> I[Daily settlement mart]
 H --> J[Reconciliation audit]
```

Use immutable object keys, file checksums and run IDs. Glue validates schema, UTC timestamps, positive USD cents and status. Quarantine invalid rows with source lineage. Deduplicate by transaction ID and update timestamp; quarantine conflicting equal timestamps. Load curated files into a landing table with file metadata, then MERGE only newer versions. Serialize overlapping loads and verify counts and settlement totals before promoting analytics results.

Security: least-privilege IAM, encrypted buckets, blocked public access, Snowflake storage integration, no credentials in Git. Use synthetic data only.

Deployment gates: provision budget alerts and resource limits, test in isolated schema, verify retries and reconciliation, then remove temporary resources. No resources provisioned yet.
