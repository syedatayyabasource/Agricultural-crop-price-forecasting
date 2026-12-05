"""MandiMind entry point. Run with:  streamlit run streamlit_app.py"""
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="MandiMind | Smarter Market Intelligence",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).resolve().parent

# (script, title shown in the browser tab, clean URL)
PAGE_DEFS = [
    ("pages/home.py", "Home", ""),
    ("pages/about.py", "About", "about"),
    ("pages/crop_information.py", "Crop Information", "crops"),
    ("pages/mandi_prices.py", "Mandi Prices", "prices"),
    ("pages/forecasting.py", "AI Forecasting", "forecast"),
    ("pages/marketplace.py", "Marketplace", "marketplace"),
    ("pages/insights.py", "Market Insights", "insights"),
    ("pages/contact.py", "Contact", "contact"),
    ("pages/admin.py", "Admin", "admin"),
    ("pages/login.py", "Login", "login"),
    ("pages/register.py", "Register", "register"),
]

pages = []
for script, title, url in PAGE_DEFS:
    if not (ROOT / script).exists():
        continue  # a page file that is not there yet is skipped instead of crashing the app
    if script == "pages/home.py":
        pages.append(st.Page(script, title=title, default=True))
    else:
        pages.append(st.Page(script, title=title, url_path=url))

# The navigation bar is drawn by components/navbar.py, so Streamlit's own menu is hidden.
st.navigation(pages, position="hidden").run()
