
import os
import joblib
import pandas as pd
import streamlit as st

from datetime import timedelta

# --------------------------------
# 1. Application Configuration
# --------------------------------

st.set_page_config(
    page_title="Talagang Ghalla Mandi | Crop Price Forecasting",
    page_icon="🌾",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def find_file(candidates):
    for path in candidates:
        full_path = os.path.join(BASE_DIR, path)
        if os.path.exists(full_path):
            return full_path
    return None


# --------------------------------
# 2. Load Dataset and Models
# --------------------------------

@st.cache_data
def load_dataset(path):
    data = pd.read_csv(path)

    data["record_date"] = pd.to_datetime(
        data["record_date"], errors="coerce"
    )

    numeric_columns = [
        "minimum_price_pkr_40kg",
        "maximum_price_pkr_40kg",
        "modal_price_pkr_40kg",
        "arrival_quantity_tons"
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col].astype(str).str.replace(",", ""),
            errors="coerce"
        )

    data["crop_name"] = data["crop_name"].astype(str).str.strip()
    data["crop_variety"] = data["crop_variety"].astype(str).str.strip()

    return data


@st.cache_resource
def load_model(path):
    return joblib.load(path)


dataset_path = find_file([
    "data/cleaned_dataset.csv",
    "Talagang_Ghalla_Mandi_Cleaned.csv"
])

lr_path = find_file([
    "models/linear_regression_model.pkl",
    "linear_regression_model.pkl"
])

rf_path = find_file([
    "models/random_forest_model.pkl",
    "random_forest_model.pkl"
])

evaluation_path = find_file([
    "week14_model_evaluation.csv",
    "documentation/week14_model_evaluation.csv"
])

if not dataset_path or not lr_path or not rf_path:
    st.error(
        "Required dataset or model files are missing. "
        "Please check the project folder structure."
    )
    st.stop()

df = load_dataset(dataset_path)

lr_model = load_model(lr_path)
rf_model = load_model(rf_path)


# --------------------------------
# 3. Application Header
# --------------------------------

st.title("🌾 Agricultural Crop Price Forecasting")

st.subheader("Talagang Ghalla Mandi, Punjab, Pakistan")

st.write(
    "An interactive machine learning application "
    "for exploring historical crop prices and "
    "estimating future prices."
)

st.divider()


# --------------------------------
# 4. Dashboard Overview
# --------------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Market Records",
        f"{len(df):,}"
    )

with col2:
    st.metric(
        "Supported Crops",
        df["crop_name"].nunique()
    )

with col3:
    st.metric(
        "Forecasting Models",
        "2"
    )

st.divider()


# --------------------------------
# 5. Crop Selection
# --------------------------------

st.header("Crop Price Forecast")

col1, col2 = st.columns(2)

with col1:
    crop_options = sorted(
        df["crop_name"].dropna().unique().tolist()
    )

    selected_crop = st.selectbox(
        "Select Crop",
        crop_options
    )

crop_data = df[
    df["crop_name"] == selected_crop
].copy()

with col2:
    variety_options = sorted(
        crop_data["crop_variety"].dropna().unique().tolist()
    )

    selected_variety = st.selectbox(
        "Select Crop Variety",
        variety_options
    )


# --------------------------------
# 6. Historical Price Data
# --------------------------------

history = crop_data[
    crop_data["crop_variety"] == selected_variety
].copy()

history = history.sort_values("record_date")

if history.empty:
    st.warning("No historical records found.")
    st.stop()

latest_record = history.iloc[-1]

latest_date = latest_record["record_date"]

st.subheader("Historical Price Information")

st.write(
    f"Latest available record: "
    f"{latest_date.strftime('%d %B %Y')}"
)

st.line_chart(
    history.set_index("record_date")[
        [
            "minimum_price_pkr_40kg",
            "maximum_price_pkr_40kg",
            "modal_price_pkr_40kg"
        ]
    ]
)

st.caption("Prices are shown in PKR per 40 kg.")

st.divider()


# --------------------------------
# 7. Forecast Date Selection
# --------------------------------

st.header("Future Price Estimation")

forecast_date = st.date_input(
    "Select Forecast Date",
    value=(latest_date + timedelta(days=1)).date(),
    min_value=(latest_date + timedelta(days=1)).date()
)


# --------------------------------
# 8. Prepare Model Input
# --------------------------------

input_data = pd.DataFrame([{
    "crop_name": selected_crop,
    "crop_variety": selected_variety,

    "previous_modal_price":
        latest_record["modal_price_pkr_40kg"],

    "previous_minimum_price":
        latest_record["minimum_price_pkr_40kg"],

    "previous_maximum_price":
        latest_record["maximum_price_pkr_40kg"],

    "previous_arrival_quantity":
        latest_record["arrival_quantity_tons"],

    "month": forecast_date.month,
    "year": forecast_date.year,
    "day_of_year": forecast_date.timetuple().tm_yday

}])


# --------------------------------
# 9. Generate Predictions
# --------------------------------

if st.button("Generate Price Forecast", type="primary"):

    try:

        lr_prediction = float(
            lr_model.predict(input_data)[0]
        )

        rf_prediction = float(
            rf_model.predict(input_data)[0]
        )

        st.subheader("Forecasting Results")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Linear Regression",
                f"Rs. {lr_prediction:,.2f}"
            )

        with col2:
            st.metric(
                "Random Forest",
                f"Rs. {rf_prediction:,.2f}"
            )

        comparison = pd.DataFrame({
            "Model": [
                "Linear Regression",
                "Random Forest"
            ],
            "Predicted Price (PKR/40kg)": [
                lr_prediction,
                rf_prediction
            ]
        })

        st.subheader("Model Prediction Comparison")

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            comparison.set_index("Model")
        )

        st.success("Price estimates generated successfully!")

        st.info(
            "These are one-step-ahead model estimates "
            "based on the latest available historical record "
            "and the selected date. For dates beyond the next "
            "record, the application does not recursively "
            "update previous prices. Results are estimates, "
            "not guaranteed market prices."
        )

    except Exception as error:
        st.error(f"Prediction error: {error}")


# --------------------------------
# 10. Model Performance
# --------------------------------

st.divider()

st.header("Model Performance Evaluation")

if evaluation_path:

    evaluation = pd.read_csv(evaluation_path)

    st.dataframe(
        evaluation.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Performance metrics are based on the "
        "Week 14 held-out test evaluation."
    )

else:
    st.warning(
        "Week 14 model evaluation CSV was not found."
    )


# --------------------------------
# 11. Footer
# --------------------------------

st.divider()

st.caption(
    "Agricultural Crop Price Forecasting Application | "
    "CS-451 Artificial Intelligence | "
    "Talagang Ghalla Mandi"
)
