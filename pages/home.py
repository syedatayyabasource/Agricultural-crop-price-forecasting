import streamlit as st

from components import store
from components.data import UNIT, latest_by_variety, load_data, overview
from components.navbar import html, render_footer, render_navbar
from components.visuals import icon, image_src, sparkline

render_navbar()

try:
    df = load_data()
    ov = overview(df)
except Exception as exc:
    st.error(f"The dataset could not be loaded: {exc}")
    st.stop()

latest = latest_by_variety(df)

# ------------------------------------------------------------------ hero
html(f"""
<div class="hx">
  <img class="bg" src="{image_src('hero')}" alt="Wheat field at sunrise">
  <div class="shade"></div>
  <div class="inner">
    <div class="eyebrow">Talagang Ghalla Mandi &middot; Punjab, Pakistan</div>
    <div class="hx-title">Empowering Farmers Through <em>Smarter Market Intelligence</em></div>
    <p class="hx-lead">Explore years of real mandi price records and get machine-learning estimates of the
    next recorded price for wheat, rice and gram.</p>
    <div class="hx-badges">
      <span>{ov['records']:,} real records</span><span>{UNIT}</span><span>Updated to {ov['last_date']:%d %b %Y}</span>
    </div>
  </div>
</div>
""")

with st.container(key="cta"):
    c1, c2, _ = st.columns([1.3, 1.3, 4])
    with c1:
        st.page_link("pages/forecasting.py", label="Try AI Forecasting  →")
    with c2:
        st.page_link("pages/mandi_prices.py", label="Browse Mandi Prices  →")

# ------------------------------------------------------------------ stats
html(f"""
<div class="stats">
  <div><b>{ov['records']:,}</b><span>Historical records</span></div>
  <div><b>{ov['crops']}</b><span>Crops tracked</span></div>
  <div><b>{ov['varieties']}</b><span>Crop varieties</span></div>
  <div><b>{ov['first_date']:%Y} &ndash; {ov['last_date']:%Y}</b><span>Years of coverage</span></div>
</div>
""")

# ------------------------------------------------------------------ featured crops
html("""<div class="sec"><div class="eyebrow dark">Featured crops</div>
<div class="sec-title">What the mandi is trading</div>
<p class="sec-sub">Latest records from the dataset, with the last 90 days of the average modal price.</p></div>""")

cards = []
for crop in sorted(latest["crop_name"].unique()):
    rows = latest[latest["crop_name"] == crop]
    daily = df[df["crop_name"] == crop].groupby("record_date")["modal_price_pkr_40kg"].mean().tail(90)
    chg = (daily.iloc[-1] / daily.iloc[0] - 1) * 100 if len(daily) > 1 else 0
    cls = "up" if chg >= 0 else "down"
    pills = "".join(f'<span class="mm-pill">{v}</span>' for v in rows["crop_variety"])
    cards.append(f"""
    <div class="ccard">
      <img class="cimg" src="{image_src(crop.lower())}" alt="{crop}">
      <div class="cbody">
        <div class="ctitle">{crop}</div>
        <div>{pills}</div>
        <div class="cprice">{int(rows['modal_price_pkr_40kg'].mean()):,} <small>{UNIT}</small></div>
        <div class="csub">Average latest modal price &middot; {rows['record_date'].max():%d %b %Y}</div>
        <img class="spark" src="{sparkline(daily.tolist())}" alt="90-day trend">
        <div class="csub"><span class="chg {cls}">{chg:+.1f}%</span> over the last 90 days of records</div>
      </div>
    </div>""")
html(f'<div class="grid3">{"".join(cards)}</div>')

# ------------------------------------------------------------------ snapshot table
html("""<div class="sec"><div class="eyebrow dark">Price snapshot</div>
<div class="sec-title">Most recent record for each variety</div></div>""")
body = "".join(
    f"<tr><td><b>{r.crop_variety}</b><br><span class='csub'>{r.crop_name}</span></td>"
    f"<td>{r.record_date:%d %b %Y}</td><td>{r.minimum_price_pkr_40kg:,}</td><td>{r.maximum_price_pkr_40kg:,}</td>"
    f"<td class='hl'>{r.modal_price_pkr_40kg:,}</td><td>{r.arrival_quantity_tons:.1f}</td></tr>"
    for r in latest.itertuples())
html(f"""<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Variety</th><th>Record date</th>
<th>Min</th><th>Max</th><th>Modal</th><th>Arrivals (t)</th></tr></thead><tbody>{body}</tbody></table></div>
<p class="csub" style="margin-top:.5rem">Prices in {UNIT}. Historical records, not live prices.</p>""")

# ------------------------------------------------------------------ how it works
html(f"""<div class="sec"><div class="eyebrow dark">How forecasting works</div>
<div class="sec-title">From the last record to the next estimate</div></div>
<div class="grid3">
  <div class="step"><div class="ico"><img src="{icon('crop')}" alt=""></div><div class="num">Step 1</div>
    <h4>Pick a crop and variety</h4><p>MandiMind finds the latest valid historical record for exactly that combination.</p></div>
  <div class="step"><div class="ico"><img src="{icon('calendar')}" alt=""></div><div class="num">Step 2</div>
    <h4>Choose a forecast date</h4><p>The date must come after that record. Month, year and day of year are derived from it.</p></div>
  <div class="step"><div class="ico"><img src="{icon('chart')}" alt=""></div><div class="num">Step 3</div>
    <h4>Compare model estimates</h4><p>The saved scikit-learn pipelines estimate the next recorded modal price from the previous record.</p></div>
</div>""")

# ------------------------------------------------------------------ marketplace
active = [l for l in store.read("listings.json", []) if l.get("status") == "active"]
count_line = (f"<b>{len(active)}</b> active listing(s) from registered members right now."
              if active else "No listings have been posted yet. Be the first to list your produce.")
html(f"""
<div class="split">
  <img src="{image_src('marketplace')}" alt="Sacks of wheat, rice and gram">
  <div>
    <div class="eyebrow dark">Marketplace</div>
    <div class="sec-title">Sell directly. Buy with confidence.</div>
    <p class="sec-sub">Farmers and traders post produce with a price in {UNIT}; buyers send purchase requests,
    and sellers accept or reject them.</p>
    <ul class="ticks"><li>Search by crop, variety and location</li><li>Role-based accounts for farmers, traders and buyers</li>
    <li>Every listing comes from a real member, no sample sellers</li></ul>
    <p class="csub">{count_line}</p>
  </div>
</div>
""")
with st.container(key="cta2"):
    c1, _ = st.columns([1.3, 5])
    with c1:
        st.page_link("pages/marketplace.py", label="Open the Marketplace  →")

# ------------------------------------------------------------------ benefits
html(f"""<div class="sec"><div class="eyebrow dark">Why MandiMind</div>
<div class="sec-title">Built to be trusted</div></div>
<div class="grid3">
  <div class="step"><div class="ico"><img src="{icon('database')}" alt=""></div>
    <h4>Grounded in real records</h4><p>Every price comes from the Talagang Ghalla Mandi record set, with the unit always stated.</p></div>
  <div class="step"><div class="ico"><img src="{icon('shield')}" alt=""></div>
    <h4>Transparent estimates</h4><p>Outputs are labelled as estimates. Limitations and evaluation evidence are shown, never invented.</p></div>
  <div class="step"><div class="ico"><img src="{icon('grid')}" alt=""></div>
    <h4>One place for the market</h4><p>Prices, forecasting, insights and a basic marketplace in a single, simple interface.</p></div>
</div>
<div class="banner"><div><div class="banner-t">Ready to see the next estimate?</div>
<div class="banner-s">Choose a crop, pick a date and compare the models side by side.</div></div></div>
""")
with st.container(key="cta3"):
    c1, _ = st.columns([1.3, 5])
    with c1:
        st.page_link("pages/forecasting.py", label="Start forecasting  →")

render_footer()