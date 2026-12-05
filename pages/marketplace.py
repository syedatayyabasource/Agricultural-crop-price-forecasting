import time
import uuid
from html import escape as esc

import streamlit as st

from components import auth, store
from components.data import UNIT, crop_varieties, load_data
from components.navbar import html, page_header, render_footer, render_navbar

LISTINGS, REQUESTS = "listings.json", "requests.json"

render_navbar()
page_header("Marketplace",
            "Farmers and traders post produce; buyers send purchase requests. "
            f"Prices are quoted in {UNIT}.")

# ----------------------------------------------------------------- styles
html("""<style>
.mk-head{margin:1.6rem 0 .9rem}
.mk-eyebrow{color:#B8860B;font-size:.74rem;font-weight:700;letter-spacing:1.6px;text-transform:uppercase}
.mk-head h2{margin:.2rem 0 .25rem;font-size:1.45rem;color:#0E3022;padding:0}
.mk-sub{color:#6b6b5a;margin:0;line-height:1.6;font-size:.94rem}
.mk-note{background:#FFF8E6;border:1px solid #EBD79A;color:#5a4a12;border-radius:12px;padding:.7rem 1rem;
font-size:.86rem;line-height:1.55;margin-bottom:1rem}
.mk-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:.2rem 0 .4rem}
.mk-stat{background:#fff;border:1px solid #E6E0CC;border-top:3px solid #1B5E3C;border-radius:14px;padding:.9rem 1.1rem;
box-shadow:0 2px 10px rgba(0,0,0,.05)}
.mk-stat:nth-child(even){border-top-color:#C99A2E}
.mk-stat small{display:block;color:#6b6b5a;font-size:.7rem;text-transform:uppercase;letter-spacing:1px}
.mk-stat b{display:block;color:#0E3022;font-size:1.45rem;margin-top:.15rem}
.mk-top{display:flex;flex-wrap:wrap;gap:1rem;justify-content:space-between;align-items:flex-start}
.mk-crop{display:inline-block;background:#EAF3EC;color:#1B5E3C;border:1px solid #CFE3D5;border-radius:999px;
font-size:.7rem;font-weight:700;letter-spacing:1px;padding:.15rem .7rem;text-transform:uppercase}
.mk-top h3{margin:.4rem 0 .2rem;color:#0E3022;font-size:1.25rem;padding:0}
.mk-meta{color:#6b6b5a;font-size:.86rem;line-height:1.6}
.mk-figs{display:flex;gap:10px}
.mk-fig{background:#FBF9F1;border:1px solid #E6E0CC;border-radius:12px;padding:.6rem 1rem;min-width:120px;text-align:center}
.mk-fig small{display:block;color:#6b6b5a;font-size:.66rem;text-transform:uppercase;letter-spacing:1px}
.mk-fig b{display:block;color:#1B5E3C;font-size:1.3rem;line-height:1.3}
.mk-fig span{color:#6b6b5a;font-size:.72rem}
.mk-desc{color:#3d3d31;line-height:1.65;font-size:.94rem;margin:.8rem 0 .2rem}
.mk-empty{text-align:center;background:#fff;border:1px dashed #D8D2BA;border-radius:16px;padding:2.2rem 1rem;color:#6b6b5a}
.mk-empty b{display:block;color:#0E3022;font-size:1.05rem;margin-bottom:.3rem}
.mk-badge{display:inline-block;font-size:.68rem;font-weight:700;letter-spacing:.8px;text-transform:uppercase;
padding:.15rem .65rem;border-radius:999px;border:1px solid transparent}
.mk-badge.active,.mk-badge.accepted{background:#DDF1E5;color:#1B7F4B;border-color:#BFE3CD}
.mk-badge.pending{background:#FFF3CF;color:#8a5a00;border-color:#EBD79A}
.mk-badge.rejected,.mk-badge.inactive{background:#F1F0EA;color:#7a7a68;border-color:#DDDACB}
.mk-req{background:#FBF9F1;border:1px solid #E6E0CC;border-radius:12px;padding:.7rem 1rem;margin:.5rem 0 .3rem;
color:#3d3d31;font-size:.92rem;line-height:1.6}
.mk-req i{color:#6b6b5a}
.mk-line{color:#3d3d31;font-size:.95rem;line-height:1.6}
</style>""")


def head(eyebrow: str, title: str, sub: str = "") -> None:
    s = f'<p class="mk-sub">{sub}</p>' if sub else ""
    html(f'<div class="mk-head"><span class="mk-eyebrow">{eyebrow}</span><h2>{title}</h2>{s}</div>')


def badge(status: str) -> str:
    return f'<span class="mk-badge {esc(status)}">{esc(status)}</span>'


cv = crop_varieties(load_data())
user = auth.current_user()

html('<div class="mk-note"><b>Demo storage:</b> listings and requests are kept in local files and may reset when the '
     'app restarts. No listings are pre-filled; everything here was posted by a registered member.</div>')

tabs = st.tabs(["Browse listings", "Post a listing", "My activity"])

# ------------------------------------------------------------------ browse
with tabs[0]:
    listings = [l for l in store.read(LISTINGS, []) if l["status"] == "active"]

    total_t = sum(float(l["quantity"]) for l in listings)
    html(f"""<div class="mk-stats">
<div class="mk-stat"><small>Active listings</small><b>{len(listings):,}</b></div>
<div class="mk-stat"><small>Total available (t)</small><b>{total_t:,.1f}</b></div>
<div class="mk-stat"><small>Crops listed</small><b>{len({l["crop"] for l in listings})}</b></div>
<div class="mk-stat"><small>Sellers</small><b>{len({l["seller_id"] for l in listings})}</b></div>
</div>""")

    head("Browse", "Available produce", "Search and filter listings posted by farmers and traders.")
    with st.container(border=True):
        f = st.columns([2, 1, 1])
        q = f[0].text_input("Search", placeholder="Search location, description or seller")
        fc = f[1].selectbox("Crop", ["All"] + list(cv), key="f_crop")
        fv = f[2].selectbox("Variety", ["All"] + (cv[fc] if fc in cv else []), key="f_var")
    shown = [l for l in listings
             if (fc == "All" or l["crop"] == fc) and (fv == "All" or l["variety"] == fv)
             and (not q or q.lower() in " ".join([l["location"], l["description"], l["seller_name"]]).lower())]
    if not shown:
        msg = ("Be the first to post one in the 'Post a listing' tab." if not listings
               else "Try clearing the filters.")
        html(f'<div class="mk-empty"><b>No active listings match</b>{msg}</div>')
    else:
        st.caption(f"Showing {len(shown)} of {len(listings)} active listings, newest first.")
    for l in sorted(shown, key=lambda x: x["created_at"], reverse=True):
        with st.container(border=True):
            desc = f'<p class="mk-desc">{esc(l["description"])}</p>' if l["description"] else ""
            html(f'<div class="mk-top"><div><span class="mk-crop">{esc(l["crop"])}</span>'
                 f'<h3>{esc(l["variety"])}</h3>'
                 f'<div class="mk-meta">{esc(l["location"])} · Seller: {esc(l["seller_name"])} '
                 f'({esc(l["seller_role"])}) · Posted {esc(l["created_at"][:10])}</div></div>'
                 f'<div class="mk-figs"><div class="mk-fig"><small>Price</small><b>{l["price"]:,.0f}</b>'
                 f'<span>{UNIT}</span></div>'
                 f'<div class="mk-fig"><small>Quantity</small><b>{l["quantity"]:,.1f} t</b><span>available</span></div>'
                 f'</div></div>{desc}')
            if user and user["id"] != l["seller_id"]:
                with st.expander("Send purchase request"):
                    with st.form(f"req_{l['id']}", clear_on_submit=True):
                        qty = st.number_input("Quantity wanted (tons)", min_value=0.1, max_value=float(l["quantity"]),
                                              value=min(1.0, float(l["quantity"])), step=0.5)
                        offer = st.number_input(f"Your offered price ({UNIT}, optional; 0 = listed price)",
                                                min_value=0.0, value=0.0, step=10.0)
                        msg = st.text_area("Message", max_chars=500)
                        if st.form_submit_button("Submit request", type="primary"):
                            def _add(reqs):
                                reqs.append({
                                    "id": uuid.uuid4().hex, "listing_id": l["id"], "buyer_id": user["id"],
                                    "buyer_name": user["name"], "buyer_phone": user.get("phone", ""),
                                    "quantity": qty, "offer": offer or None, "message": msg.strip(),
                                    "status": "pending", "created_at": time.strftime("%Y-%m-%d %H:%M:%S")})
                            store.update(REQUESTS, [], _add)
                            st.success("Request sent to the seller.")
            elif user and user["id"] == l["seller_id"]:
                st.caption("This is your listing.")
            else:
                st.caption("Log in to send a purchase request.")

# ------------------------------------------------------------------ post
with tabs[1]:
    head("Sell", "Post a listing", "Farmers and traders can publish produce for buyers to find.")
    seller = auth.require_login(["farmer", "trader"])
    if seller:
        with st.container(border=True):
            with st.form("new_listing", clear_on_submit=True):
                combos = [(c_, v_) for c_, vs in cv.items() for v_ in vs]
                crop, variety = st.selectbox("Crop and variety", combos, format_func=lambda cv_: f"{cv_[0]} · {cv_[1]}")
                c = st.columns(2)
                qty = c[0].number_input("Quantity available (tons)", min_value=0.1, value=1.0, step=0.5)
                price = c[1].number_input(f"Asking price ({UNIT})", min_value=1.0, value=1000.0, step=10.0)
                location = st.text_input("Location", value=seller.get("city", ""), max_chars=80)
                desc = st.text_area("Description", max_chars=500)
                if st.form_submit_button("Publish listing", type="primary"):
                    if not location.strip():
                        st.error("Please enter a location.")
                    else:
                        def _add(ls):
                            ls.append({
                                "id": uuid.uuid4().hex, "seller_id": seller["id"], "seller_name": seller["name"],
                                "seller_role": seller["role"], "crop": crop, "variety": variety, "quantity": qty,
                                "price": price, "price_unit": UNIT, "location": location.strip(),
                                "description": desc.strip(), "status": "active",
                                "created_at": time.strftime("%Y-%m-%d %H:%M:%S")})
                        store.update(LISTINGS, [], _add)
                        st.success("Listing published.")

# ------------------------------------------------------------------ my activity
with tabs[2]:
    me = auth.require_login()
    if me:
        listings = store.read(LISTINGS, [])
        requests = store.read(REQUESTS, [])
        mine = [l for l in listings if l["seller_id"] == me["id"]]
        sent = [r for r in requests if r["buyer_id"] == me["id"]]
        pending_in = sum(1 for l in mine for r in requests if r["listing_id"] == l["id"] and r["status"] == "pending")
        html(f"""<div class="mk-stats">
<div class="mk-stat"><small>My listings</small><b>{len(mine)}</b></div>
<div class="mk-stat"><small>Pending requests to me</small><b>{pending_in}</b></div>
<div class="mk-stat"><small>Requests I sent</small><b>{len(sent)}</b></div>
</div>""")

        head("Selling", "My listings")
        if not mine:
            html('<div class="mk-empty"><b>No listings yet</b>You have not posted any listings.</div>')
        for l in mine:
            with st.container(border=True):
                html(f'<div class="mk-top"><div><span class="mk-crop">{esc(l["crop"])}</span>'
                     f'<h3>{esc(l["variety"])}</h3>'
                     f'<div class="mk-meta">{l["quantity"]:,.1f} t at {l["price"]:,.0f} {UNIT}</div></div>'
                     f'<div>{badge(l["status"])}</div></div>')
                incoming = [r for r in requests if r["listing_id"] == l["id"]]
                for r in incoming:
                    offer_txt = f" at {r['offer']:,.0f} {UNIT}" if r["offer"] else ""
                    note = f'<br><i>{esc(r["message"])}</i>' if r["message"] else ""
                    html(f'<div class="mk-req"><b>{esc(r["buyer_name"])}</b> wants {r["quantity"]:,.1f} t{offer_txt}'
                         f' &nbsp; {badge(r["status"])}{note}</div>')
                    if r["status"] == "pending":
                        b = st.columns([1, 1, 6])
                        for col, label, new in ((b[0], "Accept", "accepted"), (b[1], "Reject", "rejected")):
                            if col.button(label, key=f"{new}_{r['id']}"):
                                def _set(reqs, rid=r["id"], s=new, lid=l["id"]):
                                    for x in reqs:
                                        # only the listing's seller may change a request on it
                                        if x["id"] == rid and x["listing_id"] == lid and l["seller_id"] == me["id"]:
                                            x["status"] = s
                                store.update(REQUESTS, [], _set)
                                st.rerun()
                if l["status"] == "active" and st.button("Deactivate listing", key=f"off_{l['id']}"):
                    def _off(ls, lid=l["id"]):
                        for x in ls:
                            if x["id"] == lid and x["seller_id"] == me["id"]:
                                x["status"] = "inactive"
                    store.update(LISTINGS, [], _off)
                    st.rerun()

        head("Buying", "My purchase requests")
        by_id = {l["id"]: l for l in listings}
        if not sent:
            html('<div class="mk-empty"><b>No requests yet</b>You have not sent any purchase requests.</div>')
        for r in sent:
            l = by_id.get(r["listing_id"])
            label = (f'{esc(l["crop"])} · {esc(l["variety"])} from {esc(l["seller_name"])}' if l
                     else "(listing removed)")
            html(f'<div class="mk-req"><b>{label}</b><br>{r["quantity"]:,.1f} t &nbsp; {badge(r["status"])}</div>')
render_footer()
