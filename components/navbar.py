"""Shared layout: CSS, top navigation bar and page header.

The footer lives in components/footer.py and is re-exported here, so every page can keep using
`from components.navbar import render_footer`.
"""
from __future__ import annotations

import base64
from html import escape as esc
from pathlib import Path

import streamlit as st

from components import auth

CSS_PATH = Path(__file__).resolve().parent.parent / "assets" / "style.css"

NAV_ITEMS = [
    ("pages/home.py", "Home"),
    ("pages/about.py", "About"),
    ("pages/crop_information.py", "Crops"),
    ("pages/mandi_prices.py", "Prices"),
    ("pages/forecasting.py", "Forecasting"),
    ("pages/marketplace.py", "Marketplace"),
    ("pages/insights.py", "Insights"),
    ("pages/contact.py", "Contact"),
    ("pages/admin.py", "Admin"),
]

# Simple leaf mark for the brand, embedded so no image file is needed.
_LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
    '<rect width="48" height="48" rx="10" fill="#123D2B"/>'
    '<path d="M24 38V22" stroke="#fff" stroke-width="2.6" stroke-linecap="round" fill="none"/>'
    '<path d="M24 26c0-6-4-9-10-9 0 6 4 9 10 9zM24 21c0-5 3-8 9-8 0 5-3 8-9 8z" fill="#D6A64F"/>'
    "</svg>"
)
_LOGO_URI = "data:image/svg+xml;base64," + base64.b64encode(_LOGO_SVG.encode("utf-8")).decode("ascii")

# One-row website style navbar: logo on the left, links next to it, Login/Register on the right.
# Every item takes only the width it needs, so nothing is cut or overlapping, and it wraps on small screens.
NAV_CSS = """
header[data-testid="stHeader"]{height:0 !important;background:transparent !important;border:0 !important}
div.st-key-topnav{display:flex !important;flex-direction:row !important;flex-wrap:nowrap !important;align-items:center;gap:.1rem;
overflow-x:auto;overflow-y:hidden;background:#fff;border:1px solid #DCE4D9;border-radius:10px;padding:.55rem 1rem;margin-bottom:1.3rem;
position:sticky;top:.4rem;z-index:999;box-shadow:none}
div.st-key-topnav > div{width:auto !important;flex:0 0 auto !important;min-width:0}
div.st-key-topnav > div[data-testid="stVerticalBlock"]{flex:1 1 100% !important;flex-direction:row !important;
flex-wrap:nowrap !important;align-items:center;gap:.1rem}
div.st-key-topnav [data-testid="stElementContainer"],div.st-key-topnav .element-container{width:auto !important}
div.st-key-topnav .mm-brand2{display:flex;align-items:center;gap:.65rem;white-space:nowrap;margin-right:1.2rem}
div.st-key-topnav .mm-brand2 img{width:34px;height:34px;flex:none}
div.st-key-topnav .mm-brand2 .name{font-family:Georgia,'Times New Roman',serif;font-weight:700;font-size:1.35rem;
color:#123D2B;line-height:1.1}
div.st-key-topnav .mm-brand2 .name span{color:#B8893A}
div.st-key-topnav .mm-brand2 .tag{font-size:.58rem;color:#5d6e64;letter-spacing:.1em;text-transform:uppercase;white-space:nowrap}
div.st-key-topnav [data-testid="stPageLink"] a{padding:.45rem .6rem;border-radius:6px;background:transparent;
box-shadow:none;justify-content:center}
div.st-key-topnav [data-testid="stPageLink"] a p{font-size:.88rem;font-weight:500;color:#3a4a40;white-space:nowrap;overflow:visible}
div.st-key-topnav [data-testid="stPageLink"] a:hover{background:#EEF4EC}
div.st-key-topnav [data-testid="stPageLink"] a[aria-current="page"]{background:#EEF4EC;box-shadow:inset 0 -2px 0 #1B5E3C}
div.st-key-topnav [data-testid="stPageLink"] a[aria-current="page"] p{color:#1B5E3C;font-weight:600}
div.st-key-nav_admin [data-testid="stPageLink"] a p{color:#6b4e12;font-weight:600}
div.st-key-nav_auth,div.st-key-nav_auth > div[data-testid="stVerticalBlock"]{display:flex !important;
flex-direction:row !important;flex-wrap:nowrap !important;gap:.45rem !important;align-items:center}
div.st-key-nav_auth{margin-left:auto !important}
div.st-key-nav_login [data-testid="stPageLink"] a{border:1px solid #1B5E3C;border-radius:6px;padding:.42rem 1rem;background:#fff}
div.st-key-nav_login [data-testid="stPageLink"] a p{color:#1B5E3C;font-weight:600}
div.st-key-nav_login [data-testid="stPageLink"] a:hover{background:#EEF4EC}
div.st-key-nav_register [data-testid="stPageLink"] a{border:1px solid #1B5E3C;border-radius:6px;padding:.42rem 1rem;background:#1B5E3C}
div.st-key-nav_register [data-testid="stPageLink"] a p{color:#fff;font-weight:600}
div.st-key-nav_register [data-testid="stPageLink"] a:hover{background:#123D2B;border-color:#123D2B}
div.st-key-nav_user{margin-left:auto !important}
div.st-key-topnav .mm-user{display:flex;align-items:center;gap:.5rem;white-space:nowrap}
div.st-key-topnav .mm-user .av{width:30px;height:30px;border-radius:50%;background:#123D2B;color:#fff;display:inline-flex;
align-items:center;justify-content:center;font-weight:600;font-size:.85rem}
div.st-key-topnav .mm-user .nm{font-size:.9rem;font-weight:600;color:#123D2B}
div.st-key-nav_logout_box .stButton > button{border-radius:6px;border:1px solid #DCE4D9;background:#fff;color:#123D2B;
padding:.3rem .9rem;font-size:.86rem;font-weight:600;min-height:0;white-space:nowrap}
div.st-key-nav_logout_box .stButton > button:hover{background:#EEF4EC;border-color:#1B5E3C}
/* never let a link shrink or cut its own text */
div.st-key-topnav [data-testid="stPageLink"]{width:auto !important;min-width:max-content}
div.st-key-topnav [data-testid="stPageLink"] a{overflow:visible !important;white-space:nowrap}
div.st-key-topnav [data-testid="stPageLink"] a p{overflow:visible !important;text-overflow:clip !important;white-space:nowrap}
div.st-key-nav_auth{flex:0 0 auto !important;min-width:max-content}
div.st-key-nav_auth div{flex:0 0 auto !important;width:auto !important;min-width:max-content}
"""


def html(markup: str) -> None:
    """Render trusted HTML. Lines are stripped and blanks removed so Markdown can't treat it as code."""
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def inject_css() -> None:
    try:
        css = CSS_PATH.read_text(encoding="utf-8")
    except OSError:
        css = ""
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    st.markdown(f"<style>{NAV_CSS}</style>", unsafe_allow_html=True)


def _link(path: str, label: str) -> None:
    try:
        st.page_link(path, label=label)
    except Exception:
        pass  # a missing page must not break every other page


def render_navbar() -> None:
    inject_css()
    user = auth.current_user()

    with st.container(key="topnav"):
        html(f'<div class="mm-brand2"><img src="{_LOGO_URI}" alt="">'
             '<div><div class="name">Mandi<span>Mind</span></div>'
             '<div class="tag">Market intelligence</div></div></div>')

        for path, label in NAV_ITEMS:
            if label == "Admin":
                with st.container(key="nav_admin"):
                    _link(path, label)
            else:
                _link(path, label)

        if user:
            name = str(user.get("name", "")).strip() or "Account"
            with st.container(key="nav_user"):
                html(f'<div class="mm-user"><span class="av">{esc(name[0].upper())}</span>'
                     f'<span class="nm">{esc(name.split()[0])}</span></div>')
            with st.container(key="nav_logout_box"):
                if st.button("Log out", key="nav_logout"):
                    auth.logout()
                    st.rerun()
        else:
            # Login (outlined) and Register (filled) are two separate buttons on the right.
            with st.container(key="nav_auth"):
                with st.container(key="nav_login"):
                    _link("pages/login.py", "Login")
                with st.container(key="nav_register"):
                    _link("pages/register.py", "Register")


def page_header(title: str, subtitle: str = "") -> None:
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    html(f'<div class="mm-pagehead"><h1>{title}</h1>{sub}</div>')


# The footer is its own component. Fallback keeps the app running if footer.py is not in place yet.
try:
    from components.footer import render_footer  # noqa: E402,F401
except ImportError:
    def render_footer() -> None:
        html('<div class="mm-disclaimer"><b>MandiMind</b> · Historical Talagang Ghalla Mandi records. '
             'This is a historical record set, not a live market feed.</div>')
