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
