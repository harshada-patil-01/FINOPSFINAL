"""Mid review: normalization audit and performance check."""
import time
import duckdb

con = duckdb.connect("data/finops.duckdb", read_only=True)
print("--- Normalization audit: EC2 vs Azure VM, same columns ---")
for svc in ("Amazon EC2", "Virtual Machines"):
    print(con.execute("SELECT * FROM focus_costs WHERE ServiceName = ? LIMIT 2", [svc]).df().T, "\n")

raw = con.execute("""SELECT
  (SELECT sum("lineItem/UnblendedCost") FROM 'data/raw/aws_cur.parquet')
+ (SELECT sum(CostInBillingCurrency) FROM 'data/raw/azure_billing.parquet')""").fetchone()[0]
new = con.execute("SELECT sum(EffectiveCost) FROM focus_costs").fetchone()[0]
print(f"Raw total {raw:,.2f} | FOCUS total {new:,.2f} | match: {abs(raw - new) < 0.01}")

start = time.perf_counter()
print(con.execute("""SELECT date_trunc('month', ChargePeriodStart) AS month,
  round(sum(EffectiveCost), 2) AS cost FROM focus_costs GROUP BY 1 ORDER BY 1""").df())
print(f"Monthly query time: {time.perf_counter() - start:.3f} seconds")
