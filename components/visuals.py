"""Original SVG artwork + helpers for the home page.

Every image can be replaced by a real photo: drop hero.jpg / wheat.jpg / rice.jpg / gram.jpg /
marketplace.jpg (jpg, jpeg, png or webp) into assets/images/ and restart the app.
"""
from __future__ import annotations

import base64
import math
import random
from functools import lru_cache
from pathlib import Path

IMG_DIR = Path(__file__).resolve().parent.parent / "assets" / "images"
MIME = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}


def svg_uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


@lru_cache(maxsize=None)
def photo_uri(name: str) -> str | None:
    for ext, mime in MIME.items():
        p = IMG_DIR / f"{name}.{ext}"
        if p.exists():
            return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    return None


# Real photographs from Pexels (free licence). Links were taken from each photo page's own metadata.
# A file you put in assets/images/ (e.g. hero.jpg) always takes priority over these.
_PX = "https://images.pexels.com/photos/{id}/{slug}.jpeg?auto=compress&cs=tinysrgb&w={w}"
REMOTE = {
    "hero": _PX.format(id=39015, slug="wheat-field-wheat-cereals-grain-39015", w=1600),
    "wheat": _PX.format(id=326082, slug="pexels-photo-326082", w=900),
   "rice": _PX.format(id=6129011, slug="pexels-photo-6129011", w=900),
"gram": _PX.format(id=5472143, slug="pexels-photo-5472143", w=900),
    "marketplace": _PX.format(id=18778270, slug="pexels-photo-18778270", w=900),
}
PHOTO_CREDITS = ("Photos from Pexels: wheat field by Pixabay, wheat close-up by Pixabay, rice field by Quang Nguyen Vinh, "
                 "chickpeas by Alesia Kozik, grain bags by Agung Pandit Wiguna.")


def image_src(name: str) -> str:
    """Your own photo in assets/images/ first, then the Pexels photo, then built-in artwork as a last resort."""
    return photo_uri(name) or REMOTE.get(name) or svg_uri(ART[name]())


# --------------------------------------------------------------------------- building blocks
def _ear(x: float, y: float, ang: float, n: int = 9, size: float = 1.0, fill: str = "#E2B84E",
         awn: str = "#C99A2E") -> str:
    """A wheat ear whose tip is at (x, y) pointing along `ang` (radians, 0 = up)."""
    out = []
    dx, dy = math.sin(ang), -math.cos(ang)       # direction toward the tip
    px, py = -dy, dx                              # perpendicular
    for i in range(n):
        t = i * 11 * size
        bx, by = x - dx * t, y - dy * t
        for side in (-1, 1):
            gx, gy = bx + px * side * 5 * size, by + py * side * 5 * size
            rot = math.degrees(ang) + side * 22
            out.append(f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{4.2*size:.1f}" ry="{10*size:.1f}" '
                       f'transform="rotate({rot:.1f} {gx:.1f} {gy:.1f})" fill="{fill}"/>')
            ex, ey = gx + dx * 26 * size + px * side * 3, gy + dy * 26 * size + py * side * 3
            out.append(f'<line x1="{gx:.1f}" y1="{gy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{awn}" '
                       f'stroke-width="{0.9*size:.1f}" opacity=".75"/>')
    return "".join(out)


def _stalk(x0: float, y0: float, x1: float, y1: float, bend: float, width: float, stem: str, **ear_kw) -> str:
    cx, cy = (x0 + x1) / 2 + bend, (y0 + y1) / 2
    # direction at the tip of the quadratic Bezier
    tx, ty = x1 - cx, y1 - cy
    ang = math.atan2(tx, -ty)
    path = f'<path d="M{x0:.1f} {y0:.1f} Q{cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f}" stroke="{stem}" ' \
           f'stroke-width="{width}" fill="none" stroke-linecap="round"/>'
    return path + _ear(x1, y1, ang, **ear_kw)


# --------------------------------------------------------------------------- hero
def hero_art() -> str:
    W, H, HZ = 1600, 720, 400
    r = random.Random(11)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">',
         '<defs>'
         '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#0E3022"/><stop offset=".45" stop-color="#245C3D"/>'
         '<stop offset=".8" stop-color="#C8A24E"/><stop offset="1" stop-color="#F0CF7E"/></linearGradient>'
         '<radialGradient id="sun" cx=".5" cy=".5" r=".5">'
         '<stop offset="0" stop-color="#FFF3C4" stop-opacity=".95"/><stop offset=".35" stop-color="#F6D77C" stop-opacity=".5"/>'
         '<stop offset="1" stop-color="#F6D77C" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2a1d05" stop-opacity=".55"/></linearGradient>'
         '</defs>',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
         f'<circle cx="1230" cy="{HZ-40}" r="300" fill="url(#sun)"/>',
         f'<circle cx="1230" cy="{HZ-40}" r="62" fill="#FFF1BC" opacity=".95"/>']
    # distant hills
    for color, base, amp, op in (("#173F2B", HZ - 30, 40, .75), ("#1F4D33", HZ - 8, 28, .9)):
        pts = [f"0,{HZ+10}"]
        for x in range(0, W + 80, 80):
            pts.append(f"{x},{base - amp * (0.5 + 0.5 * math.sin(x / 210 + base)) :.0f}")
        pts.append(f"{W},{HZ+10}")
        p.append(f'<polygon points="{" ".join(pts)}" fill="{color}" opacity="{op}"/>')
    # field rows converging on the vanishing point
    vx = 1040
    p.append(f'<rect y="{HZ}" width="{W}" height="{H-HZ}" fill="#B8923A"/>')
    for i in range(-14, 30):
        x0, w = i * 150 - 200, 150
        col = "#C9A445" if i % 2 else "#A9822F"
        p.append(f'<polygon points="{vx},{HZ} {x0},{H} {x0+w},{H}" fill="{col}" opacity=".9"/>')
    p.append(f'<rect y="{HZ}" width="{W}" height="{H-HZ}" fill="url(#fade)"/>')
    # haze at horizon
    p.append(f'<rect y="{HZ-6}" width="{W}" height="40" fill="#F0CF7E" opacity=".35"/>')
    # foreground wheat
    for _ in range(46):
        x0 = r.uniform(520, 1700)
        y0 = H + 20
        h = r.uniform(190, 360)
        x1 = x0 + r.uniform(-60, 40)
        p.append(_stalk(x0, y0, x1, y0 - h, r.uniform(-40, 40), r.uniform(2.4, 3.6), "#8E7A2E",
                        n=r.randint(7, 9), size=r.uniform(.9, 1.35), fill=r.choice(["#E7BE52", "#DDB044", "#EFC863"])))
    p.append("</svg>")
    return "".join(p)


# --------------------------------------------------------------------------- crop cards
def _card_open(c1: str, c2: str) -> list[str]:
    return ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 340" preserveAspectRatio="xMidYMid slice">',
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs>',
            '<rect width="600" height="340" fill="url(#g)"/>']


def wheat_art() -> str:
    r = random.Random(3)
    p = _card_open("#F6E8B8", "#E5C36A")
    p.append('<ellipse cx="300" cy="372" rx="420" ry="70" fill="#B58D2E" opacity=".55"/>')
    for i in range(9):
        x1 = 120 + i * 45 + r.uniform(-10, 10)
        p.append(_stalk(300 + (i - 4) * 14, 350, x1, r.uniform(70, 120), (i - 4) * 9, 3.2, "#8E7A2E",
                        n=8, size=1.25, fill=r.choice(["#E3B545", "#D9A93A", "#EBC360"])))
    p.append("</svg>")
    return "".join(p)


def rice_art() -> str:
    r = random.Random(5)
    p = _card_open("#E3F0DA", "#9BC596")
    p.append('<rect y="280" width="600" height="60" fill="#7DB3AA" opacity=".55"/>')
    for k in range(4):
        p.append(f'<path d="M0 {292+k*13} Q150 {284+k*13} 300 {292+k*13} T600 {292+k*13}" stroke="#fff" stroke-width="1.5" '
                 f'fill="none" opacity=".5"/>')
    for i in range(6):                                         # leaves
        x = 90 + i * 85
        p.append(f'<path d="M{x} 300 Q{x+r.uniform(-60,60)} 140 {x+r.uniform(-90,90)} 60" stroke="#4E8F4E" '
                 f'stroke-width="9" fill="none" stroke-linecap="round" opacity=".55"/>')
    for i in range(5):                                         # drooping panicles
        x0 = 120 + i * 90
        top = (x0 + r.uniform(-15, 15), r.uniform(70, 110))
        end = (top[0] + r.uniform(45, 70), top[1] + r.uniform(60, 90))
        mid = (top[0] + 50, top[1] - 25)
        p.append(f'<path d="M{x0} 305 Q{x0} {top[1]} {top[0]:.0f} {top[1]:.0f}" stroke="#6C9A3E" stroke-width="3" fill="none"/>')
        p.append(f'<path d="M{top[0]:.0f} {top[1]:.0f} Q{mid[0]:.0f} {mid[1]:.0f} {end[0]:.0f} {end[1]:.0f}" '
                 f'stroke="#6C9A3E" stroke-width="2.4" fill="none"/>')
        for j in range(15):                                    # grains along the arc
            t = j / 14
            bx = (1 - t) ** 2 * top[0] + 2 * (1 - t) * t * mid[0] + t ** 2 * end[0]
            by = (1 - t) ** 2 * top[1] + 2 * (1 - t) * t * mid[1] + t ** 2 * end[1]
            for s in (-1, 1):
                gx, gy = bx + s * 4, by + 3
                p.append(f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="3.4" ry="7.5" fill="#EAD58C" '
                         f'transform="rotate({s*18} {gx:.1f} {gy:.1f})"/>')
    p.append("</svg>")
    return "".join(p)


def gram_art() -> str:
    r = random.Random(9)
    p = _card_open("#F4EBD6", "#D9C08F")
    p.append('<ellipse cx="300" cy="360" rx="440" ry="80" fill="#A07F45" opacity=".5"/>')
    for i in range(5):                                         # plants
        x0 = 90 + i * 105
        top = (x0 + r.uniform(-30, 30), r.uniform(60, 100))
        p.append(f'<path d="M{x0} 320 Q{x0+r.uniform(-30,30)} 200 {top[0]:.0f} {top[1]:.0f}" stroke="#5E8C45" stroke-width="3.5" fill="none"/>')
        for j in range(7):
            t = j / 6
            lx = x0 + (top[0] - x0) * t + r.uniform(-4, 4)
            ly = 315 - (315 - top[1]) * t
            for s in (-1, 1):
                p.append(f'<ellipse cx="{lx+s*14:.1f}" cy="{ly:.1f}" rx="13" ry="6" fill="#6FA356" '
                         f'transform="rotate({s*-25} {lx+s*14:.1f} {ly:.1f})" opacity=".92"/>')
            if j in (2, 4):                                    # pods
                px_, py_ = lx + (18 if j == 2 else -18), ly + 16
                p.append(f'<ellipse cx="{px_:.1f}" cy="{py_:.1f}" rx="9" ry="13" fill="#C7B466" stroke="#8C7E3A" stroke-width="1.5"/>')
                p.append(f'<circle cx="{px_:.1f}" cy="{py_-2:.1f}" r="3.2" fill="#9F8E43" opacity=".7"/>')
    for _ in range(26):                                        # chickpeas
        cx, cy = r.uniform(30, 570), r.uniform(300, 335)
        p.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="#D8B070" stroke="#B88F4C" stroke-width="1"/>')
        p.append(f'<circle cx="{cx-3:.1f}" cy="{cy-3:.1f}" r="2.4" fill="#F1D9A6" opacity=".9"/>')
    p.append("</svg>")
    return "".join(p)


def marketplace_art() -> str:
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" preserveAspectRatio="xMidYMid slice">',
         '<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F4EAD2"/>'
         '<stop offset="1" stop-color="#E7D3A2"/></linearGradient></defs>',
         '<rect width="640" height="440" fill="url(#m)"/>',
         '<rect y="352" width="640" height="88" fill="#C9A66B"/>',
         '<rect y="352" width="640" height="6" fill="#B08A4E"/>']
    for x, grain, mound in ((90, "#D9B56A", "#E3B545"), (260, "#CDB488", "#F1E6C4"), (430, "#C9A56B", "#D8B070")):
        p.append(f'<ellipse cx="{x+70}" cy="362" rx="85" ry="14" fill="#7a5a28" opacity=".3"/>')
        p.append(f'<path d="M{x} 350 Q{x-14} 250 {x+10} 190 L{x+130} 190 Q{x+154} 250 {x+140} 350 Z" fill="{grain}"/>')
        p.append(f'<path d="M{x+10} 190 Q{x+70} 210 {x+130} 190 L{x+124} 168 Q{x+70} 182 {x+16} 168 Z" fill="#B8935A"/>')
        p.append(f'<path d="M{x+16} 168 Q{x+70} 90 {x+124} 168 Q{x+70} 186 {x+16} 168 Z" fill="{mound}"/>')
        p.append(f'<path d="M{x+30} 215 Q{x+70} 232 {x+110} 215" stroke="#7a5a28" stroke-width="2" fill="none" opacity=".5"/>')
        p.append(f'<path d="M{x+28} 260 L{x+112} 260 M{x+26} 300 L{x+114} 300" stroke="#7a5a28" stroke-width="1.5" opacity=".25"/>')
    p.append("</svg>")
    return "".join(p)


ART = {"hero": hero_art, "wheat": wheat_art, "rice": rice_art, "gram": gram_art, "marketplace": marketplace_art}


# --------------------------------------------------------------------------- icons & charts
_ICONS = {
    "crop": '<path d="M24 40V22M24 24c0-7-5-11-12-11 0 7 5 11 12 11zM24 20c0-6 4-10 11-10 0 6-4 10-11 10z"/>',
    "calendar": '<rect x="8" y="11" width="32" height="29" rx="4"/><path d="M8 20h32M16 7v8M32 7v8"/>',
    "chart": '<path d="M8 8v32h32M14 32l8-9 6 5 10-14"/>',
    "database": '<ellipse cx="24" cy="12" rx="14" ry="5"/><path d="M10 12v24c0 3 6 5 14 5s14-2 14-5V12M10 24c0 3 6 5 14 5s14-2 14-5"/>',
    "shield": '<path d="M24 6l15 5v11c0 9-6 16-15 20C15 38 9 31 9 22V11z"/><path d="M17 24l5 5 9-10"/>',
    "grid": '<rect x="8" y="8" width="14" height="14" rx="3"/><rect x="26" y="8" width="14" height="14" rx="3"/>'
            '<rect x="8" y="26" width="14" height="14" rx="3"/><rect x="26" y="26" width="14" height="14" rx="3"/>',
}


def icon(name: str, color: str = "#1B5E3C") -> str:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none" stroke="{color}" '
           f'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">{_ICONS[name]}</svg>')
    return svg_uri(svg)


def sparkline(values: list[float], color: str = "#1B5E3C", w: int = 240, h: int = 60) -> str:
    if len(values) < 2:
        return ""
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    pts = [(i / (len(values) - 1) * (w - 8) + 4, h - 8 - (v - lo) / span * (h - 16)) for i, v in enumerate(values)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"4,{h} " + line + f" {w-4},{h}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="none">'
           f'<polygon points="{area}" fill="{color}" opacity=".12"/>'
           f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linejoin="round" '
           f'vector-effect="non-scaling-stroke"/></svg>')
    return svg_uri(svg)


# =========================================================================== ABOUT PAGE ADDITIONS
# New icons (existing icons are untouched; this only adds more).
_ICONS.update({
    "cart": '<path d="M6 8h6l5 22h20l4-16H14"/><circle cx="20" cy="38" r="3"/><circle cx="34" cy="38" r="3"/>',
    "user": '<circle cx="24" cy="16" r="8"/><path d="M8 42c0-9 7-14 16-14s16 5 16 14"/>',
    "warning": '<path d="M24 6L44 40H4z"/><path d="M24 20v10M24 35v1"/>',
})

# About page images: DIFFERENT from the Home page photos.
_ABOUT_REMOTE = {
    "about_hero": _PX.format(id=1237107, slug="pexels-photo-1237107", w=1600),     # golden field at sunset
    "about_data": _PX.format(id=669621, slug="pexels-photo-669621", w=1000),       # data charts with laptop
    "about_ml": _PX.format(id=4960323, slug="pexels-photo-4960323", w=1000),       # analysing data trends
    "about_wheat": _PX.format(id=6412593, slug="pexels-photo-6412593", w=900),     # hands holding ripe wheat
    "about_rice": _PX.format(id=226615, slug="pexels-photo-226615", w=900),        # hand holding ripe rice
    "about_gram": _PX.format(id=7656561, slug="pexels-photo-7656561", w=900),      # chickpeas close-up
   "about_market": _PX.format(id=1751226, slug="pexels-photo-1751226", w=900),  # vendor with sacks of grain 
}
ABOUT_CREDITS = "Photographs courtesy of Pexels (free licence)."


def about_image_src(name: str) -> str:
    return photo_uri(name) or _ABOUT_REMOTE.get(name) or svg_uri(ART["hero"]())


# =========================================================================== CROP INFORMATION PAGE ADDITIONS
_CROP_REMOTE = {
    "crop_wheat": _PX.format(id=11789224, slug="pexels-photo-11789224", w=900),  # hand holding ripened wheat
    "crop_rice": _PX.format(id=236473, slug="pexels-photo-236473", w=900),       # hand holding ripe golden rice
    "crop_gram": _PX.format(id=7090131, slug="pexels-photo-7090131", w=900),     # bowl of chickpeas
}
CROP_CREDITS = "Photographs courtesy of Pexels (free licence)."


def crop_image_src(crop: str) -> str:
    """crop = 'Wheat' / 'Rice' / 'Gram'. Own file, then Pexels photo, then built-in artwork."""
    key = f"crop_{crop.lower()}"
    art = ART.get(crop.lower(), ART["wheat"])
    return photo_uri(key) or _CROP_REMOTE.get(key) or svg_uri(art())