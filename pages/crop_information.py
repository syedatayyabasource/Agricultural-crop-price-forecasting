import streamlit as st

from components.data import UNIT, crop_varieties, load_data
from components.navbar import html, page_header, render_footer, render_navbar
from components.visuals import crop_image_src

render_navbar()
page_header("Crop Information",
            "General crop background, plus actual price records for crops that appear in the dataset.")

# Editorial descriptions (general background, not dataset-derived).
CROPS = {
    "Wheat": "Pakistan's main staple grain, a rabi (winter) crop usually sown in October-December and harvested in April-May.",
    "Rice": "A kharif (summer) crop grown in flooded fields. Basmati is a long-grain aromatic type; IRRI types are higher-yielding coarse varieties.",
    "Gram": "Chickpea, a rabi pulse crop grown on rain-fed and light soils. Desi gram is small and dark; Kabuli gram is larger and cream-coloured.",
}
# Quick facts taken from the descriptions above.
FACTS = {
    "Wheat": [("Season", "Rabi (winter)"), ("Sown", "Oct - Dec"), ("Harvest", "Apr - May")],
    "Rice": [("Season", "Kharif (summer)"), ("Grown in", "Flooded fields"), ("Types", "Basmati, IRRI")],
    "Gram": [("Season", "Rabi (winter)"), ("Grown on", "Rain-fed, light soils"), ("Types", "Desi, Kabuli")],
}

df = load_data()
in_data = crop_varieties(df)

# ----------------------------------------------------------------- styles
html("""<style>
:root{--g:#1B5E3C;--gd:#0E3022;--gold:#C99A2E;--mut:#6b6b5a;--line:#E6E0CC;--bg:#FBF9F1}
.ci-head{margin:.6rem 0 1.1rem}
.ci-eyebrow{color:var(--gold);font-size:.74rem;font-weight:700;letter-spacing:1.6px;text-transform:uppercase}
.ci-head h2{margin:.2rem 0 .3rem;font-size:1.6rem;color:var(--gd);padding:0}
.ci-sub{color:var(--mut);margin:0;line-height:1.6}
.ci-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:20px}
.ci-card{background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden;
box-shadow:0 3px 14px rgba(0,0,0,.06);transition:transform .2s,box-shadow .2s}
.ci-card:hover{transform:translateY(-4px);box-shadow:0 14px 28px rgba(0,0,0,.12)}
.ci-img{position:relative}
.ci-img img{width:100%;height:200px;object-fit:cover;display:block}
.ci-img:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,48,34,0) 45%,rgba(14,48,34,.75))}
.ci-img h3{position:absolute;left:1.2rem;bottom:.8rem;margin:0;color:#fff;font-size:1.5rem;z-index:2;padding:0}
.ci-body{padding:1.1rem 1.3rem 1.3rem}
.ci-tag{display:inline-block;font-size:.72rem;font-weight:700;letter-spacing:.6px;padding:.22rem .7rem;border-radius:999px;
margin-bottom:.7rem}
.ci-tag.on{background:#EAF3EC;color:var(--g);border:1px solid #CFE3D5}
.ci-tag.off{background:#F1F0EA;color:#7a7a68;border:1px solid #DDDACB}
.ci-body p{color:#4a4a3d;font-size:.93rem;line-height:1.65;margin:0 0 .9rem}
.ci-facts{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:.9rem}
.ci-facts div{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:.5rem .6rem}
.ci-facts small{display:block;color:var(--mut);font-size:.64rem;text-transform:uppercase;letter-spacing:.8px}
.ci-facts span{font-weight:600;color:var(--gd);font-size:.82rem;line-height:1.3}
.ci-vlabel{font-size:.68rem;color:var(--mut);text-transform:uppercase;letter-spacing:1px;margin-bottom:.35rem}
.ci-pills{display:flex;flex-wrap:wrap;gap:6px}
.ci-pills i{font-style:normal;background:#FFF6DD;color:#7a5a12;border:1px solid #EBD79A;border-radius:999px;
padding:.18rem .7rem;font-size:.8rem;font-weight:600}
.ci-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));background:#fff;border:1px solid var(--line);
border-radius:14px;margin:.4rem 0 1.1rem;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.ci-stat{padding:.9rem 1rem;text-align:center;border-right:1px solid var(--line)}
.ci-stat:last-child{border-right:none}
.ci-stat b{display:block;font-size:1.3rem;color:var(--g)}
.ci-stat span{font-size:.72rem;color:var(--mut);text-transform:uppercase;letter-spacing:.8px}
</style>""")


def head(eyebrow: str, title: str, sub: str = "") -> None:
    s = f'<p class="ci-sub">{sub}</p>' if sub else ""
    html(f'<div class="ci-head"><span class="ci-eyebrow">{eyebrow}</span><h2>{title}</h2>{s}</div>')


# ----------------------------------------------------------------- crop cards
head("Overview", "Crops at the Talagang Ghalla Mandi",
     "Background on each crop, and which of them have price records in the dataset.")
cards = []
for crop, desc in CROPS.items():
    if crop in in_data:
        tag = '<span class="ci-tag on">PRICE RECORDS AVAILABLE</span>'
        pills = "".join(f"<i>{v}</i>" for v in in_data[crop])
        vblock = f'<div class="ci-vlabel">Varieties in dataset</div><div class="ci-pills">{pills}</div>'
    else:
        tag = '<span class="ci-tag off">NO PRICE RECORDS IN DATASET</span>'
        vblock = ""
    facts = "".join(f"<div><small>{k}</small><span>{v}</span></div>" for k, v in FACTS.get(crop, []))
    cards.append(
        f'<div class="ci-card"><div class="ci-img"><img src="{crop_image_src(crop)}" alt="{crop}"><h3>{crop}</h3></div>'
        f'<div class="ci-body">{tag}<p>{desc}</p><div class="ci-facts">{facts}</div>{vblock}</div></div>')
html('<div class="ci-grid">' + "".join(cards) + "</div>")

# ----------------------------------------------------------------- crop details
head("Dataset", "Crop details", "Summary of the historical price records for a selected crop.")
if not in_data:
    st.info("No crops with price records were found in the dataset.")
    render_footer()
    st.stop()

crop = st.selectbox("Select a crop with dataset records", list(in_data))
sub = df[df["crop_name"] == crop]
st.write(CROPS.get(crop, ""))

html(f"""<div class="ci-stats">
<div class="ci-stat"><b>{len(sub):,}</b><span>Records</span></div>
<div class="ci-stat"><b>{sub["crop_variety"].nunique()}</b><span>Varieties</span></div>
<div class="ci-stat"><b>{sub["record_date"].min():%d %b %Y}</b><span>First record</span></div>
<div class="ci-stat"><b>{sub["record_date"].max():%d %b %Y}</b><span>Last record</span></div>
</div>""")

rows = []
for v, g in sub.groupby("crop_variety"):
    rows.append({
        "Variety": v, "Records": len(g),
        "First record": g["record_date"].min().date(), "Last record": g["record_date"].max().date(),
        f"Avg modal ({UNIT})": round(g["modal_price_pkr_40kg"].mean()),
        f"Lowest min ({UNIT})": int(g["minimum_price_pkr_40kg"].min()),
        f"Highest max ({UNIT})": int(g["maximum_price_pkr_40kg"].max()),
        f"Latest modal ({UNIT})": int(g.sort_values("record_date")["modal_price_pkr_40kg"].iloc[-1]),
    })
st.dataframe(rows, hide_index=True, use_container_width=True)
st.caption("Computed from all historical records for each variety; prices are nominal and not inflation-adjusted.")
c1, c2, _ = st.columns([1.3, 1.3, 4])
with c1:
    st.page_link("pages/mandi_prices.py", label="View price history →")
with c2:
    st.page_link("pages/forecasting.py", label="Forecast this crop →")

render_footer()