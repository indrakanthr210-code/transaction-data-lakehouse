-- Reference implementation; not executed in Snowflake.
-- Run in an isolated schema. Landing must contain validated records.
CREATE TABLE IF NOT EXISTS transaction_fact (
 transaction_id VARCHAR NOT NULL, account_id VARCHAR, category VARCHAR,
 amount_cents NUMBER(18,0), event_at TIMESTAMP_TZ, updated_at TIMESTAMP_TZ, status VARCHAR
);
CREATE TABLE IF NOT EXISTS transaction_landing LIKE transaction_fact;
-- Conservatively exclude all tied latest versions, including identical duplicates.
MERGE INTO transaction_fact t USING (
 SELECT DISTINCT transaction_id, account_id, category, amount_cents, event_at, updated_at, status
 FROM transaction_landing
 QUALIFY updated_at = MAX(updated_at) OVER (PARTITION BY transaction_id)
 AND COUNT(*) OVER (PARTITION BY transaction_id, updated_at) = 1
) s ON t.transaction_id=s.transaction_id
WHEN MATCHED AND s.updated_at>t.updated_at THEN UPDATE SET
 account_id=s.account_id, category=s.category, amount_cents=s.amount_cents,
 event_at=s.event_at, updated_at=s.updated_at, status=s.status
WHEN NOT MATCHED THEN INSERT VALUES
 (s.transaction_id,s.account_id,s.category,s.amount_cents,s.event_at,s.updated_at,s.status);
CREATE OR REPLACE VIEW daily_settlement AS
SELECT TO_DATE(CONVERT_TIMEZONE('UTC',event_at)) AS settlement_day, category,
 COUNT(*) AS transaction_count, SUM(amount_cents) AS total_cents
FROM transaction_fact WHERE status='settled' GROUP BY 1,2;
-- Conservative policy: all tied latest rows are excluded, even identical duplicates.
-- Serialize loads; audit excluded rows before promotion.
