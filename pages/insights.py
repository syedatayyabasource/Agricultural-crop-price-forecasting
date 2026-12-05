import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.data import UNIT, crop_varieties, load_data
from components.navbar import page_header, render_footer, render_navbar

render_navbar()
page_header("Market Insights",
            f"Summaries computed directly from the historical records. Prices are {UNIT}.")

df = load_data()
cv = crop_varieties(df)
PALETTE = ["#1B5E3C", "#D6A64F", "#2F7DA8", "#B5523B", "#70A77A", "#7A5C99"]
LAYOUT = dict(height=400, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white", paper_bgcolor="white",
              legend=dict(orientation="h", y=-0.18))


def style(fig):
    fig.update_layout(**LAYOUT)
    fig.update_yaxes(gridcolor="#E6EDE4", tickformat=",")
    return fig


# --- coverage
st.markdown("## Data coverage")
cov = (df.groupby(["crop_name", "crop_variety"])
         .agg(Records=("record_id", "count"), First=("record_date", "min"), Last=("record_date", "max"))
         .reset_index().rename(columns={"crop_name": "Crop", "crop_variety": "Variety"}))
cov["First"], cov["Last"] = cov["First"].dt.date, cov["Last"].dt.date
st.dataframe(cov, hide_index=True)

varieties = df[["crop_name", "crop_variety"]].drop_duplicates().sort_values(["crop_name", "crop_variety"])
color_for = {v: PALETTE[i % len(PALETTE)] for i, v in enumerate(varieties["crop_variety"])}

# --- yearly average
st.markdown("## Average modal price by year")
crop = st.selectbox("Crop", list(cv), key="yearly_crop")
sub = df[df["crop_name"] == crop].assign(Year=lambda d: d["record_date"].dt.year)
yearly = sub.groupby(["Year", "crop_variety"])["modal_price_pkr_40kg"].mean().reset_index()
fig = go.Figure()
for v, g in yearly.groupby("crop_variety"):
    fig.add_scatter(x=g["Year"], y=g["modal_price_pkr_40kg"], mode="lines+markers", name=v,
                    line=dict(color=color_for[v]))
fig.update_layout(title=f"Mean modal price per calendar year, {crop} ({UNIT})")
fig.update_xaxes(dtick=1)
st.plotly_chart(style(fig))
st.caption("Each point is the mean of all modal prices recorded in that year. Years with partial coverage "
           f"({df['record_date'].min().year} and {df['record_date'].max().year}) average only the months present. "
           "Prices are nominal.")

# --- seasonality
st.markdown("## Seasonal pattern")
st.write("Prices rise over the years, so raw monthly averages would mix trend with season. Instead, each record is "
         "divided by the mean of its own variety and year, then averaged by calendar month. "
         "100 means 'equal to that year's average'.")
full_years = sub.groupby("Year").filter(lambda g: g["record_date"].dt.month.nunique() == 12)
if full_years.empty:
    st.info("No complete calendar years are available for this crop.")
else:
    full_years = full_years.copy()
    full_years["ymean"] = full_years.groupby(["crop_variety", "Year"])["modal_price_pkr_40kg"].transform("mean")
    full_years["idx"] = full_years["modal_price_pkr_40kg"] / full_years["ymean"] * 100
    full_years["Month"] = full_years["record_date"].dt.month
    seas = full_years.groupby(["Month", "crop_variety"])["idx"].mean().reset_index()
    fig = go.Figure()
    for v, g in seas.groupby("crop_variety"):
        fig.add_scatter(x=g["Month"], y=g["idx"], mode="lines+markers", name=v, line=dict(color=color_for[v]))
    fig.add_hline(y=100, line_dash="dot", line_color="#26332C")
    fig.update_layout(title=f"Seasonal index by month, {crop} (100 = yearly average)")
    fig.update_xaxes(tickmode="array", tickvals=list(range(1, 13)),
                     ticktext=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    st.plotly_chart(style(fig))
    st.caption(f"Uses only complete calendar years ({', '.join(map(str, sorted(full_years['Year'].unique())))}).")

# --- 12-month change
st.markdown("## Latest 12 months vs the 12 months before")
end = df["record_date"].max()
cur = df[df["record_date"] > end - pd.Timedelta(days=365)]
prev = df[(df["record_date"] <= end - pd.Timedelta(days=365)) & (df["record_date"] > end - pd.Timedelta(days=730))]
a = cur.groupby(["crop_name", "crop_variety"])["modal_price_pkr_40kg"].mean()
b = prev.groupby(["crop_name", "crop_variety"])["modal_price_pkr_40kg"].mean()
chg = pd.concat([a.rename("Latest 12 months"), b.rename("Previous 12 months")], axis=1).dropna().reset_index()
chg["Change (%)"] = (chg["Latest 12 months"] / chg["Previous 12 months"] - 1) * 100
chg = chg.rename(columns={"crop_name": "Crop", "crop_variety": "Variety"})
chg[["Latest 12 months", "Previous 12 months"]] = chg[["Latest 12 months", "Previous 12 months"]].round(0)
st.dataframe(chg, hide_index=True, column_config={
    "Change (%)": st.column_config.NumberColumn(format="%+.1f%%"),
    "Latest 12 months": st.column_config.NumberColumn("Latest 12 months avg modal (PKR/40 kg)", format="%d"),
    "Previous 12 months": st.column_config.NumberColumn("Previous 12 months avg modal (PKR/40 kg)", format="%d")})
st.caption(f"The 12-month windows end on the last record ({end:%d %b %Y}). Nominal prices, not inflation-adjusted.")
render_footer()
