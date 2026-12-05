import streamlit as st

from components.data import DISCLAIMER, UNIT, load_data, overview
from components.navbar import html, page_header, render_footer, render_navbar
from components.visuals import about_image_src, icon

render_navbar()
page_header("About MandiMind",
            "An intelligent digital agricultural marketplace and market intelligence system.")

# ----------------------------------------------------------------- data
try:
    ov = overview(load_data())
    records = f"{ov['records']:,}"
    first, last = f"{ov['first_date']:%d %b %Y}", f"{ov['last_date']:%d %b %Y}"
    coverage = f"{records} records from {first} to {last}"
except Exception:
    records, first, last = "-", "-", "-"
    coverage = "the cleaned Talagang Ghalla Mandi dataset"


def section(eyebrow: str, title: str, sub: str = "") -> None:
    s = f'<p class="ab-sub">{sub}</p>' if sub else ""
    html(f'<div class="ab-head"><span class="ab-eyebrow">{eyebrow}</span><h2>{title}</h2>{s}</div>')


# ----------------------------------------------------------------- styles
html("""<style>
:root{--g:#1B5E3C;--gd:#0E3022;--gold:#C99A2E;--ink:#2b2b22;--mut:#6b6b5a;--line:#E6E0CC;--bg:#FBF9F1}
.ab-hero{position:relative;border-radius:20px;overflow:hidden;min-height:340px;display:flex;align-items:flex-end;
background-size:cover;background-position:center;box-shadow:0 14px 34px rgba(14,48,34,.22)}
.ab-hero:before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,48,34,.05) 0%,rgba(14,48,34,.9) 100%)}
.ab-hero-text{position:relative;padding:2.2rem 2.4rem;color:#fff;max-width:780px}
.ab-tag{display:inline-block;border:1px solid rgba(255,255,255,.5);color:#F0CF7E;font-weight:600;font-size:.72rem;
padding:.28rem .8rem;border-radius:999px;margin-bottom:.8rem;letter-spacing:1.2px}
.ab-hero-text h1{margin:0 0 .5rem;font-size:2.3rem;line-height:1.15;color:#fff}
.ab-hero-text p{margin:0;font-size:1.05rem;opacity:.92;line-height:1.6}
.ab-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));background:#fff;border:1px solid var(--line);
border-radius:16px;margin:-1.6rem 1.4rem 0;position:relative;box-shadow:0 8px 24px rgba(0,0,0,.08)}
.ab-stat{padding:1.1rem 1rem;text-align:center;border-right:1px solid var(--line)}
.ab-stat:last-child{border-right:none}
.ab-stat b{display:block;font-size:1.45rem;color:var(--g)}
.ab-stat span{font-size:.78rem;color:var(--mut);text-transform:uppercase;letter-spacing:.8px}
.ab-head{margin:2.6rem 0 1.1rem}
.ab-eyebrow{color:var(--gold);font-size:.74rem;font-weight:700;letter-spacing:1.6px;text-transform:uppercase}
.ab-head h2{margin:.2rem 0 .3rem;font-size:1.65rem;color:var(--gd);padding:0}
.ab-sub{color:var(--mut);margin:0;max-width:760px;line-height:1.6}
.ab-lead{color:var(--ink);line-height:1.75;font-size:1.02rem;max-width:900px}
.ab-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px}
.ab-card{background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden;
box-shadow:0 2px 10px rgba(0,0,0,.05);transition:transform .2s,box-shadow .2s}
.ab-card:hover{transform:translateY(-4px);box-shadow:0 12px 26px rgba(0,0,0,.11)}
.ab-card img.cover{width:100%;height:180px;object-fit:cover;display:block}
.ab-card .body{padding:1rem 1.2rem 1.25rem}
.ab-card h4{margin:0 0 .3rem;color:var(--gd);font-size:1.08rem}
.ab-card p{margin:0;color:#4a4a3d;font-size:.92rem;line-height:1.6}
.ab-feat{padding:1.4rem}
.ab-feat .ico{width:46px;height:46px;border-radius:12px;background:#EAF3EC;display:flex;align-items:center;
justify-content:center;margin-bottom:.8rem}
.ab-feat .ico img{width:26px;height:26px}
.ab-split{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));background:#fff;border:1px solid var(--line);
border-radius:18px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.ab-split img{width:100%;height:100%;min-height:260px;object-fit:cover;display:block}
.ab-split .txt{padding:1.8rem 2rem;color:#3d3d31;line-height:1.75;align-self:center}
.ab-split .txt b{color:var(--g)}
.ab-meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:1rem}
.ab-meta div{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:.6rem .8rem}
.ab-meta small{display:block;color:var(--mut);font-size:.7rem;text-transform:uppercase;letter-spacing:.8px}
.ab-meta span{font-weight:600;color:var(--gd);font-size:.92rem}
.ab-flow{display:flex;flex-wrap:wrap;gap:12px;margin-top:1.2rem}
.ab-fstep{flex:1 1 170px;position:relative;background:#fff;border:1px solid var(--line);border-top:3px solid var(--g);
border-radius:12px;padding:1rem 1.1rem}
.ab-fstep:not(:last-child):after{content:"\\2192";position:absolute;right:-16px;top:50%;transform:translateY(-50%);
color:var(--gold);font-size:1.2rem;font-weight:700;z-index:2}
.ab-fstep small{color:var(--gold);font-weight:700;letter-spacing:1px;font-size:.7rem}
.ab-fstep b{display:block;color:var(--gd);margin:.1rem 0 .25rem}
.ab-fstep span{font-size:.88rem;color:#4a4a3d;line-height:1.5}
.ab-scope{background:#fff;border:1px solid var(--line);border-left:5px solid var(--g);border-radius:14px;
padding:.4rem 1.6rem;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.ab-row{display:grid;grid-template-columns:200px 1fr;gap:1.2rem;padding:1rem 0;border-bottom:1px solid var(--line)}
.ab-row:last-child{border-bottom:none}
.ab-row b{color:var(--gd);font-size:.95rem}
.ab-row span{color:#4a4a3d;line-height:1.65;font-size:.94rem}
@media(max-width:700px){.ab-row{grid-template-columns:1fr;gap:.2rem}.ab-fstep:after{display:none}}
.ab-proj{background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden;box-shadow:0 4px 18px rgba(0,0,0,.07)}
.ab-proj-top{background:linear-gradient(135deg,#0E3022,#1B5E3C);color:#fff;padding:1.6rem 2rem}
.ab-proj-top small{color:#F0CF7E;font-size:.72rem;font-weight:700;letter-spacing:1.5px;text-transform:uppercase}
.ab-proj-top h3{margin:.35rem 0 0;color:#fff;font-size:1.35rem;line-height:1.4;padding:0}
.ab-proj-body{padding:.4rem 2rem}
.ab-prow{display:grid;grid-template-columns:170px 1fr;gap:1.2rem;padding:1rem 0;border-bottom:1px solid var(--line)}
.ab-prow:last-child{border-bottom:none}
.ab-prow b{color:var(--mut);font-size:.78rem;text-transform:uppercase;letter-spacing:1px;padding-top:.15rem}
.ab-prow span{color:var(--gd);font-size:1rem;line-height:1.6;font-weight:500}
.ab-badges{display:flex;flex-wrap:wrap;gap:8px}
.ab-badges i{font-style:normal;background:#EAF3EC;color:var(--g);border:1px solid #CFE3D5;border-radius:999px;
padding:.22rem .8rem;font-size:.82rem;font-weight:600}
.ab-quote{background:var(--bg);border-top:1px solid var(--line);padding:1.2rem 2rem;color:var(--gd);
font-style:italic;font-size:1.05rem;border-left:5px solid var(--gold)}
@media(max-width:700px){.ab-prow{grid-template-columns:1fr;gap:.2rem}}
.ab-credit{font-size:.76rem;color:#8a8a78;text-align:center;margin-top:2rem}
</style>""")

# ----------------------------------------------------------------- hero + stats
html(f"""<div class="ab-hero" style="background-image:url('{about_image_src("about_hero")}')">
<div class="ab-hero-text"><span class="ab-tag">EMPOWERING FARMERS THROUGH SMARTER MARKET INTELLIGENCE</span>
<h1>Intelligent Digital Agricultural Marketplace</h1>
<p>Historical mandi prices, machine-learning price estimates and a simple marketplace, together in one application.</p>
</div></div>
<div class="ab-stats">
<div class="ab-stat"><b>{records}</b><span>Price records</span></div>
<div class="ab-stat"><b>3</b><span>Crops covered</span></div>
<div class="ab-stat"><b>{first}</b><span>Data from</span></div>
<div class="ab-stat"><b>{last}</b><span>Data to</span></div>
</div>""")

# ----------------------------------------------------------------- purpose
section("Overview", "Purpose")
html("""<p class="ab-lead">Agricultural sellers and buyers need accessible information about historical mandi prices and a
practical estimate of the next recorded price. MandiMind brings historical market records, machine-learning estimates,
visualisations and a basic marketplace into one application. Forecasting is the central academic feature; the
marketplace and accounts support it.</p>""")
html(f"""<div class="ab-grid" style="margin-top:1.2rem">
<div class="ab-card ab-feat"><div class="ico"><img src="{icon("chart")}"></div><h4>Price Forecasting</h4>
<p>One-step-ahead estimate of the next recorded modal price using saved ML pipelines.</p></div>
<div class="ab-card ab-feat"><div class="ico"><img src="{icon("database")}"></div><h4>Market Records</h4>
<p>Explore minimum, maximum and modal prices with arrival quantities over time.</p></div>
<div class="ab-card ab-feat"><div class="ico"><img src="{icon("cart")}"></div><h4>Marketplace</h4>
<p>A basic marketplace where sellers and buyers can connect around the crops studied.</p></div>
<div class="ab-card ab-feat"><div class="ico"><img src="{icon("user")}"></div><h4>Accounts</h4>
<p>User accounts that support the marketplace and keep activity organised.</p></div>
</div>""")

# ----------------------------------------------------------------- market context
section("Market context", "Talagang Ghalla Mandi",
        "Talagang is a tehsil and district in Punjab, Pakistan. The Talagang Ghalla Mandi is the grain market this "
        "project studies, and the dataset covers wheat, rice and gram.")
html(f"""<div class="ab-grid">
<div class="ab-card"><img class="cover" src="{about_image_src("about_wheat")}"><div class="body"><h4>Wheat</h4>
<p>A staple crop and the most closely watched grain in the mandi.</p></div></div>
<div class="ab-card"><img class="cover" src="{about_image_src("about_rice")}"><div class="body"><h4>Rice</h4>
<p>Price records for the rice varieties traded at the market.</p></div></div>
<div class="ab-card"><img class="cover" src="{about_image_src("about_gram")}"><div class="body"><h4>Gram</h4>
<p>Chickpea (gram) prices and arrivals recorded across the dataset.</p></div></div>
<div class="ab-card"><img class="cover" src="{about_image_src("about_market")}"><div class="body"><h4>Mandi Marketplace</h4>
<p>Where growers and buyers meet, and where the price data comes from.</p></div></div>
</div>""")

# ----------------------------------------------------------------- data methodology
section("Data", "Data methodology")
html(f"""<div class="ab-split"><img src="{about_image_src("about_data")}">
<div class="txt">The app reads the project's cleaned dataset directly: <b>{coverage}</b>. Prices are recorded as
minimum, maximum and modal prices in <b>{UNIT}</b>, with arrival quantity in tons. The dataset's own
<code>record_basis</code> field labels it a <i>Project-Compiled Price Series</i>. It is a historical record set
compiled for this project, not a live market feed.
<div class="ab-meta">
<div><small>Records</small><span>{records}</span></div>
<div><small>Price unit</small><span>{UNIT}</span></div>
<div><small>Arrivals</small><span>Tons</span></div>
<div><small>Basis</small><span>Project-Compiled</span></div>
</div></div></div>""")

# ----------------------------------------------------------------- forecasting approach
section("Machine learning", "Forecasting approach")
html(f"""<div class="ab-split"><div class="txt">The saved scikit-learn pipelines estimate the
<b>next recorded modal price</b> (one step ahead). Inputs are the crop, the variety, the previous record's modal,
minimum and maximum prices and arrival quantity, plus the month, year and day-of-year of the forecast date.
Preprocessing (one-hot encoding of crop and variety) is part of the saved pipeline and is not modified.</div>
<img src="{about_image_src("about_ml")}"></div>""")
html("""<div class="ab-flow">
<div class="ab-fstep"><small>STEP 1</small><b>Select</b><span>Choose the crop and variety.</span></div>
<div class="ab-fstep"><small>STEP 2</small><b>Previous record</b><span>Modal, minimum and maximum price plus arrival quantity.</span></div>
<div class="ab-fstep"><small>STEP 3</small><b>Date features</b><span>Month, year and day-of-year of the forecast date.</span></div>
<div class="ab-fstep"><small>STEP 4</small><b>Pipeline</b><span>One-hot encoding of crop and variety is built into the saved pipeline.</span></div>
<div class="ab-fstep"><small>STEP 5</small><b>Estimate</b><span>The next recorded modal price is returned.</span></div>
</div>""")

# ----------------------------------------------------------------- scope & limitations
section("Transparency", "Scope and limitations",
        "What the estimates are, and what they are not, so results are read in the right context.")
html("""<div class="ab-scope">
<div class="ab-row"><b>Forecast horizon</b><span>Estimates are one-step-ahead, not guaranteed multi-day forecasts, and the app is not a live price feed.</span></div>
<div class="ab-row"><b>Input dependence</b><span>Predictions depend on the previous record; unusual market events are not captured.</span></div>
<div class="ab-row"><b>Coverage</b><span>Only crops and varieties present in the dataset can be forecast.</span></div>
<div class="ab-row"><b>Accuracy reporting</b><span>Accuracy figures are shown only when saved held-out evaluation results are supplied.</span></div>
<div class="ab-row"><b>Data storage</b><span>Marketplace and account data in this version are stored in local files for demonstration.</span></div>
</div>""")
html(f'<div class="mm-disclaimer" style="margin-top:1rem">{DISCLAIMER}</div>')

# ----------------------------------------------------------------- project info
section("Project", "Project information")
html("""<div class="ab-proj">
<div class="ab-proj-top"><small>Project title</small>
<h3>Agricultural Crop Price Forecasting Application Using Machine Learning</h3></div>
<div class="ab-proj-body">
<div class="ab-prow"><b>Full title</b><span>Intelligent Digital Agricultural Marketplace &amp; Market Intelligence System</span></div>
<div class="ab-prow"><b>Focus</b><span>One-step-ahead modal price estimates for wheat, rice and gram at the Talagang Ghalla Mandi</span></div>
<div class="ab-prow"><b>Built with</b><span><div class="ab-badges"><i>Machine Learning</i><i>scikit-learn</i><i>Streamlit</i><i>Python</i></div></span></div>
</div>
<div class="ab-quote">Empowering Farmers Through Smarter Market Intelligence.</div>
</div>""")

render_footer()