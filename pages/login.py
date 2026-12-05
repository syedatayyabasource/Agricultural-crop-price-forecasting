from html import escape

import streamlit as st

from components import auth
from components.auth import EMAIL_RE
from components.navbar import html, render_footer, render_navbar
from components.visuals import image_src

render_navbar()

left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")

# ------------------------------------------------------------------ left: brand panel
with left:
    html(f"""
    <div class="auth-art">
      <img class="bg" src="{image_src('hero')}" alt="Wheat field at sunrise">
      <div class="shade"></div>
      <div class="inner">
        <div class="eyebrow">MandiMind Marketplace</div>
        <div class="auth-title">Sign in to buy, sell and track the market</div>
        <ul class="auth-points">
          <li>Post produce and receive purchase requests</li>
          <li>Send requests to sellers in a few clicks</li>
          <li>Follow your listings and requests in one place</li>
        </ul>
      </div>
    </div>
    """)

# ------------------------------------------------------------------ right: form card
with right:
    with st.container(key="login_card"):
        user = auth.current_user()
        if user:
            initial = escape((user["name"].strip()[:1] or "?").upper())
            html(f"""
            <div class="auth-head"><span class="auth-avatar">{initial}</span>
            <div><div class="auth-h">You're signed in</div>
            <div class="auth-sub">{escape(user['name'])} &middot; {escape(user['role'].capitalize())}</div></div></div>
            """)
            st.page_link("pages/marketplace.py", label="Open the Marketplace →")
            st.page_link("pages/forecasting.py", label="Go to AI Forecasting →")
            if auth.is_admin(user):
                st.page_link("pages/admin.py", label="Open the Admin inbox →")
            if st.button("Log out", key="login_logout"):
                auth.logout()
                st.rerun()
        else:
            html("""
            <div class="auth-h">Welcome back</div>
            <div class="auth-sub">Log in to your MandiMind account.</div>
            """)
            with st.form("login", border=False):
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password", placeholder="Your password")
                submitted = st.form_submit_button("Log in", type="primary")

            if submitted:
                email_c = email.strip()
                if not email_c or not password:
                    st.error("Please enter your email and password.")
                elif not EMAIL_RE.match(email_c):
                    st.error("Please enter a valid email address.")
                else:
                    with st.spinner("Signing you in…"):
                        ok, msg = auth.login_user(email_c, password)
                    if ok:
                        st.switch_page("pages/admin.py" if auth.is_admin() else "pages/home.py")
                    else:
                        st.error(msg)

            html('<hr class="auth-or">')
            st.caption("Forgot your password? Password reset is not available yet. Please contact us and we will help.")
            st.page_link("pages/contact.py", label="Contact support")
            st.markdown("**New to MandiMind?**")
            st.page_link("pages/register.py", label="Create an account →")

render_footer()
