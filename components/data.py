"""Dataset + model access for MandiMind. Pure pandas/sklearn logic (Streamlit only used for caching)."""
from __future__ import annotations

import math
import warnings
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

try:  # caching decorators; fall back to no-ops outside Streamlit (e.g. tests)
    import streamlit as st
    cache_data, cache_resource = st.cache_data, st.cache_resource
except ImportError:  # pragma: no cover
    def cache_data(*a, **k):
        return (lambda f: f) if not (a and callable(a[0])) else a[0]
    cache_resource = cache_data

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "data" / "Talagang_Ghalla_Mandi_Cleaned.csv"
EVALUATION_PATH = BASE_DIR / "data" / "model_evaluation.csv"
MODEL_FILES = {
    "Linear Regression": BASE_DIR / "models" / "linear_regression_model.pkl",
    "Random Forest": BASE_DIR / "models" / "random_forest_model.pkl",
}

UNIT = "PKR per 40 kg"
# Exact training schema: names AND order must not change.
FEATURES = [
    "crop_name", "crop_variety", "previous_modal_price", "previous_minimum_price",
    "previous_maximum_price", "previous_arrival_quantity", "month", "year", "day_of_year",
]
DISCLAIMER = (
    "Predictions are machine-learning-based estimates derived from historical Talagang "
    "Ghalla Mandi market records. Actual prices may vary depending on market conditions."
)
REQUIRED_COLUMNS = [
    "record_id", "record_date", "crop_name", "crop_variety", "minimum_price_pkr_40kg",
    "maximum_price_pkr_40kg", "modal_price_pkr_40kg", "arrival_quantity_tons",
]
MAX_FORECAST_DAYS = 366


class ForecastError(ValueError):
    """Raised for any user-facing validation problem in the forecast workflow."""


# ----------------------------------------------------------------------------- dataset
@cache_resource(show_spinner=False)  # cache_resource: no per-call copy of the 18,000-row frame
def load_data() -> pd.DataFrame:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}")
    df = pd.read_csv(DATASET_PATH, parse_dates=["record_date"])
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")
    return df.sort_values(["record_date", "record_id"], kind="stable").reset_index(drop=True)


def valid_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Rows usable as model input: finite, positive prices with min <= modal <= max, arrival >= 0."""
    num = df[["minimum_price_pkr_40kg", "maximum_price_pkr_40kg", "modal_price_pkr_40kg", "arrival_quantity_tons"]]
    ok = np.isfinite(num).all(axis=1)
    ok &= (df["minimum_price_pkr_40kg"] > 0)
    ok &= (df["minimum_price_pkr_40kg"] <= df["modal_price_pkr_40kg"])
    ok &= (df["modal_price_pkr_40kg"] <= df["maximum_price_pkr_40kg"])
    ok &= (df["arrival_quantity_tons"] >= 0)
    return df[ok]


def crop_varieties(df: pd.DataFrame) -> dict[str, list[str]]:
    return {c: sorted(g["crop_variety"].unique()) for c, g in df.groupby("crop_name")}


def overview(df: pd.DataFrame) -> dict:
    last = df.iloc[-1]
    return {
        "records": len(df),
        "crops": df["crop_name"].nunique(),
        "varieties": df.groupby(["crop_name", "crop_variety"]).ngroups,
        "first_date": df["record_date"].min().date(),
        "last_date": df["record_date"].max().date(),
        "latest_modal": int(last["modal_price_pkr_40kg"]),
        "latest_label": f"{last['crop_variety']} ({last['crop_name']})",
    }


def latest_by_variety(df: pd.DataFrame) -> pd.DataFrame:
    return (df.sort_values("record_date").groupby(["crop_name", "crop_variety"]).tail(1)
            .sort_values(["crop_name", "crop_variety"]).reset_index(drop=True))


def latest_record(df: pd.DataFrame, crop: str, variety: str) -> pd.Series:
    sub = df[(df["crop_name"] == crop) & (df["crop_variety"] == variety)]
    if sub.empty:
        raise ForecastError(f"No historical records exist for {variety} ({crop}). "
                            "Choose a crop and variety that appear in the dataset.")
    sub = valid_rows(sub)
    if sub.empty:
        raise ForecastError(f"No valid historical record is available for {variety} ({crop}).")
    return sub.sort_values("record_date").iloc[-1]


# ----------------------------------------------------------------------------- models
@cache_resource(show_spinner=False)
def load_models() -> tuple[dict, dict, list]:
    """Return (models, errors, notes). Never substitutes or trains a missing model."""
    import joblib
    models, errors, notes = {}, {}, []
    for name, path in MODEL_FILES.items():
        rel = path.relative_to(BASE_DIR)
        if not path.exists():
            errors[name] = f"Model file not found at {rel}."
            continue
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                model = joblib.load(path)
            for w in caught:
                if "InconsistentVersion" in type(w.message).__name__:
                    notes.append(f"{name}: {w.message}")
            if not hasattr(model, "predict"):
                raise TypeError("loaded object has no predict() method")
            expected = getattr(model, "feature_names_in_", None)
            if expected is not None and list(expected) != FEATURES:
                raise ValueError(f"pipeline expects {list(expected)}, which differs from the documented schema")
            models[name] = model
        except Exception as exc:  # report, don't crash the page
            hint = ""
            if "_RemainderColsList" in str(exc) or "sklearn" in str(exc).lower():
                hint = " The pickle was saved with scikit-learn 1.6.1; install it with: pip install scikit-learn==1.6.1"
            errors[name] = f"Could not load {rel}: {exc}.{hint}"
    return models, errors, notes


def load_evaluation() -> tuple[pd.DataFrame | None, str]:
    """Read saved held-out evaluation results. Returns (df or None, status message)."""
    if not EVALUATION_PATH.exists():
        return None, ("No evaluation file found. Place your saved held-out results at "
                      "data/model_evaluation.csv (columns: model, MAE, RMSE, MAPE) to display them here.")
    try:
        ev = pd.read_csv(EVALUATION_PATH)
    except Exception as exc:
        return None, f"Evaluation file could not be read: {exc}"
    ev.columns = [c.strip() for c in ev.columns]
    lower = {c.lower(): c for c in ev.columns}
    needed = ["model", "mae", "rmse", "mape"]
    if any(n not in lower for n in needed):
        return None, "Evaluation file must contain the columns: model, MAE, RMSE, MAPE."
    out = ev[[lower[n] for n in needed]].copy()
    out.columns = ["Model", "MAE", "RMSE", "MAPE"]
    return out, "ok"


def recommended_model(models: dict, evaluation: pd.DataFrame | None) -> tuple[str | None, str]:
    """Recommend only when saved evaluation evidence covers all loaded models (lowest RMSE wins)."""
    if len(models) == 1:
        only = next(iter(models))
        return None, f"Only {only} is available, so no model comparison is possible."
    if evaluation is None:
        return None, "No saved evaluation results were found, so no model is recommended."
    scores = {}
    for name in models:
        row = evaluation[evaluation["Model"].str.strip().str.lower() == name.lower()]
        if row.empty or not np.isfinite(pd.to_numeric(row["RMSE"], errors="coerce")).any():
            return None, f"The evaluation file has no RMSE for {name}, so no model is recommended."
        scores[name] = float(pd.to_numeric(row["RMSE"], errors="coerce").iloc[0])
    best = min(scores, key=scores.get)
    return best, f"{best} has the lowest RMSE in the saved evaluation results (" + ", ".join(
        f"{n}: {s:,.2f}" for n, s in scores.items()) + ")."


# ----------------------------------------------------------------------------- forecasting
def _finite_number(value, label: str, minimum: float | None = None) -> float:
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise ForecastError(f"{label} must be a number.")
    if not math.isfinite(x):
        raise ForecastError(f"{label} must be a finite number.")
    if minimum is not None and x < minimum:
        raise ForecastError(f"{label} must be at least {minimum:g}.")
    return x


def build_features(crop: str, variety: str, prev_modal, prev_min, prev_max, prev_arrival,
                   forecast_date: date, source_date: date) -> pd.DataFrame:
    """Validate inputs and return a one-row frame in the exact training schema/order."""
    if not isinstance(forecast_date, (date, datetime)):
        raise ForecastError("Please choose a valid forecast date.")
    fd = pd.Timestamp(forecast_date)
    sd = pd.Timestamp(source_date)
    if fd <= sd:
        raise ForecastError(f"The forecast date must be after the source record date ({sd.date()}).")
    if (fd - sd).days > MAX_FORECAST_DAYS:
        raise ForecastError(f"The forecast date must be within {MAX_FORECAST_DAYS} days of the source record.")
    modal = _finite_number(prev_modal, "Previous modal price", 1)
    pmin = _finite_number(prev_min, "Previous minimum price", 1)
    pmax = _finite_number(prev_max, "Previous maximum price", 1)
    arrival = _finite_number(prev_arrival, "Previous arrival quantity", 0)
    if not (pmin <= modal <= pmax):
        raise ForecastError("Prices must satisfy: minimum <= modal <= maximum.")
    row = {
        "crop_name": crop, "crop_variety": variety,
        "previous_modal_price": modal, "previous_minimum_price": pmin,
        "previous_maximum_price": pmax, "previous_arrival_quantity": arrival,
        "month": int(fd.month), "year": int(fd.year), "day_of_year": int(fd.dayofyear),
    }
    return pd.DataFrame([row], columns=FEATURES)


def run_forecast(df: pd.DataFrame, models: dict, crop: str, variety: str, forecast_date: date,
                 overrides: dict | None = None) -> dict:
    if not models:
        raise ForecastError("No forecasting model could be loaded. See the model status above.")
    if crop not in df["crop_name"].values or variety not in df.loc[df["crop_name"] == crop, "crop_variety"].values:
        raise ForecastError("That crop/variety combination does not exist in the dataset.")
    src = latest_record(df, crop, variety)
    vals = {
        "modal": src["modal_price_pkr_40kg"], "min": src["minimum_price_pkr_40kg"],
        "max": src["maximum_price_pkr_40kg"], "arrival": src["arrival_quantity_tons"],
    }
    user_edited = bool(overrides)
    if overrides:
        vals.update(overrides)
    X = build_features(crop, variety, vals["modal"], vals["min"], vals["max"], vals["arrival"],
                       forecast_date, src["record_date"].date())
    predictions, problems = {}, {}
    for name, model in models.items():
        try:
            y = float(np.asarray(model.predict(X)).ravel()[0])
            if not math.isfinite(y):
                raise ValueError("model returned a non-finite value")
            predictions[name] = y
        except Exception as exc:
            problems[name] = str(exc)
    if not predictions:
        raise ForecastError("The model(s) could not produce a prediction: " + "; ".join(problems.values()))
    return {
        "crop": crop, "variety": variety, "forecast_date": pd.Timestamp(forecast_date).date(),
        "source_date": src["record_date"].date(), "source_record_id": src["record_id"],
        "inputs": X.iloc[0].to_dict(), "user_edited": user_edited,
        "predictions": predictions, "problems": problems, "unit": UNIT,
    }
