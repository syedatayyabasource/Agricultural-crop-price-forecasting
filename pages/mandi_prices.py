from datetime import timedelta

import plotly.graph_objects as go
import streamlit as st

from components.data import UNIT, crop_varieties, load_data
from components.navbar import html, page_header, render_footer, render_navbar

render_navbar()
page_header("Mandi Prices",
            f"Historical Talagang Ghalla Mandi records. All prices are {UNIT}. "
            "These are historical records, not live prices.")

df = load_data()
cv = crop_varieties(df)
PALETTE = ["#1B5E3C", "#D6A64F", "#2F7DA8", "#B5523B", "#70A77A", "#7A5C99"]

# ----------------------------------------------------------------- styles
html("""<style>
:root{--g:#1B5E3C;--gd:#0E3022;--gold:#C99A2E;--mut:#6b6b5a;--line:#E6E0CC;--bg:#FBF9F1}
.mp-head{margin:1.8rem 0 .9rem}
.mp-eyebrow{color:var(--gold);font-size:.74rem;font-weight:700;letter-spacing:1.6px;text-transform:uppercase}
.mp-head h2{margin:.2rem 0 .25rem;font-size:1.5rem;color:var(--gd);padding:0}
.mp-sub{color:var(--mut);margin:0;line-height:1.6;font-size:.94rem}
.mp-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px;margin:.2rem 0 .4rem}
.mp-stat{background:#fff;border:1px solid var(--line);border-top:3px solid var(--g);border-radius:14px;
padding:1rem 1.1rem;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.mp-stat:nth-child(even){border-top-color:var(--gold)}
.mp-stat small{display:block;color:var(--mut);font-size:.7rem;text-transform:uppercase;letter-spacing:1px}
.mp-stat b{display:block;color:var(--gd);font-size:1.55rem;margin-top:.2rem}
.mp-note{color:var(--mut);font-size:.82rem;margin:.4rem 0 0}
.mp-flabel{color:var(--gd);font-weight:700;font-size:.92rem;margin-bottom:.2rem}
</style>""")


def head(eyebrow: str, title: str, sub: str = "") -> None:
    s = f'<p class="mp-sub">{sub}</p>' if sub else ""
    html(f'<div class="mp-head"><span class="mp-eyebrow">{eyebrow}</span><h2>{title}</h2>{s}</div>')


# ----------------------------------------------------------------- filters
head("Explore", "Filter records", "Choose a crop, variety, date range and level of detail.")
with st.container(border=True):
    f1, f2, f3, f4 = st.columns([1, 1, 2, 1])
    crop = f1.selectbox("Crop", ["All crops"] + list(cv))
    variety_options = ["All varieties"] + (cv[crop] if crop in cv else sorted(v for vs in cv.values() for v in vs))
    variety = f2.selectbox("Variety", variety_options)
    dmin, dmax = df["record_date"].min().date(), df["record_date"].max().date()
    default_start = max(dmin, dmax - timedelta(days=365))
    rng = f3.date_input("Date range", value=(default_start, dmax), min_value=dmin, max_value=dmax)
    agg = f4.selectbox("Detail", ["Daily", "Weekly", "Monthly"], index=1)

if not isinstance(rng, (tuple, list)) or len(rng) != 2:
    st.info("Select both a start and an end date.")
    st.stop()

mask = (df["record_date"].dt.date >= rng[0]) & (df["record_date"].dt.date <= rng[1])
if crop != "All crops":
    mask &= df["crop_name"] == crop
if variety != "All varieties":
    mask &= df["crop_variety"] == variety
view = df[mask]

if view.empty:
    st.warning("No records match these filters. Try a wider date range or a different variety.")
    render_footer()
    st.stop()

# ----------------------------------------------------------------- summary
head("Summary", "Price summary", f"Covers the filtered records only. Prices in {UNIT}.")
html(f"""<div class="mp-stats">
<div class="mp-stat"><small>Records</small><b>{len(view):,}</b></div>
<div class="mp-stat"><small>Avg modal</small><b>{view['modal_price_pkr_40kg'].mean():,.0f}</b></div>
<div class="mp-stat"><small>Lowest min</small><b>{view['minimum_price_pkr_40kg'].min():,}</b></div>
<div class="mp-stat"><small>Highest max</small><b>{view['maximum_price_pkr_40kg'].max():,}</b></div>
<div class="mp-stat"><small>Avg arrivals (t)</small><b>{view['arrival_quantity_tons'].mean():,.1f}</b></div>
</div>""")

# ----------------------------------------------------------------- trend chart
head("Trend", "Modal price over time")
rule = {"Daily": None, "Weekly": "W", "Monthly": "MS"}[agg]
fig = go.Figure()
groups = list(view.groupby(["crop_name", "crop_variety"]))
single = len(groups) == 1
for i, ((c, v), g) in enumerate(groups):
    g = g.set_index("record_date")[["minimum_price_pkr_40kg", "maximum_price_pkr_40kg", "modal_price_pkr_40kg"]]
    if rule:
        g = g.resample(rule).mean().dropna()
    color = PALETTE[i % len(PALETTE)]
    if single:
        fig.add_trace(go.Scatter(x=g.index, y=g["maximum_price_pkr_40kg"], line=dict(width=0),
                                 showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=g.index, y=g["minimum_price_pkr_40kg"], fill="tonexty",
                                 fillcolor="rgba(112,167,122,0.25)", line=dict(width=0), name="Min–max range",
                                 hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=g.index, y=g["modal_price_pkr_40kg"], mode="lines", name=f"{v} ({c})",
                             line=dict(color=color, width=2.4),
                             hovertemplate="%{x|%d %b %Y}<br>Modal: %{y:,.0f}<extra>" + v + "</extra>"))
fig.update_layout(
    title=dict(text=f"Modal price ({agg.lower()} average, {UNIT})", font=dict(size=15, color="#0E3022")),
    yaxis_title=UNIT, xaxis_title=None, hovermode="x unified", height=430,
    margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white", paper_bgcolor="white",
    legend=dict(orientation="h", y=-0.15), font=dict(color="#3d3d31"),
)
fig.update_yaxes(gridcolor="#E6EDE4", tickformat=",")
fig.update_xaxes(showgrid=False)
with st.container(border=True):
    st.plotly_chart(fig)

# ----------------------------------------------------------------- records table
head("Data", "Records", f"{len(view):,} records in the selected range, newest first.")
table = view.sort_values("record_date", ascending=False)[[
    "record_date", "crop_name", "crop_variety", "minimum_price_pkr_40kg",
    "maximum_price_pkr_40kg", "modal_price_pkr_40kg", "arrival_quantity_tons"]].rename(columns={
    "record_date": "Date", "crop_name": "Crop", "crop_variety": "Variety",
    "minimum_price_pkr_40kg": "Min (PKR/40 kg)", "maximum_price_pkr_40kg": "Max (PKR/40 kg)",
    "modal_price_pkr_40kg": "Modal (PKR/40 kg)", "arrival_quantity_tons": "Arrivals (tons)"})
st.dataframe(table, hide_index=True, height=360,
             column_config={"Date": st.column_config.DateColumn(format="DD MMM YYYY")})
st.download_button("Download filtered records (CSV)", table.to_csv(index=False).encode("utf-8"),
                   file_name="mandimind_filtered_records.csv", mime="text/csv")
render_footer()
