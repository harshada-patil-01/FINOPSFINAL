"""Week 1: create mock AWS CUR and Azure billing data as Parquet files."""
import sys
from pathlib import Path
import duckdb

rows = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000_000
half = rows // 2
Path("data/raw").mkdir(parents=True, exist_ok=True)
con = duckdb.connect()

# A deliberate cost jump from 15 Nov 2026 simulates a bad deployment.
DAY = "DATE '2026-10-01' + CAST(i % 61 AS INTEGER)"
SPIKE = f"CASE WHEN {DAY} >= DATE '2026-11-15' AND i % 3 = 0 THEN 1.4 ELSE 1 END"
COST = f"round((0.001 + (hash(i) % 1000) / 100000.0) * {SPIKE}, 6)"

con.execute(f"""COPY (SELECT
  {DAY} AS "lineItem/UsageStartDate",
  'aws-acct-' || (i % 5) AS "lineItem/UsageAccountId",
  ['AmazonEC2','AmazonS3','AmazonRDS'][1 + i % 3] AS "lineItem/ProductCode",
  'i-' || (i % 5000) AS "lineItem/ResourceId",
  'us-east-1' AS "product/regionCode",
  1.0 + (i % 24) AS "lineItem/UsageAmount",
  {COST} AS "lineItem/UnblendedCost",
  'USD' AS "lineItem/CurrencyCode"
  FROM range({half}) t(i)) TO 'data/raw/aws_cur.parquet' (FORMAT parquet)""")

con.execute(f"""COPY (SELECT
  {DAY} AS Date,
  'azure-sub-' || (i % 5) AS SubscriptionId,
  ['Virtual Machines','Storage','SQL Database'][1 + i % 3] AS MeterCategory,
  'vm-' || (i % 5000) AS ResourceId,
  'eastus' AS ResourceLocation,
  1.0 + (i % 24) AS Quantity,
  {COST} AS CostInBillingCurrency,
  'USD' AS BillingCurrencyCode
  FROM range({rows - half}) t(i)) TO 'data/raw/azure_billing.parquet' (FORMAT parquet)""")
print(f"Created {rows:,} mock billing rows in data/raw/")
