<<<<<<< HEAD
# MandiMind (Streamlit)

Intelligent Digital Agricultural Marketplace & Market Intelligence System, built on the Talagang Ghalla Mandi dataset. All prices are PKR per 40 kg.

## Run locally (Windows PowerShell)
```powershell
cd MandiMind
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Layout
- `streamlit_app.py` – entry point, registers pages, hides default sidebar nav
- `pages/` – home, about, crop_information, mandi_prices, forecasting, marketplace, insights, contact, login, register
- `components/navbar.py` – top navigation, page header, footer (loads `assets/style.css`)
- `components/data.py` – dataset loading, exact feature schema, model loading, validation, forecasting
- `components/auth.py`, `components/store.py` – local accounts (salted PBKDF2) and JSON storage
- `data/Talagang_Ghalla_Mandi_Cleaned.csv` – your dataset (18,000 records, 2010-06-01 to 2026-11-30)
- `models/` – `linear_regression_model.pkl` (included) and `random_forest_model.pkl` (**not supplied yet**)

## Things you need to know
1. **Random Forest:** copy your `random_forest_model.pkl` into `models/`. Until then the app shows it as unavailable. Nothing is substituted or trained.
2. **scikit-learn version:** the pickle was saved with 1.6.1, so `requirements.txt` pins `scikit-learn==1.6.1`. Newer versions fail to load it.
3. **Metrics:** none are shown unless you add `data/model_evaluation.csv` with columns `model, MAE, RMSE, MAPE` taken from your held-out evaluation (model names `Linear Regression` / `Random Forest`). A "Recommended" model badge appears only when that file covers every loaded model (lowest RMSE).
4. **Storage:** accounts, listings, purchase requests and contact messages are saved as JSON in `data/`. On hosts with ephemeral disks (Streamlit Community Cloud) they reset on restart. Use a real database for production. No sample listings or users are pre-filled.
=======
# Agricultural Crop Price Forecasting Application Using Machine Learning

## Project Overview

The Agricultural Crop Price Forecasting Application is a machine learning-based project focused on analysing historical crop prices associated with Talagang Ghalla Mandi, Talagang, Punjab, Pakistan.

The project aims to help farmers and agricultural market participants understand historical price trends and obtain estimated future prices for selected crops through an interactive web application.

## Problem Statement

Farmers and agricultural market participants often make selling decisions based on changing crop prices. Historical market information can help users understand price movements, but estimating upcoming prices can be challenging.

This project aims to develop a forecasting application using machine learning techniques to analyse available crop-price records and generate estimated future prices.

## Project Objectives

- Collect and organize crop-price data for the Talagang Ghalla Mandi study area.
- Clean and preprocess the dataset.
- Perform exploratory data analysis.
- Develop Linear Regression and Random Forest Regression models.
- Compare model performance against a Naive forecasting baseline.
- Evaluate forecasting results using MAE, RMSE and MAPE where applicable.
- Develop an interactive application using Streamlit.

## Dataset Information

**Dataset Name:** Talagang Ghalla Mandi Crop Price Dataset

**Study Area:** Talagang Ghalla Mandi, Talagang, Punjab, Pakistan.

**File Format:** CSV

**Dataset Size:** 18,000 records and 16 columns.

**Crop Categories:**
- Wheat
- Rice
- Gram

**Price Unit:** PKR per 40 kg.

### Dataset Features

The dataset contains the following fields:

| Column | Description |
|---|---|
| record_id | Unique record identifier |
| record_date | Date of price record |
| market_name | Market name |
| tehsil | Tehsil |
| district | District |
| province | Province |
| country | Country |
| crop_name | Crop category |
| crop_variety | Crop variety |
| minimum_price_pkr_40kg | Minimum crop price |
| maximum_price_pkr_40kg | Maximum crop price |
| modal_price_pkr_40kg | Modal crop price |
| price_unit | Price measurement unit |
| arrival_quantity_tons | Arrival quantity |
| record_basis | Record preparation basis |
| source_scope | Geographical scope |

### Data Source

The dataset is identified as a project-compiled crop-price series for the Talagang Ghalla Mandi study area. Its underlying record basis and limitations are described in the dataset documentation.

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Streamlit
- Google Colab
- GitHub

## Machine Learning Techniques

The project plans to implement:

1. **Linear Regression:** A regression technique for estimating crop prices.
2. **Random Forest Regression:** An ensemble learning technique for forecasting crop prices.
3. **Naive Baseline:** A simple forecasting approach using the most recent available price.

## Evaluation Metrics

Model performance will be assessed using:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Mean Absolute Percentage Error (MAPE), where applicable.

## Repository Structure

Agricultural-crop-price-forecasting/
│
├── README.md
│
├── Talagang_Crop_Price_Dataset_Documentation.docx
│
└── semesterprojectTayyaba.ipynb

## Project Development Plan

| Week | Activities |
|---|---|
| Week 11 | Data collection, permission, documentation and repository setup |
| Week 12 | Data preprocessing, EDA and baseline development |
| Week 13 | Linear Regression and Random Forest Regression |
| Week 14 | Model evaluation and application integration |
| Week 15 | Application completion, testing and deployment |

## Expected Application Features

- Crop selection.
- Historical crop-price visualization.
- Future price estimates.
- Model performance comparison.
- Interactive user interface.

## Project Team

**Tayyaba Zahra**
- Client data coordination
- Data preprocessing
- Exploratory data analysis
- Baseline development
- Data preparation and evaluation

**Hadeeqa Rumman**
- Machine learning implementation
- Model comparison
- Application development
- Interface design and deployment

Both members will contribute to testing, documentation and final presentation.

## Project Status

Currently, the project is in its initial development phase. Dataset preparation, documentation and repository setup are being completed. Model development and application implementation are planned for the upcoming milestones.

---

**Course:** CS-451 Artificial Intelligence

**Project Track:** Track B – Product

**Study Area:** Talagang Ghalla Mandi, Punjab, Pakistan.
>>>>>>> d3ad23c954f59b86c081dfc59bf9de89961a2024
