import re
from datetime import timedelta
from html import escape as esc
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.data import (DISCLAIMER, MAX_FORECAST_DAYS, UNIT, ForecastError, crop_varieties,
                             latest_record, load_data, load_evaluation, load_models,
                             recommended_model, run_forecast)
from components.navbar import html, page_header, render_footer, render_navbar

render_navbar()
page_header("AI Forecasting",
            "Estimate the next recorded modal price from the previous record using the saved "
            f"scikit-learn pipelines. All prices are {UNIT}.")

df = load_data()
cv = crop_varieties(df)
models, model_errors, model_notes = load_models()
evaluation, eval_status = load_evaluation()

# ----------------------------------------------------------------- evaluation helpers
EVAL_FALLBACK = Path(__file__).resolve().parent.parent / "data" / "week14_model_evaluation.csv"
_CANON = {"linearregression": "Linear Regression", "randomforest": "Random Forest"}


def normalise_eval(raw: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with the column names components.data expects: Model, MAE, RMSE, MAPE (and 'MAPE (%)').
    The original table is left untouched, so what the user sees is exactly what the file contains."""
    out = raw.copy()
    out.columns = [str(c).strip() for c in out.columns]
    low = {c.lower(): c for c in out.columns}

    # Model column (case-insensitive; if missing, the first column is treated as the model name)
    if "model" in low:
        if low["model"] != "Model":
            out = out.rename(columns={low["model"]: "Model"})
    else:
        out = out.rename(columns={out.columns[0]: "Model"})

    for want in ("MAE", "RMSE"):
        src = low.get(want.lower())
        if src and src != want:
            out = out.rename(columns={src: want})

    mape_src = next((c for c in out.columns if c.lower().startswith("mape")), None)
    if mape_src:
        if "MAPE" not in out.columns:
            out["MAPE"] = out[mape_src]
        if "MAPE (%)" not in out.columns:
            out["MAPE (%)"] = out[mape_src]

    def canon(value) -> str:
        key = re.sub(r"[^a-z]", "", str(value).lower())
        for prefix, name in _CANON.items():
            if key.startswith(prefix):
                return name
        return str(value).strip()

    out["Model"] = out["Model"].map(canon)
    return out


def safe_recommended(models_: dict, evaluation_):
    """Use components.data.recommended_model, but never let a table-format problem crash the page."""
    try:
        return recommended_model(models_, evaluation_)
    except Exception:
        pass
    if evaluation_ is None or not models_:
        return None, "no evaluation file is available to compare the models."
    for metric in ("RMSE", "MAE", "MAPE"):
        if metric not in evaluation_.columns:
            continue
        scores = {}
        for name in models_:
            row = evaluation_[evaluation_["Model"] == name]
            if not row.empty:
                value = pd.to_numeric(row.iloc[0][metric], errors="coerce")
                if pd.notna(value):
                    scores[name] = float(value)
        if scores:
            best = min(scores, key=scores.get)
            return best, f"lowest {metric} in the saved evaluation file."
    return None, "the evaluation file has no comparable metrics for the loaded models."


# Fallback: data/week14_model_evaluation.csv (columns: Model, MAE, RMSE, MAPE (%)) when the standard
# data/model_evaluation.csv is not found.
eval_display = evaluation  # what the user sees (file's own column names)
if evaluation is None and EVAL_FALLBACK.exists():
    try:
        eval_display = pd.read_csv(EVAL_FALLBACK)
        evaluation = eval_display
    except Exception as exc:
        eval_status = f"Could not read {EVAL_FALLBACK.name}: {exc}"

if evaluation is not None:
    try:
        evaluation = normalise_eval(evaluation)
    except Exception as exc:
        eval_status = f"The evaluation table could not be read: {exc}"
        evaluation = None

# ----------------------------------------------------------------- styles
html("""<style>
:root{--g:#1B5E3C;--gd:#0E3022;--gold:#C99A2E;--mut:#6b6b5a;--line:#E6E0CC;--bg:#FBF9F1}
.fc-head{margin:1.8rem 0 .9rem}
.fc-eyebrow{color:#B8860B;font-size:.74rem;font-weight:700;letter-spacing:1.6px;text-transform:uppercase}
.fc-head h2{margin:.2rem 0 .25rem;font-size:1.5rem;color:#0E3022;padding:0}
.fc-sub{color:#6b6b5a;margin:0;line-height:1.6;font-size:.94rem}
.fc-status{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.fc-chip{display:flex;gap:12px;align-items:flex-start;background:#fff;border:1px solid #E6E0CC;border-radius:14px;
padding:.9rem 1.1rem;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.fc-dot{width:12px;height:12px;border-radius:50%;margin-top:.35rem;flex:none}
.fc-chip.ok .fc-dot{background:#2E9B5F;box-shadow:0 0 0 4px #DDF1E5}
.fc-chip.bad .fc-dot{background:#C0432F;box-shadow:0 0 0 4px #F7DDD8}
.fc-chip b{display:block;color:#0E3022}
.fc-chip span{color:#6b6b5a;font-size:.85rem;line-height:1.5}
.fc-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:.3rem 0 .6rem}
.fc-stat{background:#fff;border:1px solid #E6E0CC;border-top:3px solid #1B5E3C;border-radius:14px;padding:.9rem 1.1rem;
box-shadow:0 2px 10px rgba(0,0,0,.05)}
.fc-stat:nth-child(even){border-top-color:#C99A2E}
.fc-stat small{display:block;color:#6b6b5a;font-size:.7rem;text-transform:uppercase;letter-spacing:1px}
.fc-stat b{display:block;color:#0E3022;font-size:1.45rem;margin-top:.15rem}
.fc-results{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px;margin:.4rem 0 .6rem}
.fc-res{background:#fff;border:1px solid #E6E0CC;border-radius:18px;padding:1.4rem 1.6rem;box-shadow:0 3px 14px rgba(0,0,0,.06)}
.fc-res.rec{border:2px solid #C99A2E;background:linear-gradient(180deg,#FFFBEF,#fff)}
.fc-res .nm{color:#0E3022;font-weight:700;font-size:1rem;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.fc-badge{background:#C99A2E;color:#1d1503;font-size:.66rem;font-weight:700;letter-spacing:1px;padding:.15rem .6rem;border-radius:999px}
.fc-res .pr{color:#1B5E3C;font-size:2.4rem;font-weight:800;line-height:1.15;margin:.5rem 0 .1rem}
.fc-res .un{color:#6b6b5a;font-size:.85rem}
.fc-res .dl{margin-top:.8rem;padding-top:.7rem;border-top:1px solid #E6E0CC;color:#3d3d31;font-size:.92rem}
.fc-up{color:#1B7F4B;font-weight:700}.fc-down{color:#B5523B;font-weight:700}
.fc-warn{color:#8a5a00;font-size:.85rem;margin-top:.5rem}
.fc-hint{background:#FFF8E6;border:1px solid #EBD79A;color:#5a4a12;border-radius:12px;padding:.8rem 1rem;font-size:.92rem}
</style>""")


def head(eyebrow: str, title: str, sub: str = "") -> None:
    s = f'<p class="fc-sub">{sub}</p>' if sub else ""
    html(f'<div class="fc-head"><span class="fc-eyebrow">{eyebrow}</span><h2>{title}</h2>{s}</div>')


def tiles(items) -> None:
    html('<div class="fc-stats">' + "".join(
        f'<div class="fc-stat"><small>{k}</small><b>{v}</b></div>' for k, v in items) + "</div>")


# ----------------------------------------------------------------- model status
head("Models", "Model status")
chips = []
for name in ["Linear Regression", "Random Forest"]:
    if name in models:
        chips.append(f'<div class="fc-chip ok"><div class="fc-dot"></div><div><b>{name}</b><span>Loaded and ready</span></div></div>')
    else:
        chips.append(f'<div class="fc-chip bad"><div class="fc-dot"></div><div><b>{name}</b>'
                     f'<span>Unavailable. {esc(str(model_errors.get(name, "")))}</span></div></div>')
html('<div class="fc-status">' + "".join(chips) + "</div>")
for n in model_notes:
    st.caption(f"⚠ {n}")
if not models:
    st.warning("No model is available, so forecasts cannot be produced. Fix the issue(s) above and reload.")

# ----------------------------------------------------------------- step 1
head("Step 1", "Choose crop and variety")
with st.container(border=True):
    c1, c2 = st.columns(2)
    crop = c1.selectbox("Crop", list(cv))
    variety = c2.selectbox("Variety", cv[crop])

try:
    src = latest_record(df, crop, variety)
except ForecastError as exc:
    st.error(str(exc))
    render_footer()
    st.stop()

# ----------------------------------------------------------------- step 2
head("Step 2", "Previous record used as model input",
     f"Latest valid historical record for {variety} ({crop}) · record {src['record_id']} · "
     f"dated {src['record_date']:%d %b %Y}")
tiles([("Previous modal", f"{int(src['modal_price_pkr_40kg']):,}"),
       ("Previous minimum", f"{int(src['minimum_price_pkr_40kg']):,}"),
       ("Previous maximum", f"{int(src['maximum_price_pkr_40kg']):,}"),
       ("Arrivals (tons)", f"{src['arrival_quantity_tons']:.2f}")])

override = None
with st.expander("Edit previous-record values (what-if scenario)"):
    st.caption("Values you change here are **user-provided inputs**, not dataset records.")
    edit = st.checkbox("Use my own previous-record values")
    e = st.columns(4)
    ov_modal = e[0].number_input("Modal", value=float(src["modal_price_pkr_40kg"]), min_value=0.0, step=10.0, disabled=not edit)
    ov_min = e[1].number_input("Minimum", value=float(src["minimum_price_pkr_40kg"]), min_value=0.0, step=10.0, disabled=not edit)
    ov_max = e[2].number_input("Maximum", value=float(src["maximum_price_pkr_40kg"]), min_value=0.0, step=10.0, disabled=not edit)
    ov_arr = e[3].number_input("Arrivals (tons)", value=float(src["arrival_quantity_tons"]), min_value=0.0, step=0.5, disabled=not edit)
    if edit:
        override = {"modal": ov_modal, "min": ov_min, "max": ov_max, "arrival": ov_arr}

# ----------------------------------------------------------------- step 3
head("Step 3", "Choose the forecast date")
src_date = src["record_date"].date()
with st.container(border=True):
    fdate = st.date_input("Forecast date", value=src_date + timedelta(days=1),
                          min_value=src_date + timedelta(days=1),
                          max_value=src_date + timedelta(days=MAX_FORECAST_DAYS),
                          help="Must be after the source record. Month, year and day of year are derived from this date.")
    st.caption("The models were built for one-step-ahead estimates: the next recorded price after the previous record. "
               "Dates far from the source record only change the date features; they are not a multi-day forecast.")

signature = (crop, variety, fdate, tuple(sorted(override.items())) if override else None)
if st.button("Estimate next price", type="primary", disabled=not models):
    try:
        with st.spinner("Running models…"):
            st.session_state["fc_result"] = run_forecast(df, models, crop, variety, fdate, override)
            st.session_state["fc_sig"] = signature
    except ForecastError as exc:
        st.session_state.pop("fc_result", None)
        st.error(str(exc))
    except Exception as exc:
        st.session_state.pop("fc_result", None)
        st.error(f"Unexpected error while forecasting: {exc}")

# ----------------------------------------------------------------- results
res = st.session_state.get("fc_result")
if res and st.session_state.get("fc_sig") != signature:
    # Results are hidden when any input changes, so say so instead of silently showing nothing.
    html('<div class="fc-hint">Your inputs have changed since the last estimate. '
         'Click <b>Estimate next price</b> again to see updated results.</div>')
elif res:
    head("Results", "Estimated next modal price")
    preds = res["predictions"]
    rec, why = safe_recommended(models, evaluation)
    prev = res["inputs"]["previous_modal_price"]
    cards = []
    for name in ["Linear Regression", "Random Forest"]:
        if name in preds:
            y = preds[name]
            delta = y - prev
            cls = "fc-up" if delta >= 0 else "fc-down"
            arrow = "▲" if delta >= 0 else "▼"
            badge = '<span class="fc-badge">RECOMMENDED</span>' if rec == name else ""
            warn = '<div class="fc-warn">⚠ Non-positive output: not a meaningful price.</div>' if y <= 0 else ""
            cards.append(
                f'<div class="fc-res {"rec" if rec == name else ""}"><div class="nm">{name} {badge}</div>'
                f'<div class="pr">{y:,.0f}</div><div class="un">{UNIT} · for {res["forecast_date"]:%d %b %Y}</div>'
                f'<div class="dl"><span class="{cls}">{arrow} {delta:+,.0f}</span> vs previous modal ({prev:,.0f})</div>{warn}</div>')
        else:
            reason = esc(str(res["problems"].get(name) or model_errors.get(name, "Model not available.")))
            cards.append(f'<div class="fc-res"><div class="nm">{name}</div><div class="pr">N/A</div>'
                         f'<div class="un">{reason}</div></div>')
    html('<div class="fc-results">' + "".join(cards) + "</div>")
    st.caption(f"Recommended model: {rec + ' — ' if rec else ''}{why}")
    if res["user_edited"]:
        st.warning("These results use previous-record values you entered yourself, not dataset values.")
    else:
        st.caption(f"Inputs from dataset record {res['source_record_id']} dated {res['source_date']:%d %b %Y}.")

    # comparison chart
    names = list(preds)
    fig = go.Figure()
    fig.add_bar(x=names, y=[preds[n] for n in names], marker_color=["#1B5E3C", "#D6A64F"][:len(names)],
                text=[f"{preds[n]:,.0f}" for n in names], textposition="outside", name="Estimate")
    fig.add_hline(y=prev, line_dash="dash", line_color="#26332C",
                  annotation_text=f"Previous modal {prev:,.0f}", annotation_position="top left")
    fig.update_layout(title=dict(text=f"Model comparison ({UNIT})", font=dict(size=15, color="#0E3022")),
                      height=360, showlegend=False, margin=dict(l=10, r=10, t=50, b=10),
                      plot_bgcolor="white", paper_bgcolor="white", font=dict(color="#3d3d31"))
    fig.update_yaxes(gridcolor="#E6EDE4", tickformat=",", title=UNIT)
    with st.container(border=True):
        st.plotly_chart(fig)

    # historical context
    hist = df[(df["crop_name"] == crop) & (df["crop_variety"] == variety)].tail(120)
    hf = go.Figure()
    hf.add_scatter(x=hist["record_date"], y=hist["modal_price_pkr_40kg"], mode="lines", name="Historical modal",
                   line=dict(color="#1B5E3C"))
    for n, color in zip(names, ["#1B5E3C", "#D6A64F"]):
        hf.add_scatter(x=[res["forecast_date"]], y=[preds[n]], mode="markers", name=f"{n} estimate",
                       marker=dict(size=12, color=color, symbol="diamond", line=dict(width=2, color="white")))
    hf.update_layout(title=dict(text=f"Recent history: last 120 {variety} records ({UNIT})",
                                font=dict(size=15, color="#0E3022")),
                     height=360, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white", paper_bgcolor="white",
                     legend=dict(orientation="h", y=-0.2), font=dict(color="#3d3d31"))
    hf.update_yaxes(gridcolor="#E6EDE4", tickformat=",")
    with st.container(border=True):
        st.plotly_chart(hf)

    with st.expander("Exact model input row"):
        st.json({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res["inputs"].items()})

# ----------------------------------------------------------------- evaluation
head("Evaluation", "Model evaluation")
if eval_display is not None:
    st.dataframe(eval_display, hide_index=True)
    st.caption("Values are read unchanged from the saved evaluation file in the data folder. They are only as valid as the held-out "
               "split that produced that file. MAE and RMSE are in PKR per 40 kg; MAPE is a percentage. "
               "Lower is better for all three.")
else:
    st.info(eval_status)

html(f'<div class="mm-disclaimer">{DISCLAIMER}</div>')
render_footer()