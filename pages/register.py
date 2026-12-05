import re

import streamlit as st

from components import auth
from components.navbar import html, page_header, render_footer, render_navbar

try:  # real photo for the side panel; the page still works without it
    from components.visuals import about_image_src
    PANEL_IMG = about_image_src("about_hero")
except Exception:
    PANEL_IMG = ""

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+\-\s()]{7,20}$")

ROLE_HELP = {
    "farmer": "post produce for sale and receive purchase requests",
    "trader": "post produce for sale and receive purchase requests",
    "buyer": "browse listings and send purchase requests",
}


def validate(name: str, email: str, phone: str, city: str, p1: str, p2: str) -> list[str]:
    errors = []
    if len(name) < 2:
        errors.append("Please enter your full name.")
    if not EMAIL_RE.match(email):
        errors.append("Please enter a valid email address.")
    if phone and not PHONE_RE.match(phone):
        errors.append("Phone number may only contain digits, spaces, + - ( ).")
    if not city:
        errors.append("Please enter your city or town.")
    if len(p1) < 8:
        errors.append("Password must be at least 8 characters.")
    elif p1 != p2:
        errors.append("Passwords do not match.")
    return errors


render_navbar()
page_header("Create an account", "Choose the role that matches how you will use the marketplace.")

if auth.current_user():
    st.success("You are already logged in.")
    st.page_link("pages/marketplace.py", label="Go to the Marketplace →")
    render_footer()
    st.stop()

left, right = st.columns([1, 1.15], gap="large")

with left:
    html(f"""<div class="auth-art" style="min-height:640px">
<img class="bg" src="{PANEL_IMG}" alt="">
<div class="shade"></div>
<div class="inner">
<div class="auth-title">Join the MandiMind marketplace</div>
<ul class="auth-points">
<li>Farmers and traders can post produce for sale</li>
<li>Buyers can send purchase requests to sellers</li>
<li>Check historical mandi prices and AI estimates before you trade</li>
<li>Demo version: account data is stored in local files</li>
</ul>
</div></div>""")

with right:
    with st.container(key="login_card"):
        html('<div class="auth-h">Create your account</div>'
             '<div class="auth-sub">It only takes a minute. Fields marked optional can be left blank.</div>')
        with st.form("register"):
            name = st.text_input("Full name", max_chars=80)
            c = st.columns(2)
            email = c[0].text_input("Email", max_chars=120)
            phone = c[1].text_input("Phone (optional)", max_chars=20)
            c = st.columns(2)
            city = c[0].text_input("City / town", max_chars=60)
            role = c[1].selectbox("Role", auth.ROLES, format_func=str.capitalize)
            p1 = st.text_input("Password (at least 8 characters)", type="password")
            p2 = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", type="primary")

        helps = [f"**{r.capitalize()}**: {ROLE_HELP[r]}" for r in auth.ROLES if r in ROLE_HELP]
        if helps:
            st.caption("Roles: " + " · ".join(helps))

        if submitted:
            name, email, phone, city = name.strip(), email.strip(), phone.strip(), city.strip()
            problems = validate(name, email, phone, city, p1, p2)
            if problems:
                for p in problems:
                    st.error(p)
            else:
                try:
                    ok, msg = auth.register_user(name, email, phone, city, role, p1)
                except Exception as exc:
                    ok, msg = False, f"Could not create the account: {exc}"
                if ok:
                    st.success(msg)
                    st.page_link("pages/login.py", label="Continue to Login →")
                else:
                    st.error(msg)

        html('<hr class="auth-or">')
        st.write("Already registered?")
        st.page_link("pages/login.py", label="Log in →")

render_footer()
