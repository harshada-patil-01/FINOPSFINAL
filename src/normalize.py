"""Week 2: map AWS and Azure columns to a core subset of FOCUS 1.0."""
import duckdb

con = duckdb.connect("data/finops.duckdb")

def focus(provider, account, day, code, mapping, resource, region, qty, cost, currency, path):
    service = "CASE " + code + " " + " ".join(f"WHEN '{k}' THEN '{v[0]}'" for k, v in mapping.items()) + " ELSE 'Other' END"
    category = "CASE " + code + " " + " ".join(f"WHEN '{k}' THEN '{v[1]}'" for k, v in mapping.items()) + " ELSE 'Other' END"
    return f"""SELECT '{provider}' AS ProviderName, {account} AS SubAccountId,
      CAST({day} AS DATE) AS ChargePeriodStart, CAST({day} AS DATE) + 1 AS ChargePeriodEnd,
      {service} AS ServiceName, {category} AS ServiceCategory,
      'Usage' AS ChargeCategory, {resource} AS ResourceId, {region} AS RegionId,
      {qty} AS ConsumedQuantity, {cost} AS BilledCost, {cost} AS EffectiveCost,
      {currency} AS BillingCurrency
      FROM read_parquet('{path}')"""

aws = focus("AWS", '"lineItem/UsageAccountId"', '"lineItem/UsageStartDate"', '"lineItem/ProductCode"',
    {"AmazonEC2": ("Amazon EC2", "Compute"), "AmazonS3": ("Amazon S3", "Storage"), "AmazonRDS": ("Amazon RDS", "Databases")},
    '"lineItem/ResourceId"', '"product/regionCode"', '"lineItem/UsageAmount"', '"lineItem/UnblendedCost"',
    '"lineItem/CurrencyCode"', "data/raw/aws_cur.parquet")
azure = focus("Microsoft", "SubscriptionId", "Date", "MeterCategory",
    {"Virtual Machines": ("Virtual Machines", "Compute"), "Storage": ("Storage Accounts", "Storage"), "SQL Database": ("Azure SQL Database", "Databases")},
    "ResourceId", "ResourceLocation", "Quantity", "CostInBillingCurrency", "BillingCurrencyCode",
    "data/raw/azure_billing.parquet")

con.execute(f"CREATE OR REPLACE TABLE focus_costs AS {aws} UNION ALL {azure}")
# Mock application telemetry for unit economics
con.execute("""CREATE OR REPLACE TABLE telemetry AS
  SELECT DATE '2026-10-01' + CAST(i AS INTEGER) AS usage_date,
         1000 + (i % 7) * 5 AS premium_users FROM range(61) t(i)""")
print("FOCUS rows:", f"{con.execute('SELECT count(*) FROM focus_costs').fetchone()[0]:,}")
