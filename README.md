# MandiMind

**Agricultural Crop Price Forecasting Application Using Machine Learning**

MandiMind is a Streamlit application for exploring historical crop prices from the Talagang Ghalla Mandi (Talagang, Punjab, Pakistan) and for estimating the next recorded price of wheat, rice and gram with machine-learning models. It also includes a basic marketplace where sellers can post produce and buyers can send purchase requests.

All prices are in PKR per 40 kg.

This project was developed for CS-451 Artificial Intelligence (Track B, Product).

## Overview

Farmers and traders often decide when to sell based on recent market prices. Historical records show how prices have moved, but estimating the next price is harder. This project builds regression models on a project-compiled price series and presents the results, together with the underlying data, in a single web application.

The central feature is one-step-ahead forecasting: given the previous price record for a crop variety and a forecast date, the models estimate the next recorded modal price.

## Features

- **Forecasting:** estimates the next modal price for a selected crop and variety, compares Linear Regression and Random Forest, and marks the better model when evaluation results are available.
- **Mandi prices:** historical minimum, maximum and modal prices with arrival quantities.
- **Crop information:** background on each crop and a summary of the records available for each variety.
- **Market insights:** charts and summaries based on the historical data.
- **Marketplace:** sellers post listings, buyers send purchase requests, and sellers accept or reject them.
- **Accounts:** registration and login for farmers, traders and buyers. Passwords are stored as salted PBKDF2 hashes.
- **Contact form:** stores messages locally and can send email notifications.

## Dataset

The dataset is a project-compiled price series for the Talagang Ghalla Mandi. It is a historical record set prepared for this project and is not a live market feed. Its record basis and limitations are described in `Talagang_Crop_Price_Dataset_Documentation.docx`.

| Property | Value |
|---|---|
| Records | 18,000 |
| Columns | 16 |
| Period | 2010-06-01 to 2026-11-30 |
| Crops | Wheat, rice, gram |
| Price unit | PKR per 40 kg |
| Format | CSV |

Main fields: `record_date`, `crop_name`, `crop_variety`, `minimum_price_pkr_40kg`, `maximum_price_pkr_40kg`, `modal_price_pkr_40kg`, `arrival_quantity_tons`. The remaining fields describe the market location and how each record was prepared.

## Method

The saved scikit-learn pipelines estimate the next recorded modal price.

Inputs are the crop, the variety, the previous record's modal, minimum and maximum prices and arrival quantity, and the month, year and day of year of the forecast date. One-hot encoding of crop and variety is part of the saved pipeline.

Two models are used, Linear Regression and Random Forest Regression. Both are compared against a naive baseline that uses the most recent price. Performance is measured with MAE, RMSE and MAPE on held-out data. The application shows accuracy figures only when a saved evaluation file is available.

## Project Structure

```text
streamlit_app.py        Entry point and page registration
pages/                  Application pages
components/
    navbar.py           Navigation, page header and footer
    data.py             Data loading, validation, model loading and forecasting
    visuals.py          Images, icons and charts
    auth.py             Accounts and password hashing
    store.py            Local JSON storage
    mailer.py           Email sending for the contact form
assets/                 Stylesheet and images
data/                   Dataset and evaluation files
models/                 Saved model files
requirements.txt
```

## Installation

```powershell
git clone https://github.com/syedatayyabasource/Agricultural-crop-price-forecasting.git
cd Agricultural-crop-price-forecasting

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
streamlit run streamlit_app.py
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`.

The saved models were created with scikit-learn 1.6.1, which is pinned in `requirements.txt`. Other versions may fail to load them.

## Configuration

**Models.** Place `linear_regression_model.pkl` and `random_forest_model.pkl` in the `models/` folder. If a file is missing, the application reports that model as unavailable and does not substitute another one.

**Evaluation results.** The evaluation table and the recommended-model indicator are read from a CSV in `data/` with the columns `Model`, `MAE`, `RMSE` and `MAPE`. The file `data/week14_model_evaluation.csv` is used as a fallback.

**Email.** Contact messages are always saved locally. To also send email notifications, create `.streamlit/secrets.toml`:

```toml
[mail]
api_key = "your-api-key"
from_email = "verified-sender@example.com"
from_name = "MandiMind"
team_email = "notifications@example.com"
send_confirmation = true
show_errors = false
```

The sender address must be verified with the email provider. This file contains credentials and must not be committed. On Streamlit Community Cloud, enter the same content under App settings, Secrets.

## Deployment

MandiMind is a Streamlit (Python) application, so it needs a host that runs a Python server. Netlify serves static sites and JavaScript functions and cannot run Streamlit. The simplest free option is Streamlit Community Cloud:

1. Sign in at https://share.streamlit.io with the GitHub account that owns this repository.
2. Choose **Create app**, select this repository and the `main` branch, and set the main file path to `streamlit_app.py`.
3. Under **Advanced settings**, choose Python 3.12 (scikit-learn 1.6.1 is required to load the saved models) and paste the `[mail]` section from the Configuration section below into **Secrets** if email notifications are needed.
4. Deploy. The app installs the packages in `requirements.txt` and starts automatically.

Do not commit `.streamlit/secrets.toml`; it is listed in `.gitignore`. Note that marketplace listings, accounts and messages are stored in local JSON files, which are reset whenever the hosted app restarts.

## Limitations

- Forecasts are one step ahead. They are not multi-day predictions.
- Estimates depend on the previous record and do not account for unusual market events.
- Only crops and varieties present in the dataset can be forecast.
- Accounts, listings, requests and messages are stored in local JSON files. On hosts with temporary storage, such as Streamlit Community Cloud, this data is lost when the application restarts. A database is needed for production use.
- Outputs are model estimates intended for educational use and are not financial advice.

## Team

Tayyaba Zahra: client data coordination, data preprocessing, exploratory data analysis, baseline development, data preparation and evaluation.

Hadeeqa Rumman: machine learning implementation, model comparison, application development, interface design and deployment.
