
from urllib.parse import quote
from html import escape
from datetime import datetime

import pandas as pd
import streamlit as st

from components import auth, store
from components.navbar import page_header, render_footer, render_navbar


# =====================================================
# CONFIGURATION
# =====================================================

FILE = "messages.json"

render_navbar()

# Custom styling matching MandiMind theme
st.markdown("""
<style>
/* Main dashboard */
.mm-admin-intro {
    background: linear-gradient(120deg, #123D2B, #1B5E3C);
    padding: 25px 28px;
    border-radius: 16px;
    margin: 10px 0 25px 0;
    color: white;
}

.mm-admin-intro h2 {
    color: white !important;
    font-size: 1.55rem;
    margin: 0 0 7px 0;
}

.mm-admin-intro p {
    color: #E1EEE2;
    margin: 0;
    font-size: 0.94rem;
}

/* Metric cards */
.mm-stat-card {
    background: white;
    border: 1px solid #D9E5D7;
    border-radius: 14px;
    padding: 17px 19px;
    min-height: 112px;
    box-shadow: 0 3px 12px rgba(18,61,43,0.04);
}

.mm-stat-label {
    color: #64756B;
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.mm-stat-value {
    color: #123D2B;
    font-size: 2rem;
    font-weight: 750;
    margin-top: 7px;
    line-height: 1.2;
}

.mm-stat-note {
    color: #87958A;
    font-size: 0.76rem;
    margin-top: 5px;
}

/* Section headings */
.mm-section-heading {
    color: #123D2B;
    font-size: 1.15rem;
    font-weight: 700;
    margin: 22px 0 12px 0;
}

/* Message status */
.mm-status {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 30px;
    font-size: 0.74rem;
    font-weight: 700;
}

.mm-status-new {
    color: #17633A;
    background: #E5F4E8;
}

.mm-status-handled {
    color: #53645A;
    background: #ECEFEA;
}

/* Message information */
.mm-message-meta {
    color: #64756B;
    font-size: 0.82rem;
    margin: 3px 0;
}

.mm-message-body {
    background: #F7FAF6;
    border: 1px solid #E3EBE1;
    border-radius: 10px;
    padding: 15px;
    color: #26332C;
    line-height: 1.65;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    font-size: 0.91rem;
}

/* Search and filters */
.st-key-message_filters {
    background: white;
    border: 1px solid #D9E5D7;
    border-radius: 13px;
    padding: 15px 17px 5px 17px;
}

/* Expanders */
[data-testid="stExpander"] {
    border: 1px solid #D9E5D7 !important;
    border-radius: 12px !important;
    background: white !important;
    margin-bottom: 10px;
}

[data-testid="stExpander"] summary {
    font-weight: 600;
    color: #26332C;
}

/* Buttons */
.st-key-message_filters button,
.stDownloadButton button,
[data-testid="stLinkButton"] a {
    border-radius: 9px !important;
}

/* Empty state */
.mm-empty {
    text-align: center;
    background: white;
    border: 1px dashed #C8D9C7;
    border-radius: 16px;
    padding: 40px 20px;
    margin: 15px 0;
}

.mm-empty h3 {
    color: #123D2B;
    margin-bottom: 8px;
}

.mm-empty p {
    color: #64756B;
    font-size: 0.9rem;
}

/* Responsive spacing */
@media (max-width: 640px) {
    .mm-admin-intro {
        padding: 20px;
    }

    .mm-stat-card {
        padding: 13px;
    }
}
</style>
""", unsafe_allow_html=True)


page_header(
    "Admin: Messages",
    "Manage and respond to messages received through the Contact page."
)


# =====================================================
# AUTHENTICATION AND ADMIN ACCESS
# =====================================================

user = auth.current_user()

if not user:
    st.info("Please log in with your admin account to access messages.")
    st.page_link("pages/login.py", label="Go to Login")
    render_footer()
    st.stop()

if not auth.is_admin(user):
    st.error("Access denied. This page is only available to the MandiMind administrator.")
    render_footer()
    st.stop()


# =====================================================
# LOAD MESSAGES
# =====================================================

raw = store.read(FILE, [])

if not isinstance(raw, list):
    raw = []

msgs = []

for i, item in enumerate(raw):
    if not isinstance(item, dict):
        continue

    m = dict(item)

    # Support older messages without IDs or status
    m.setdefault("id", f"OLD{i + 1}")
    m.setdefault("status", "new")
    m.setdefault("category", "-")
    m.setdefault("subject", m.get("category", "-"))
    m.setdefault("name", "Unknown")
    m.setdefault("email", "-")
    m.setdefault("message", "")
    m.setdefault("received_at", "")

    # Normalize status
    m["status"] = (
        "handled"
        if str(m["status"]).lower() == "handled"
        else "new"
    )

    msgs.append(m)


# =====================================================
# DASHBOARD HEADER
# =====================================================

st.markdown("""
<div class="mm-admin-intro">
    <h2>Message Management Center</h2>
    <p>
        Review inquiries, communicate with visitors and keep track
        of messages received through MandiMind.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# DASHBOARD STATISTICS
# =====================================================

total_count = len(msgs)
new_count = sum(m["status"] == "new" for m in msgs)
handled_count = total_count - new_count

def stat_card(label, value, note):
    st.markdown(f"""
    <div class="mm-stat-card">
        <div class="mm-stat-label">{label}</div>
        <div class="mm-stat-value">{value}</div>
        <div class="mm-stat-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


c1, c2, c3 = st.columns(3, gap="medium")

with c1:
    stat_card("Total Messages", total_count, "All received inquiries")

with c2:
    stat_card("New Messages", new_count, "Awaiting your attention")

with c3:
    stat_card("Handled Messages", handled_count, "Messages marked as handled")


# =====================================================
# DOWNLOAD ALL MESSAGES
# =====================================================

st.markdown('<div class="mm-section-heading">Message Overview</div>',
            unsafe_allow_html=True)

left, right = st.columns([3, 1])

with left:
    st.caption(
        f"You have received {total_count} message(s), "
        f"including {new_count} new message(s)."
    )

with right:
    export_df = pd.DataFrame(msgs)

    csv_data = export_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="Download CSV",
        data=csv_data,
        file_name="mandimind_messages.csv",
        mime="text/csv",
        use_container_width=True,
        disabled=not msgs
    )


# =====================================================
# EMPTY STATE
# =====================================================

if not msgs:
    st.markdown("""
    <div class="mm-empty">
        <h3>No Messages Yet</h3>
        <p>
            Messages submitted through the Contact page
            will appear here automatically.
        </p>
    </div>
    """, unsafe_allow_html=True)

    render_footer()
    st.stop()


# =====================================================
# FILTERS AND SEARCH
# =====================================================

st.markdown(
    '<div class="mm-section-heading">Search & Filter Messages</div>',
    unsafe_allow_html=True
)

with st.container(key="message_filters", border=True):

    f1, f2, f3 = st.columns([1, 1.2, 2])

    with f1:
        status_filter = st.selectbox(
            "Message Status",
            ["All", "New", "Handled"],
            key="msg_status_filter"
        )

    with f2:
        categories = sorted({
            str(m["category"])
            for m in msgs
            if m["category"] and str(m["category"]) != "-"
        })

        category_filter = st.selectbox(
            "Message Topic",
            ["All Topics"] + categories,
            key="msg_category_filter"
        )

    with f3:
        search_query = st.text_input(
            "Search Messages",
            placeholder="Search name, email, subject or message...",
            key="msg_search"
        )


# Apply filters
shown = []

for m in msgs:

    if status_filter == "New" and m["status"] != "new":
        continue

    if status_filter == "Handled" and m["status"] != "handled":
        continue

    if category_filter != "All Topics":
        if str(m["category"]) != category_filter:
            continue

    searchable = " ".join(
        str(m.get(k, ""))
        for k in (
            "name", "email", "subject",
            "category", "message", "id"
        )
    ).lower()

    if search_query.strip().lower() not in searchable:
        continue

    shown.append(m)


# Sort newest first
shown.sort(
    key=lambda m: str(m.get("received_at", "")),
    reverse=True
)


# =====================================================
# MESSAGE LIST
# =====================================================

st.markdown(
    '<div class="mm-section-heading">Received Messages</div>',
    unsafe_allow_html=True
)

st.caption(f"Showing {len(shown)} of {total_count} messages")


if not shown:

    st.info(
        "No messages match your current filters. "
        "Try changing the status, topic or search keyword."
    )


# =====================================================
# UPDATE MESSAGE STATUS
# =====================================================

def set_status(msg_id: str, status: str) -> None:

    def update_messages(items):

        for i, item in enumerate(items):

            current_id = item.get("id", f"OLD{i + 1}")

            if current_id == msg_id:
                item["status"] = status

    store.update(FILE, [], update_messages)


# =====================================================
# MESSAGE DISPLAY
# =====================================================

for m in shown:

    msg_id = str(m["id"])
    name = str(m["name"])
    email = str(m["email"])
    subject = str(m["subject"])
    category = str(m["category"])
    received_at = str(m["received_at"])
    message = str(m["message"])

    is_new = m["status"] == "new"

    status_label = "NEW" if is_new else "HANDLED"

    status_class = (
        "mm-status-new" if is_new
        else "mm-status-handled"
    )

    safe_subject = escape(subject)
    safe_name = escape(name)
    safe_date = escape(received_at)

    with st.expander(
        f"{'🟢' if is_new else '✓'}  {subject}  |  {name}  |  {received_at or 'Date unavailable'}",
        expanded=is_new
    ):

        # Status and reference
        st.markdown(
            f"""
            <span class="mm-status {status_class}">
                {status_label}
            </span>
            &nbsp;&nbsp;
            <span class="mm-message-meta">
                Reference: <b>{escape(msg_id)}</b>
            </span>
            """,
            unsafe_allow_html=True
        )

        st.write("")

        # Sender information
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Sender**")
            st.write(name)

        with col2:
            st.markdown("**Email Address**")
            st.write(email)

        col3, col4 = st.columns(2)

        with col3:
            st.markdown("**Topic**")
            st.write(category)

        with col4:
            st.markdown("**Received On**")
            st.write(received_at or "Not available")

        st.divider()

        # Subject
        st.markdown("**Subject**")
        st.write(subject)

        # Message body
        st.markdown("**Message Content**")

        st.markdown(
            f'<div class="mm-message-body">{escape(message)}</div>',
            unsafe_allow_html=True
        )

        st.write("")

        # Actions
        action1, action2, action3 = st.columns([1.35, 1.35, 2.3])

        # Reply by email
        with action1:

            mailto = (
                f"mailto:{quote(email, safe='@')}"
                f"?subject={quote('Re: ' + subject + ' (Ref ' + msg_id + ')')}"
            )

            st.link_button(
                "Reply by Email",
                mailto,
                use_container_width=True
            )

        # Change status
        with action2:

            if is_new:

                if st.button(
                    "Mark Handled",
                    key=f"handled_{msg_id}",
                    use_container_width=True
                ):

                    set_status(msg_id, "handled")
                    st.rerun()

            else:

                if st.button(
                    "Mark as New",
                    key=f"new_{msg_id}",
                    use_container_width=True
                ):

                    set_status(msg_id, "new")
                    st.rerun()


# =====================================================
# FOOTER
# =====================================================

render_footer()
