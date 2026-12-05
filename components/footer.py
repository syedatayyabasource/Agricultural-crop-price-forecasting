"""Site footer component."""
from __future__ import annotations

import streamlit as st

from components import auth
from components.data import DISCLAIMER, UNIT


def _html(markup: str) -> None:
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def render_footer() -> None:
    user = auth.current_user()
    _html('<div class="ft-gap"></div>')
    with st.container(key="site_footer"):
        _html('<div class="ft-accent"></div>')
        c1, c2, c3, c4 = st.columns([2.3, 1.2, 1.3, 2.2])
        with c1:
            _html(f"""
            <div class="ft-brand">Mandi<span>Mind</span></div>
            <p class="ft-text">Empowering Farmers Through Smarter Market Intelligence.</p>
            <p class="ft-text">Talagang Ghalla Mandi, Talagang, Punjab, Pakistan.</p>
            <div class="ft-chips">
              <span class="chip gold">Wheat</span><span class="chip green">Rice</span><span class="chip sand">Gram</span>
            </div>
            """)
        with c2:
            _html('<div class="ft-head">Explore</div>')
            st.page_link("pages/home.py", label="Home")
            st.page_link("pages/about.py", label="About")
            st.page_link("pages/crop_information.py", label="Crops")
            st.page_link("pages/contact.py", label="Contact")
        with c3:
            _html('<div class="ft-head">Market</div>')
            st.page_link("pages/mandi_prices.py", label="Mandi Prices")
            st.page_link("pages/forecasting.py", label="AI Forecasting")
            st.page_link("pages/marketplace.py", label="Marketplace")
            st.page_link("pages/insights.py", label="Insights")
        with c4:
            _html('<div class="ft-head">About the data</div>')
            _html(f"""
            <p class="ft-text">Historical Talagang Ghalla Mandi records. This is a historical record set, not a live market feed.</p>
            <div class="ft-chips">
              <span class="chip gold">{UNIT}</span><span class="chip green">Real records</span>
              <span class="chip sand">ML estimates</span>
            </div>
            """)
            if not user:
                a, b = st.columns(2)
                a.page_link("pages/login.py", label="Login")
                b.page_link("pages/register.py", label="Register")
        _html(f"""
        <div class="ft-bar">
          <div class="ft-disc"><b>Disclaimer.</b> {DISCLAIMER}<div class="ft-copy">&copy; 2026 MandiMind. All rights reserved. &nbsp;·&nbsp; Data source: Talagang Ghalla Mandi records &nbsp;·&nbsp; Prices in PKR per 40 kg</div>
        """)
