import time
import uuid

import streamlit as st

from components import store
from components.auth import EMAIL_RE
from components.navbar import page_header, render_footer, render_navbar

render_navbar()
page_header("Contact Us", "We'd love to hear from you. Questions, feedback or partnership ideas for MandiMind are all welcome.")

CATEGORIES = [
    "General question",
    "Feedback / suggestion",
    "Report a problem",
    "Partnership / collaboration",
    "Other",
]
MIN_SECONDS_BETWEEN_MESSAGES = 60

left, right = st.columns([1, 2], gap="large")

# ---------- Left: contact details ----------
with left:
    st.subheader("Get in touch")
    st.markdown(
        """
        **Response time**  
        We usually reply within 1-2 working days.

        **What to include**  
        - A clear description of your question
        - Steps to reproduce, if reporting a problem
        - Your preferred contact email
        """
    )
    st.caption("Your details are used only to respond to your message.")

# ---------- Right: form ----------
with right:
    with st.form("contact", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name *", max_chars=80, placeholder="e.g. Ahmed Khan")
        email = c2.text_input("Email address *", max_chars=120, placeholder="you@example.com")
        category = st.selectbox("Topic *", CATEGORIES)
        subject = st.text_input("Subject", max_chars=120, placeholder="Short summary (optional)")
        message = st.text_area("Message *", max_chars=2000, height=180, placeholder="Tell us how we can help...")
        # Honeypot: hidden from real users, bots fill it in
        st.markdown(
            "<style>div[data-testid='stTextInput']:has(input[aria-label='Website']){display:none;}</style>",
            unsafe_allow_html=True,
        )
        website = st.text_input("Website", key="hp_website")
        submitted = st.form_submit_button("Send message", type="primary")

    if submitted:
        now = time.time()
        last = st.session_state.get("last_contact_ts", 0)
        name_c, email_c = name.strip(), email.strip()
        subject_c, message_c = subject.strip(), message.strip()

        if website:  # bot: pretend success, save nothing
            st.success("Thank you for contacting us.")
        elif now - last < MIN_SECONDS_BETWEEN_MESSAGES:
            wait = int(MIN_SECONDS_BETWEEN_MESSAGES - (now - last))
            st.warning(f"Please wait {wait} seconds before sending another message.")
        elif len(name_c) < 2:
            st.error("Please enter your full name.")
        elif not EMAIL_RE.match(email_c):
            st.error("Please enter a valid email address.")
        elif len(message_c) < 10:
            st.error("Your message is too short. Please write at least 10 characters.")
        else:
            ref_id = uuid.uuid4().hex[:8].upper()

            def _add(msgs):
                msgs.append({
                    "id": ref_id,
                    "name": name_c,
                    "email": email_c.lower(),
                    "category": category,
                    "subject": subject_c or category,
                    "message": message_c,
                    "status": "new",
                    "received_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                })

            store.update("messages.json", [], _add)
            st.session_state["last_contact_ts"] = now
            st.success(
                f"Thank you, {name_c.split()[0]}! Your message has been received. "
                f"Your reference number is **{ref_id}**. Please note it down; we will reply to {email_c} "
                "(no confirmation email is sent automatically)."
            )

render_footer()
