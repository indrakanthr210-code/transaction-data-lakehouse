"""AWS Glue Spark reference job; not deployed. Use unique output prefixes per run."""
import sys
from awsglue.utils import getResolvedOptions
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.context import SparkContext
from pyspark.sql import functions as F

args = getResolvedOptions(sys.argv, ["JOB_NAME", "INPUT", "CURATED", "QUARANTINE"])
ctx = GlueContext(SparkContext.getOrCreate())
spark = ctx.spark_session
spark.conf.set("spark.sql.session.timeZone", "UTC")
job = Job(ctx)
job.init(args["JOB_NAME"], args)
raw = spark.read.option("header", True).csv(args["INPUT"]).withColumn("source_file", F.input_file_name())
data = raw.withColumn("amount_cents", (F.expr("try_cast(amount_usd as decimal(18,2))") * 100).cast("long")).withColumn("event_at", F.expr("try_cast(event_timestamp as timestamp)")).withColumn("updated_at_parsed", F.expr("try_cast(updated_at as timestamp)"))
valid = (F.length(F.trim("transaction_id")) > 0) & (F.length(F.trim("account_id")) > 0) & (F.length(F.trim("merchant_category")) > 0) & (F.col("currency") == "USD") & F.col("status").isin("settled", "pending", "failed") & F.col("amount_usd").rlike(r"^[0-9]+(\.[0-9]{1,2})?$") & (F.col("amount_cents") > 0) & F.col("event_at").isNotNull() & F.col("updated_at_parsed").isNotNull()
data = data.withColumn("is_valid", F.coalesce(valid, F.lit(False)))
data.filter("is_valid").select("transaction_id", "account_id", F.col("merchant_category").alias("category"), "amount_cents", "event_at", F.col("updated_at_parsed").alias("updated_at"), "status", "source_file").write.mode("errorifexists").parquet(args["CURATED"])
data.filter("not is_valid").write.mode("errorifexists").parquet(args["QUARANTINE"])
job.commit()
