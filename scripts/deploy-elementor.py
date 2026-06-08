#!/usr/bin/env python3
"""
Deploy THHT Communities pages to WordPress as Elementor pages.
Each section is a proper Elementor widget — fully editable via drag-and-drop.

Usage:
  GOOGLE_PLACES_API_KEY=xxx python3 scripts/deploy-elementor.py
"""

import json
import os
import random
import string
import subprocess
import sys
import time
import urllib.parse
import xmlrpc.client

# --- Load .env if present ---
ENV_PATH = os.path.join(os.path.dirname(__file__), '..', '.env')
if os.path.exists(ENV_PATH):
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, val = line.split('=', 1)
                os.environ.setdefault(key.strip(), val.strip())

# --- Config ---
WP_URL = "https://thehooverhometeam.com"
WP_USER = "chris@cbcoastrealty.com"
WP_PASSWORD = "Au1M DJEn iU9X 7YSh m7am nPSA"
PLACES_API_KEY = os.environ.get("GOOGLE_PLACES_API_KEY", "")
ELEMENTOR_VERSION = "4.1.1"

if not PLACES_API_KEY:
    print("ERROR: GOOGLE_PLACES_API_KEY not set. Set via env or .env file.")
    sys.exit(1)

# WordPress XML-RPC client
wp = xmlrpc.client.ServerProxy(f'{WP_URL}/xmlrpc.php')

# --- Town Data ---
TOWNS = [
    {
        "slug": "hollis-nh",
        "name": "Hollis",
        "state": "NH",
        "lat": 42.7431,
        "lng": -71.5912,
        "radius": 5000,
        "hero": "A charming New England town with rural character and top-rated schools.",
        "about": "Hollis is a picturesque town in Hillsborough County known for its apple orchards, horse farms, and strong sense of community. With a population of around 8,000, it offers a peaceful small-town lifestyle just minutes from the amenities of Nashua. The town consistently ranks among New Hampshire's best places to live, thanks to its excellent school district and well-preserved historic center.",
        "highlights": ["Top-rated school district", "Apple orchards & farms", "Historic town center", "Low property tax rate"],
        "real_estate": "Hollis real estate offers a mix of colonial homes on spacious lots, horse properties, and newer developments. The town's excellent SAU 41 school district and rural character make it highly desirable for families relocating to Southern NH.",
        "lifestyle": "Life in Hollis revolves around community — from the Hollis Farmers Market to the annual Old Home Days celebration. Silver Lake State Park provides swimming and picnicking, while miles of conservation trails wind through orchards and forests.",
        "location": "Hollis sits just west of Nashua, offering quick access to Route 3 and the Everett Turnpike. Boston is about an hour south, and Manchester is 30 minutes north. Residents enjoy rural living with urban convenience nearby.",
    },
    {
        "slug": "amherst-nh",
        "name": "Amherst",
        "state": "NH",
        "lat": 42.8612,
        "lng": -71.6070,
        "radius": 5000,
        "hero": "An award-winning community with scenic beauty and excellent schools.",
        "about": "Amherst is a quintessential New England town in southern New Hampshire, known for its tree-lined village green, colonial architecture, and vibrant community spirit. Home to about 11,000 residents, Amherst offers a blend of rural charm and suburban convenience. The Souhegan Valley Regional School District provides outstanding education, and the town's conservation lands offer miles of trails for hiking and nature walks.",
        "highlights": ["Village green & colonial charm", "Souhegan Valley schools", "Conservation trails", "Active community events"],
        "real_estate": "Amherst features stately colonials, antique farmhouses, and modern custom builds. Properties range from village lots near the green to 5+ acre parcels in the hills. The Souhegan High School district is a major draw for buyers with school-age children.",
        "lifestyle": "Amherst's village green hosts concerts, holiday celebrations, and the beloved Amherst Town Band. The Peabody Mill Environmental Center offers nature programs, and Joe English Reservation provides hiking with panoramic views. The town library is a community gathering place.",
        "location": "Amherst is centrally located in Southern NH, bordered by Milford, Mont Vernon, Bedford, and Merrimack. Route 101A connects to Nashua and Milford, while Route 101 provides east-west access to Manchester and the seacoast.",
    },
    {
        "slug": "mont-vernon-nh",
        "name": "Mont Vernon",
        "state": "NH",
        "lat": 42.8948,
        "lng": -71.6712,
        "radius": 4000,
        "hero": "A quiet hilltop village with breathtaking views and tight-knit community.",
        "about": "Mont Vernon is a small, scenic town perched in the hills of southern New Hampshire. With a population of around 2,500, it offers a truly rural New England experience — stone walls, old-growth forests, and panoramic mountain views. The town is known for its annual Mont Vernon Day celebration and the Daland Memorial Library. Residents enjoy the privacy of large lots while remaining close to Milford and Amherst for shopping and dining.",
        "highlights": ["Mountain views", "Rural character", "Mont Vernon Day", "Large residential lots"],
        "real_estate": "Mont Vernon properties are defined by space and privacy — most homes sit on 2-10 acre lots with mature trees and mountain views. You'll find antique colonials, converted farmhouses, and custom-built homes on quiet country roads. It's ideal for buyers seeking seclusion without isolation.",
        "lifestyle": "Mont Vernon Day is the town's signature event, drawing residents together for a parade, crafts, and community celebration. The Lamson Farm offers agricultural heritage programs. The pace of life here is intentionally slower — neighbors know each other, and the landscape dominates.",
        "location": "Mont Vernon sits between Amherst and New Boston, about 15 minutes from Milford and 25 minutes from Nashua. The elevation provides stunning views of the Souhegan Valley and, on clear days, Mount Monadnock to the west.",
    },
    {
        "slug": "milford-nh",
        "name": "Milford",
        "state": "NH",
        "lat": 42.8356,
        "lng": -71.6489,
        "radius": 5000,
        "hero": "The Granite Town — a vibrant community with a thriving downtown.",
        "about": 'Milford, known as "The Granite Town," is a lively community of about 16,000 in the Souhegan Valley. Its walkable downtown features locally owned shops, restaurants, and the historic Milford Town Hall Theatre. The Souhegan River runs through the heart of town, offering scenic parks and kayaking. Milford balances small-town charm with modern amenities, making it one of southern New Hampshire\'s most sought-after communities.',
        "highlights": ["Walkable downtown", "Souhegan River recreation", "Town Hall Theatre", "Locally owned shops"],
        "real_estate": "Milford offers diverse housing — from in-town Victorians and craftsman-style homes to suburban developments and rural properties on the outskirts. It's one of the most affordable communities in the Souhegan Valley while still providing excellent amenities and schools.",
        "lifestyle": "Downtown Milford is the heart of the community. The Pumpkin Festival, Keyes Memorial Park concerts, and the Town Hall Theatre season bring residents together year-round. The Souhegan River offers kayaking and fishing, and the Rail Trail connects to neighboring towns for biking and walking.",
        "location": "Milford is located at the junction of Routes 101 and 101A, providing excellent access to Nashua (15 min), Manchester (25 min), and Boston (about 1 hour). It borders Amherst, Wilton, Brookline, and Mason.",
    },
    {
        "slug": "nashua-nh",
        "name": "Nashua",
        "state": "NH",
        "lat": 42.7654,
        "lng": -71.4676,
        "radius": 8000,
        "hero": 'New Hampshire\'s second-largest city — twice named "Best Place to Live in America."',
        "about": "Nashua is a dynamic city of nearly 90,000 residents, consistently ranked among the best places to live in the United States. Located along the Merrimack River, Nashua offers a thriving arts scene, diverse dining, excellent healthcare at St. Joseph Hospital, and a strong job market anchored by tech and defense companies. The city combines urban amenities with New Hampshire's tax-free shopping and no income tax advantage.",
        "highlights": ["No sales or income tax", "Diverse dining scene", "Arts & culture district", "Strong job market"],
        "real_estate": "Nashua's real estate market spans every price point — from starter condos downtown to luxury homes in the tree streets neighborhood. The city's two school districts serve diverse needs, and proximity to the MA border makes it popular with Boston commuters seeking tax advantages.",
        "lifestyle": "Nashua's Main Street revival has brought craft breweries, boutiques, and restaurants to the downtown core. Mine Falls Park offers 325 acres of trails and waterways in the heart of the city. The Nashua River Rail Trail connects to the Pheasant Lane Mall area and beyond.",
        "location": "Nashua sits at the intersection of the Everett Turnpike and Route 3, directly on the Massachusetts border. Manchester is 15 minutes north, Boston 45 minutes south. The city's location makes it the gateway to tax-free New Hampshire.",
    },
]

PLACE_CATEGORIES = [
    {"id": "dining", "label": "Restaurants", "icon": "🍽️", "types": ["restaurant"]},
    {"id": "coffee", "label": "Coffee Shops", "icon": "☕", "types": ["cafe"]},
    {"id": "shopping", "label": "Shopping", "icon": "🛍️", "types": ["shopping_mall", "clothing_store", "home_goods_store"]},
    {"id": "parks", "label": "Parks & Recreation", "icon": "🌳", "types": ["park"]},
    {"id": "schools", "label": "Schools", "icon": "🎓", "types": ["school", "primary_school", "secondary_school"]},
    {"id": "beauty", "label": "Beauty & Wellness", "icon": "💆", "types": ["beauty_salon", "spa", "hair_care"]},
]


# ============================================================
# Google Places API (New) — Nearby Search
# ============================================================

def fetch_places(lat, lng, radius, types):
    """Fetch places from Google Places API (New) via curl"""
    url = "https://places.googleapis.com/v1/places:searchNearby"
    body = {
        "includedTypes": types,
        "maxResultCount": 10,
        "locationRestriction": {
            "circle": {
                "center": {"latitude": lat, "longitude": lng},
                "radius": radius,
            }
        },
    }

    cmd = [
        "curl", "-s", "-X", "POST", url,
        "-H", "Content-Type: application/json",
        "-H", f"X-Goog-Api-Key: {PLACES_API_KEY}",
        "-H", "X-Goog-FieldMask: places.displayName,places.formattedAddress,places.rating,places.userRatingCount,places.googleMapsUri",
        "-d", json.dumps(body),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        return []

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []

    return [
        {
            "name": p.get("displayName", {}).get("text", "Unknown"),
            "address": p.get("formattedAddress", ""),
            "rating": p.get("rating"),
            "reviews": p.get("userRatingCount", 0),
            "mapsUrl": p.get("googleMapsUri", ""),
        }
        for p in data.get("places", [])
    ]


def fetch_all_places_for_town(town):
    """Fetch all category places for a single town"""
    town_places = {}
    for cat in PLACE_CATEGORIES:
        print(f"      {cat['icon']} {cat['label']}...", end=" ", flush=True)
        places = fetch_places(town["lat"], town["lng"], town["radius"], cat["types"])
        town_places[cat["id"]] = places
        print(f"{len(places)} found")
        time.sleep(0.3)
    return town_places


# ============================================================
# Elementor Data Builders
# ============================================================

def gen_id():
    """Generate a 7-char hex ID like Elementor uses"""
    return ''.join(random.choices(string.hexdigits[:16], k=7))


def make_widget(widget_type, settings):
    """Create an Elementor widget element"""
    return {
        "id": gen_id(),
        "elType": "widget",
        "widgetType": widget_type,
        "settings": settings,
        "elements": [],
    }


def make_column(widgets, size=100):
    """Create an Elementor column with widgets"""
    return {
        "id": gen_id(),
        "elType": "column",
        "settings": {"_column_size": size, "_inline_size": None},
        "elements": widgets,
    }


def make_section(columns, settings=None):
    """Create an Elementor section with columns"""
    base = {
        "id": gen_id(),
        "elType": "section",
        "settings": settings or {},
        "elements": columns,
    }
    return base


def heading_widget(text, tag="h2", align="", color="", size=""):
    """Heading widget"""
    s = {"title": text, "header_size": tag}
    if align:
        s["align"] = align
    if color:
        s["title_color"] = color
    if size:
        s["typography_font_size"] = {"unit": "px", "size": int(size)}
    return make_widget("heading", s)


def text_widget(html, align=""):
    """Text Editor widget (rich text / WYSIWYG)"""
    s = {"editor": html}
    if align:
        s["align"] = align
    return make_widget("text-editor", s)


def button_widget(text, url, align="center", color="#e53e3e"):
    """Button widget"""
    return make_widget("button", {
        "text": text,
        "link": {"url": url, "is_external": False, "nofollow": False},
        "align": align,
        "button_background_color": color,
        "border_radius": {"unit": "px", "top": "8", "right": "8", "bottom": "8", "left": "8"},
    })


def spacer_widget(size=30):
    """Spacer widget"""
    return make_widget("spacer", {
        "space": {"unit": "px", "size": size},
    })


def divider_widget():
    """Divider widget"""
    return make_widget("divider", {
        "style": "solid",
        "color": "#e2e8f0",
        "weight": {"unit": "px", "size": 2},
    })


def html_widget(html_code):
    """Raw HTML widget — for places grid and other custom HTML"""
    return make_widget("html", {"html": html_code})


def google_maps_widget(town_name, state):
    """Google Maps widget"""
    return make_widget("google_maps", {
        "address": f"{town_name}, {state}",
        "zoom": {"unit": "px", "size": 13},
        "height": {"unit": "px", "size": 400},
    })


# ============================================================
# Places HTML Builder (for HTML widget)
# ============================================================

def render_stars(rating):
    """Render star rating"""
    if not rating:
        return ""
    full = int(rating)
    half = 1 if (rating - full) >= 0.3 else 0
    empty = 5 - full - half
    return "★" * full + ("½" if half else "") + "☆" * empty


def build_places_html(places_data):
    """Build the tabbed places section as HTML for an HTML widget"""
    css = """<style>
.ep-tabs{display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1.5rem}
.ep-tab{display:inline-block;background:#edf2f7;color:#4a5568;padding:.5rem 1rem;border-radius:8px;font-size:.9rem;font-weight:500;cursor:pointer;border:2px solid transparent;transition:all .2s;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif}
.ep-tab:hover{background:#e2e8f0}
.ep-tab.active{background:#1a365d;color:#fff;border-color:#1a365d}
.ep-panel{display:none}
.ep-panel.active{display:block}
.ep-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:1rem}
.ep-card{background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:1.25rem;transition:box-shadow .2s,transform .2s;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif}
.ep-card:hover{box-shadow:0 4px 12px rgba(0,0,0,.08);transform:translateY(-2px)}
.ep-name{font-size:1rem;font-weight:600;color:#1a202c;margin:0 0 .35rem 0}
.ep-name a{color:#1a202c;text-decoration:none}
.ep-name a:hover{color:#2b6cb0;text-decoration:underline}
.ep-addr{color:#718096;font-size:.85rem;margin:0 0 .5rem 0;line-height:1.4}
.ep-meta{display:flex;align-items:center;gap:.5rem;flex-wrap:wrap}
.ep-stars{color:#ecc94b;font-size:.9rem;letter-spacing:1px}
.ep-score{font-weight:600;font-size:.9rem;color:#1a202c}
.ep-rev{color:#a0aec0;font-size:.8rem}
.ep-link{color:#2b6cb0;font-size:.8rem;font-weight:500;text-decoration:none;margin-left:auto}
.ep-link:hover{text-decoration:underline}
.ep-empty{text-align:center;color:#a0aec0;padding:2rem;font-size:.95rem}
.ep-foot{text-align:center;margin-top:1rem;font-size:.8rem;color:#a0aec0}
@media(max-width:768px){.ep-grid{grid-template-columns:1fr}}
</style>"""

    tabs_html = ""
    panels_html = ""

    for i, cat in enumerate(PLACE_CATEGORIES):
        active = "active" if i == 0 else ""
        cat_id = cat["id"]
        tabs_html += f'<span class="ep-tab {active}" onclick="epTab(this,\'{cat_id}\')">{cat["icon"]} {cat["label"]}</span>\n'

        places = places_data.get(cat_id, [])
        if places:
            cards = ""
            for p in places:
                name_html = p["name"]
                if p.get("mapsUrl"):
                    name_html = f'<a href="{p["mapsUrl"]}" target="_blank" rel="noopener">{p["name"]}</a>'

                rating_html = ""
                if p.get("rating"):
                    stars = render_stars(p["rating"])
                    rev = f'({p.get("reviews", 0):,} reviews)' if p.get("reviews") else ""
                    rating_html = f'<div class="ep-meta"><span class="ep-stars">{stars}</span><span class="ep-score">{p["rating"]}</span><span class="ep-rev">{rev}</span></div>'

                cards += f"""<div class="ep-card">
<h4 class="ep-name">{name_html}</h4>
<p class="ep-addr">{p.get('address', '')}</p>
{rating_html}
</div>"""

            panel_content = f'<div class="ep-grid">{cards}</div>'
        else:
            panel_content = '<div class="ep-empty">No places found in this category yet.</div>'

        panels_html += f'<div class="ep-panel {active}" id="ep-{cat_id}">{panel_content}</div>\n'

    total = sum(len(places_data.get(c["id"], [])) for c in PLACE_CATEGORIES)

    script = """<script>
function epTab(el,id){
document.querySelectorAll('.ep-tab').forEach(t=>t.classList.remove('active'));
document.querySelectorAll('.ep-panel').forEach(p=>p.classList.remove('active'));
el.classList.add('active');
document.getElementById('ep-'+id).classList.add('active');
}
</script>"""

    return f"""{css}
<div class="ep-tabs">{tabs_html}</div>
{panels_html}
<div class="ep-foot">Showing {total} local places · Data from Google</div>
{script}"""


# ============================================================
# Elementor Page Structure Builders
# ============================================================

def build_hero_section(title, subtitle, highlights):
    """Build the hero section with gradient background"""
    badges_html = " &nbsp;•&nbsp; ".join(highlights)
    widgets = [
        heading_widget(title, tag="h1", align="center", color="#ffffff", size="42"),
        text_widget(
            f'<p style="color:rgba(255,255,255,0.9);font-size:1.15rem;max-width:600px;margin:0 auto;">{subtitle}</p>',
            align="center"
        ),
        text_widget(
            f'<p style="color:rgba(255,255,255,0.8);font-size:.9rem;margin-top:1rem;">{badges_html}</p>',
            align="center"
        ),
    ]
    return make_section(
        [make_column(widgets)],
        settings={
            "background_background": "gradient",
            "background_color": "#1a365d",
            "background_color_b": "#2b6cb0",
            "background_gradient_angle": {"unit": "deg", "size": 135},
            "padding": {"unit": "px", "top": "60", "right": "30", "bottom": "60", "left": "30"},
            "border_radius": {"unit": "px", "top": "12", "right": "12", "bottom": "12", "left": "12"},
            "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
        }
    )


def build_about_section(town_name, about_text):
    """About section"""
    return make_section([make_column([
        heading_widget(f"About {town_name}", tag="h2", color="#1a365d"),
        divider_widget(),
        text_widget(f'<p style="color:#4a5568;font-size:1.05rem;line-height:1.8;">{about_text}</p>'),
    ])], settings={
        "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
    })


def build_living_section(town, col_count=3):
    """Living In section with 3 info cards"""
    cards_html = f"""<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.25rem;">
<div style="background:#f7fafc;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;">
<h3 style="font-size:1.1rem;color:#1a202c;margin:0 0 .75rem 0;">🏠 Real Estate</h3>
<p style="color:#4a5568;font-size:.95rem;line-height:1.7;margin:0 0 .75rem 0;">{town['real_estate']}</p>
<a href="/contact/" style="color:#2b6cb0;font-weight:600;font-size:.9rem;text-decoration:none;">Browse {town['name']} Listings →</a>
</div>
<div style="background:#f7fafc;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;">
<h3 style="font-size:1.1rem;color:#1a202c;margin:0 0 .75rem 0;">🌿 Lifestyle</h3>
<p style="color:#4a5568;font-size:.95rem;line-height:1.7;margin:0;">{town['lifestyle']}</p>
</div>
<div style="background:#f7fafc;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;">
<h3 style="font-size:1.1rem;color:#1a202c;margin:0 0 .75rem 0;">📍 Location</h3>
<p style="color:#4a5568;font-size:.95rem;line-height:1.7;margin:0;">{town['location']}</p>
</div>
</div>"""

    return make_section([make_column([
        heading_widget(f"Living in {town['name']}", tag="h2", color="#1a365d"),
        divider_widget(),
        html_widget(cards_html),
    ])], settings={
        "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
    })


def build_places_section(town, places_data):
    """Local Places section with tabbed interface"""
    places_html = build_places_html(places_data)
    return make_section([make_column([
        heading_widget(f"Local Places in {town['name']}", tag="h2", color="#1a365d"),
        divider_widget(),
        text_widget(
            f'<p style="color:#4a5568;font-size:1.05rem;">Discover what makes {town["name"]} special — from local restaurants and coffee shops to parks and schools.</p>'
        ),
        html_widget(places_html),
    ])], settings={
        "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
    })


def build_map_section(town):
    """Google Maps section"""
    return make_section([make_column([
        google_maps_widget(town["name"], town["state"]),
    ])], settings={
        "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
    })


def build_cta_section(town_name):
    """Call-to-action section"""
    return make_section([make_column([
        heading_widget(f"Ready to Call {town_name} Home?", tag="h2", align="center", color="#1a365d", size="32"),
        text_widget(
            f'<p style="color:#4a5568;font-size:1.05rem;text-align:center;">The Hoover Home Team specializes in {town_name} and Southern NH real estate. Whether you\'re buying or selling, we\'re here to help.</p>'
        ),
        button_widget("Contact The Hoover Home Team", "/contact/", align="center"),
    ])], settings={
        "background_background": "classic",
        "background_color": "#f7fafc",
        "padding": {"unit": "px", "top": "50", "right": "30", "bottom": "50", "left": "30"},
        "border_radius": {"unit": "px", "top": "12", "right": "12", "bottom": "12", "left": "12"},
        "margin": {"unit": "px", "top": "20", "right": "0", "bottom": "30", "left": "0"},
    })


def build_other_towns_section(current_slug):
    """Other communities section"""
    links_html = '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:1.25rem;">'
    for t in TOWNS:
        if t["slug"] != current_slug:
            links_html += f"""<a href="/communities/{t['slug']}/" style="display:block;background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem;text-decoration:none;color:inherit;transition:box-shadow .2s,transform .2s;">
<h3 style="color:#1a365d;font-size:1.1rem;margin:0 0 .5rem 0;">{t['name']}, {t['state']}</h3>
<p style="color:#4a5568;font-size:.9rem;margin:0;">{t['hero']}</p>
</a>"""
    links_html += "</div>"

    return make_section([make_column([
        heading_widget("Explore More Communities", tag="h2", color="#1a365d"),
        divider_widget(),
        html_widget(links_html),
    ])], settings={
        "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
    })


def build_nav_back_section():
    """Back navigation"""
    return make_section([make_column([
        html_widget('<a href="/communities/" style="color:#2b6cb0;font-weight:500;font-size:.95rem;text-decoration:none;">← All Communities</a>'),
    ])], settings={
        "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "10", "left": "0"},
    })


# ============================================================
# Full Page Builders
# ============================================================

def build_town_elementor_data(town, places_data):
    """Build full Elementor data for a town page"""
    return [
        build_nav_back_section(),
        build_hero_section(
            f"{town['name']}, {town['state']}",
            town["hero"],
            town["highlights"]
        ),
        build_about_section(town["name"], town["about"]),
        build_living_section(town),
        build_places_section(town, places_data),
        build_map_section(town),
        build_cta_section(town["name"]),
        build_other_towns_section(town["slug"]),
    ]


def build_landing_elementor_data():
    """Build full Elementor data for the landing page"""
    # Town cards
    cards_html = '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:1.25rem;">'
    for town in TOWNS:
        tags = " · ".join(town["highlights"][:3])
        cards_html += f"""<a href="/communities/{town['slug']}/" style="display:block;background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;text-decoration:none;color:inherit;transition:box-shadow .2s,transform .2s;">
<h3 style="color:#1a365d;font-size:1.2rem;margin:0 0 .5rem 0;">{town['name']}, {town['state']}</h3>
<p style="color:#4a5568;font-size:.95rem;margin:0 0 .75rem 0;">{town['hero']}</p>
<p style="color:#718096;font-size:.8rem;margin:0 0 .75rem 0;">{tags}</p>
<span style="color:#2b6cb0;font-weight:600;font-size:.9rem;">Explore {town['name']} →</span>
</a>"""
    cards_html += "</div>"

    # Why Southern NH cards
    why_html = """<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.25rem;">
<div style="background:#f7fafc;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;">
<h3 style="font-size:1.1rem;color:#1a202c;margin:0 0 .75rem 0;">💰 No Sales or Income Tax</h3>
<p style="color:#4a5568;font-size:.95rem;line-height:1.7;margin:0;">New Hampshire residents enjoy no state sales tax and no state income tax — keeping more money in your pocket compared to neighboring Massachusetts.</p>
</div>
<div style="background:#f7fafc;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;">
<h3 style="font-size:1.1rem;color:#1a202c;margin:0 0 .75rem 0;">🎓 Excellent Schools</h3>
<p style="color:#4a5568;font-size:.95rem;line-height:1.7;margin:0;">From the SAU 41 district serving Hollis and Brookline to Souhegan High School in Amherst, Southern NH offers some of the state's highest-rated public school systems.</p>
</div>
<div style="background:#f7fafc;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;">
<h3 style="font-size:1.1rem;color:#1a202c;margin:0 0 .75rem 0;">🌳 Quality of Life</h3>
<p style="color:#4a5568;font-size:.95rem;line-height:1.7;margin:0;">Conservation trails, river recreation, community events, and New England charm — all within an hour of Boston. Southern NH delivers the lifestyle people dream about.</p>
</div>
<div style="background:#f7fafc;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;">
<h3 style="font-size:1.1rem;color:#1a202c;margin:0 0 .75rem 0;">📈 Strong Market</h3>
<p style="color:#4a5568;font-size:.95rem;line-height:1.7;margin:0;">Southern NH real estate consistently ranks among the hottest markets in the country. Limited inventory, strong demand, and stable appreciation make it a smart investment.</p>
</div>
</div>"""

    return [
        make_section([make_column([
            heading_widget("Discover Your Next Community", tag="h1", align="center", color="#ffffff", size="42"),
            text_widget(
                '<p style="color:rgba(255,255,255,0.9);font-size:1.15rem;max-width:600px;margin:0 auto;">Explore the neighborhoods we serve across Southern New Hampshire. Find local dining, coffee shops, parks, schools, and more in each community.</p>',
                align="center"
            ),
        ])], settings={
            "background_background": "gradient",
            "background_color": "#1a365d",
            "background_color_b": "#2b6cb0",
            "background_gradient_angle": {"unit": "deg", "size": 135},
            "padding": {"unit": "px", "top": "60", "right": "30", "bottom": "60", "left": "30"},
            "border_radius": {"unit": "px", "top": "12", "right": "12", "bottom": "12", "left": "12"},
            "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
        }),
        make_section([make_column([
            heading_widget("Southern New Hampshire Communities", tag="h2", color="#1a365d"),
            divider_widget(),
            text_widget('<p style="color:#4a5568;font-size:1.05rem;line-height:1.8;">The Hoover Home Team specializes in Southern New Hampshire real estate. Each of our service communities offers a unique lifestyle — from quiet hilltop villages to vibrant downtown centers. Click on a community below to explore what makes it special.</p>'),
            html_widget(cards_html),
        ])], settings={
            "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
        }),
        make_section([make_column([
            heading_widget("Why Southern New Hampshire?", tag="h2", color="#1a365d"),
            divider_widget(),
            html_widget(why_html),
        ])], settings={
            "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "30", "left": "0"},
        }),
        make_section([make_column([
            heading_widget("Ready to Make Southern NH Home?", tag="h2", align="center", color="#1a365d", size="32"),
            text_widget(
                '<p style="color:#4a5568;font-size:1.05rem;text-align:center;">The Hoover Home Team knows these communities inside and out. Let us help you find the perfect place.</p>'
            ),
            button_widget("Get in Touch", "/contact/", align="center"),
        ])], settings={
            "background_background": "classic",
            "background_color": "#f7fafc",
            "padding": {"unit": "px", "top": "50", "right": "30", "bottom": "50", "left": "30"},
            "border_radius": {"unit": "px", "top": "12", "right": "12", "bottom": "12", "left": "12"},
            "margin": {"unit": "px", "top": "20", "right": "0", "bottom": "0", "left": "0"},
        }),
    ]


# ============================================================
# Elementor HTML Renderer — generates post_content from _elementor_data
# ============================================================

def render_elementor_html(elementor_data, page_id):
    """
    Render Elementor JSON data to the HTML that Elementor would produce.
    This goes into post_content so the page displays on the frontend.
    """
    sections_html = ""
    for section in elementor_data:
        sections_html += render_element(section)

    return f'<div data-elementor-type="wp-page" data-elementor-id="{page_id}" class="elementor elementor-{page_id}">{sections_html}</div>'


def render_element(el):
    """Recursively render an Elementor element to HTML"""
    el_type = el.get("elType", "")
    el_id = el.get("id", "")
    settings = el.get("settings", {})
    children = el.get("elements", [])

    if el_type == "section":
        return render_section(el_id, settings, children)
    elif el_type == "column":
        return render_column(el_id, settings, children)
    elif el_type == "widget":
        return render_widget_html(el)
    return ""


def build_inline_style(settings):
    """Build inline CSS from Elementor section settings"""
    styles = []

    # Background
    bg_type = settings.get("background_background", "")
    if bg_type == "gradient":
        color_a = settings.get("background_color", "#fff")
        color_b = settings.get("background_color_b", "#fff")
        angle_data = settings.get("background_gradient_angle", {})
        angle = angle_data.get("size", 180) if isinstance(angle_data, dict) else 180
        styles.append(f"background:linear-gradient({angle}deg,{color_a} 0%,{color_b} 100%)")
    elif bg_type == "classic":
        color = settings.get("background_color", "")
        if color:
            styles.append(f"background-color:{color}")

    # Padding
    pad = settings.get("padding", {})
    if isinstance(pad, dict) and pad.get("top"):
        unit = pad.get("unit", "px")
        styles.append(f"padding:{pad.get('top','0')}{unit} {pad.get('right','0')}{unit} {pad.get('bottom','0')}{unit} {pad.get('left','0')}{unit}")

    # Margin
    margin = settings.get("margin", {})
    if isinstance(margin, dict) and margin.get("bottom"):
        unit = margin.get("unit", "px")
        styles.append(f"margin:{margin.get('top','0')}{unit} {margin.get('right','0')}{unit} {margin.get('bottom','0')}{unit} {margin.get('left','0')}{unit}")

    # Border radius
    br = settings.get("border_radius", {})
    if isinstance(br, dict) and br.get("top"):
        unit = br.get("unit", "px")
        styles.append(f"border-radius:{br.get('top','0')}{unit} {br.get('right','0')}{unit} {br.get('bottom','0')}{unit} {br.get('left','0')}{unit}")

    return ";".join(styles)


def render_section(el_id, settings, columns):
    """Render a section element"""
    style = build_inline_style(settings)
    style_attr = f' style="{style}"' if style else ""

    cols_html = "".join(render_element(col) for col in columns)

    return f"""<section class="elementor-section elementor-top-section elementor-element elementor-element-{el_id} elementor-section-boxed elementor-section-height-default elementor-section-height-default" data-id="{el_id}" data-element_type="section" data-e-type="section"{style_attr}>
<div class="elementor-container elementor-column-gap-default">{cols_html}</div>
</section>"""


def render_column(el_id, settings, widgets):
    """Render a column element"""
    col_size = settings.get("_column_size", 100)
    widgets_html = "".join(render_element(w) for w in widgets)
    populated = " elementor-element-populated" if widgets else ""

    return f"""<div class="elementor-column elementor-col-{col_size} elementor-top-column elementor-element elementor-element-{el_id}" data-id="{el_id}" data-element_type="column" data-e-type="column">
<div class="elementor-widget-wrap{populated}">{widgets_html}</div>
</div>"""


def render_widget_html(widget):
    """Render a widget element to HTML"""
    w_type = widget.get("widgetType", "")
    el_id = widget.get("id", "")
    settings = widget.get("settings", {})

    inner = ""

    if w_type == "heading":
        tag = settings.get("header_size", "h2")
        title = settings.get("title", "")
        color = settings.get("title_color", "")
        size_data = settings.get("typography_font_size", {})
        style_parts = []
        if color:
            style_parts.append(f"color:{color}")
        if isinstance(size_data, dict) and size_data.get("size"):
            style_parts.append(f"font-size:{size_data['size']}{size_data.get('unit','px')}")
        style_attr = f' style="{";".join(style_parts)}"' if style_parts else ""
        inner = f'<{tag} class="elementor-heading-title elementor-size-default"{style_attr}>{title}</{tag}>'

    elif w_type == "text-editor":
        editor = settings.get("editor", "")
        inner = editor

    elif w_type == "button":
        text = settings.get("text", "Click")
        link = settings.get("link", {})
        url = link.get("url", "#") if isinstance(link, dict) else "#"
        bg_color = settings.get("button_background_color", "#e53e3e")
        inner = f'<div class="elementor-button-wrapper"><a href="{url}" class="elementor-button" style="background-color:{bg_color};color:#fff;padding:.75rem 2rem;border-radius:8px;font-weight:600;text-decoration:none;display:inline-block;">{text}</a></div>'

    elif w_type == "spacer":
        size = 30
        space = settings.get("space", {})
        if isinstance(space, dict):
            size = space.get("size", 30)
        inner = f'<div style="height:{size}px;"></div>'

    elif w_type == "divider":
        color = settings.get("color", "#e2e8f0")
        inner = f'<div class="elementor-divider" style="border-top:2px solid {color};padding:10px 0;"></div>'

    elif w_type == "html":
        inner = settings.get("html", "")

    elif w_type == "google_maps":
        address = settings.get("address", "")
        zoom_data = settings.get("zoom", {})
        zoom = zoom_data.get("size", 13) if isinstance(zoom_data, dict) else 13
        height_data = settings.get("height", {})
        height = height_data.get("size", 400) if isinstance(height_data, dict) else 400
        map_query = urllib.parse.quote(address)
        inner = f'<div style="border-radius:12px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1);"><iframe src="https://maps.google.com/maps?q={map_query}&z={zoom}&output=embed" style="width:100%;height:{height}px;border:none;" allowfullscreen loading="lazy"></iframe></div>'

    return f"""<div class="elementor-element elementor-element-{el_id} elementor-widget elementor-widget-{w_type}" data-id="{el_id}" data-element_type="widget" data-widget_type="{w_type}.default">
<div class="elementor-widget-container">{inner}</div>
</div>"""


# ============================================================
# WordPress Deployment
# ============================================================

def wp_curl(method, endpoint, data_fields=None):
    """Execute a WordPress REST API call via curl"""
    url = f"{WP_URL}/wp-json/wp/v2/{endpoint}"
    cmd = ["curl", "-s", "-X", method, url, "-u", f"{WP_USER}:{WP_PASSWORD}"]
    if data_fields:
        for key, value in data_fields.items():
            cmd.extend(["--data-urlencode", f"{key}={value}"])
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        return None, f"curl error: {result.stderr}"
    try:
        return json.loads(result.stdout), None
    except json.JSONDecodeError:
        return None, f"Invalid JSON: {result.stdout[:300]}"


def check_existing_page(slug):
    """Check if a page with this slug already exists"""
    data, err = wp_curl("GET", f"pages?slug={slug}")
    if err:
        return None
    if isinstance(data, list) and len(data) > 0:
        return data[0]
    return None


def deploy_elementor_page(title, slug, elementor_data, parent_id=0):
    """Deploy a page with Elementor data and rendered HTML"""

    # Step 1: Check for existing page to get page_id
    existing = check_existing_page(slug)
    page_id = existing["id"] if existing else None

    # Step 2: Generate rendered HTML from Elementor data
    # (use temp ID if new page — will update after creation)
    temp_id = page_id or 99999
    rendered_html = render_elementor_html(elementor_data, temp_id)

    fields = {
        "title": title,
        "content": rendered_html,
        "status": "publish",
        "slug": slug,
        "parent": str(parent_id),
        "template": "elementor_header_footer",
    }

    if existing:
        print(f"     Found existing (ID: {page_id}), updating...")
        data, err = wp_curl("POST", f"pages/{page_id}", fields)
    else:
        data, err = wp_curl("POST", "pages", fields)

    if err:
        print(f"     ✗ {err}")
        return None

    if not data or "id" not in data:
        print(f"     ✗ Unexpected response: {json.dumps(data or {})[:300]}")
        return None

    page_id = data["id"]

    # If new page, re-render HTML with correct page_id and update
    if not existing:
        rendered_html = render_elementor_html(elementor_data, page_id)
        wp_curl("POST", f"pages/{page_id}", {"content": rendered_html})

    # Step 3: Set Elementor meta via XML-RPC (REST API doesn't expose _elementor_* meta)
    elementor_json = json.dumps(elementor_data)

    try:
        wp.wp.editPost(1, WP_USER, WP_PASSWORD, page_id, {
            "custom_fields": [
                {"key": "_elementor_edit_mode", "value": "builder"},
                {"key": "_elementor_data", "value": elementor_json},
                {"key": "_elementor_version", "value": ELEMENTOR_VERSION},
                {"key": "_elementor_template_type", "value": "wp-page"},
                # Tell Houzez theme to use Elementor header
                {"key": "fave_header_type", "value": "elementor"},
            ]
        })
    except Exception as e:
        print(f"     ✗ XML-RPC error: {e}")
        return None

    return {
        "id": page_id,
        "url": data.get("link", f"{WP_URL}/communities/{slug}/"),
        "slug": slug,
    }


# ============================================================
# Main
# ============================================================

def main():
    print("=" * 60)
    print("  THHT Communities → WordPress (Elementor Edition)")
    print("=" * 60)
    print()

    # Test XML-RPC connection
    print("0. Testing WordPress XML-RPC connection...")
    try:
        methods = wp.system.listMethods()
        print(f"   ✓ Connected ({len(methods)} methods available)")
    except Exception as e:
        print(f"   ✗ XML-RPC connection failed: {e}")
        sys.exit(1)
    print()

    # Step 1: Fetch all places data
    print("1. Fetching Google Places data for all towns...")
    print()
    all_places = {}
    for town in TOWNS:
        print(f"   📍 {town['name']}, {town['state']}:")
        all_places[town["slug"]] = fetch_all_places_for_town(town)
        print()

    total_places = sum(
        sum(len(cats) for cats in td.values())
        for td in all_places.values()
    )
    print(f"   ✓ Fetched {total_places} total places across {len(TOWNS)} towns")
    print()

    # Step 2: Deploy landing page
    print("2. Deploying Elementor landing page...")
    landing_data = build_landing_elementor_data()
    result = deploy_elementor_page("Communities", "communities", landing_data)

    if not result:
        print("   ✗ Failed to create parent page. Aborting.")
        sys.exit(1)

    parent_id = result["id"]
    print(f"   ✓ {result['url']} (ID: {parent_id})")
    print()

    # Step 3: Deploy town pages
    print("3. Deploying Elementor town pages...")
    created = []

    for town in TOWNS:
        print(f"   → {town['name']}, {town['state']}...")
        places_data = all_places.get(town["slug"], {})
        el_data = build_town_elementor_data(town, places_data)

        result = deploy_elementor_page(
            f"{town['name']}, {town['state']} — Community Guide",
            town["slug"],
            el_data,
            parent_id=parent_id,
        )

        if result:
            place_count = sum(len(v) for v in places_data.values())
            created.append({"town": town["name"], "places": place_count, **result})
            print(f"     ✓ {result['url']} ({place_count} places)")
        else:
            print(f"     ✗ Failed for {town['name']}")

        time.sleep(1)

    print()
    print("=" * 60)
    print("  Elementor Deploy Complete!")
    print("=" * 60)
    print()
    print(f"  Parent page: {WP_URL}/communities/")
    print(f"  Town pages:  {len(created)}/{len(TOWNS)} deployed")
    print(f"  Total places: {total_places} embedded")
    print()
    for page in created:
        print(f"  • {page['town']}: {page['url']} ({page['places']} places)")
    print()
    print("  ✨ All pages are now Elementor-editable!")
    print("  → Open any page in WordPress, click 'Edit with Elementor'")
    print("  → Drag, drop, and edit any section visually")
    print()
    print("  To refresh places data, just re-run this script.")
    print()


if __name__ == "__main__":
    main()
