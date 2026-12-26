"""Weeks 3-4: FinOps dashboard. Run: streamlit run src/dashboard.py"""
import duckdb
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="FinOpsFlow", layout="wide")
con = duckdb.connect("data/finops.duckdb", read_only=True)
daily = con.execute("SELECT * FROM daily_costs").df()
unit = con.execute("SELECT * FROM unit_economics ORDER BY usage_date").df()

st.title("FinOpsFlow: Cloud Cost Intelligence")
a, b, c = st.columns(3)
a.metric("Total effective cost", f"${daily.effective_cost.sum():,.0f}")
b.metric("Avg cost per premium user per day", f"${unit.cost_per_premium_user.mean():.4f}")
base = unit.cost_per_premium_user.iloc[:45].mean()
recent = unit.cost_per_premium_user.iloc[45:].mean()
c.metric("Unit cost since 15 Nov", f"${recent:.4f}", f"{recent / base - 1:+.1%}", delta_color="inverse")

st.subheader("Cost per premium user (anomalies in red)")
limit = base + 3 * unit.cost_per_premium_user.iloc[:45].std()
fig = px.line(unit, x="usage_date", y="cost_per_premium_user")
bad = unit[unit.cost_per_premium_user > limit]
fig.add_scatter(x=bad.usage_date, y=bad.cost_per_premium_user, mode="markers", marker_color="red", name="anomaly")
st.plotly_chart(fig)

st.subheader("Spend allocation: Provider to Service Category")
flow = daily.groupby(["ProviderName", "ServiceCategory"], as_index=False).effective_cost.sum()
labels = list(flow.ProviderName.unique()) + list(flow.ServiceCategory.unique())
st.plotly_chart(go.Figure(go.Sankey(node={"label": labels}, link={
    "source": [labels.index(x) for x in flow.ProviderName],
    "target": [labels.index(x) for x in flow.ServiceCategory],
    "value": flow.effective_cost.tolist()})))

st.subheader("October to November change by category")
daily["month"] = daily.usage_date.dt.month
m = daily.pivot_table(index="ServiceCategory", columns="month", values="effective_cost", aggfunc="sum")
st.plotly_chart(go.Figure(go.Waterfall(
    x=["October", *m.index, "November"],
    measure=["absolute", *["relative"] * len(m), "total"],
    y=[m[10].sum(), *(m[11] - m[10]), 0])))
