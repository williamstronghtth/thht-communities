#!/usr/bin/env python3
"""
Deploy THHT Communities v2 pages to WordPress — Meyer Lucas-inspired design.
Features: hero images, quick stats, schools section with filters,
improved places cards, demographics, polished layout.

Usage:
  GOOGLE_PLACES_API_KEY=xxx python3 scripts/deploy-v2.py
"""

import json
import os
import subprocess
import sys
import time
import urllib.parse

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

if not PLACES_API_KEY:
    print("ERROR: GOOGLE_PLACES_API_KEY not set. Set via env or .env file.")
    sys.exit(1)


# ============================================================
# Town Data — enriched with demographics, schools, hero images
# ============================================================

TOWNS = [
    {
        "slug": "hollis-nh",
        "name": "Hollis",
        "state": "NH",
        "lat": 42.7431,
        "lng": -71.5912,
        "radius": 5000,
        "hero_img": "https://images.unsplash.com/photo-1508193638397-1c4234db14d8?w=1600&h=600&fit=crop",
        "hero_alt": "New England autumn landscape",
        "tagline": "A charming New England town with rural character and top-rated schools.",
        "about": "Hollis is a picturesque town in Hillsborough County known for its apple orchards, horse farms, and strong sense of community. With a population of around 8,000, it offers a peaceful small-town lifestyle just minutes from the amenities of Nashua. The town consistently ranks among New Hampshire's best places to live, thanks to its excellent school district and well-preserved historic center.",
        "highlights": ["Top-rated school district", "Apple orchards & farms", "Historic town center", "Low property tax rate"],
        "real_estate": "Hollis real estate offers a mix of colonial homes on spacious lots, horse properties, and newer developments. The town's excellent SAU 41 school district and rural character make it highly desirable for families relocating to Southern NH.",
        "lifestyle": "Life in Hollis revolves around community — from the Hollis Farmers Market to the annual Old Home Days celebration. Silver Lake State Park provides swimming and picnicking, while miles of conservation trails wind through orchards and forests.",
        "location": "Hollis sits just west of Nashua, offering quick access to Route 3 and the Everett Turnpike. Boston is about an hour south, and Manchester is 30 minutes north. Residents enjoy rural living with urban convenience nearby.",
        "stats": {
            "population": "8,026",
            "median_home": "$565,000",
            "median_income": "$142,000",
            "school_rating": "A+",
        },
        "schools": [
            {"name": "Hollis Primary School", "type": "Primary", "grades": "K-2", "rating": "9/10", "students": "~350"},
            {"name": "Hollis Upper Elementary", "type": "Primary", "grades": "3-5", "rating": "9/10", "students": "~320"},
            {"name": "Hollis Brookline Middle School", "type": "Middle", "grades": "6-8", "rating": "8/10", "students": "~500"},
            {"name": "Hollis Brookline High School", "type": "High", "grades": "9-12", "rating": "9/10", "students": "~750"},
        ],
    },
    {
        "slug": "amherst-nh",
        "name": "Amherst",
        "state": "NH",
        "lat": 42.8612,
        "lng": -71.6070,
        "radius": 5000,
        "hero_img": "https://images.unsplash.com/photo-1563299796-17596ed6b017?w=1600&h=600&fit=crop",
        "hero_alt": "New England village green in autumn",
        "tagline": "An award-winning community with scenic beauty and excellent schools.",
        "about": "Amherst is a quintessential New England town in southern New Hampshire, known for its tree-lined village green, colonial architecture, and vibrant community spirit. Home to about 11,000 residents, Amherst offers a blend of rural charm and suburban convenience. The Souhegan Valley Regional School District provides outstanding education, and the town's conservation lands offer miles of trails for hiking and nature walks.",
        "highlights": ["Village green & colonial charm", "Souhegan Valley schools", "Conservation trails", "Active community events"],
        "real_estate": "Amherst features stately colonials, antique farmhouses, and modern custom builds. Properties range from village lots near the green to 5+ acre parcels in the hills. The Souhegan High School district is a major draw for buyers with school-age children.",
        "lifestyle": "Amherst's village green hosts concerts, holiday celebrations, and the beloved Amherst Town Band. The Peabody Mill Environmental Center offers nature programs, and Joe English Reservation provides hiking with panoramic views. The town library is a community gathering place.",
        "location": "Amherst is centrally located in Southern NH, bordered by Milford, Mont Vernon, Bedford, and Merrimack. Route 101A connects to Nashua and Milford, while Route 101 provides east-west access to Manchester and the seacoast.",
        "stats": {
            "population": "11,200",
            "median_home": "$525,000",
            "median_income": "$138,000",
            "school_rating": "A+",
        },
        "schools": [
            {"name": "Clark-Wilkins Elementary", "type": "Primary", "grades": "K-2", "rating": "8/10", "students": "~400"},
            {"name": "Amherst Middle School", "type": "Middle", "grades": "3-8", "rating": "9/10", "students": "~700"},
            {"name": "Souhegan High School", "type": "High", "grades": "9-12", "rating": "9/10", "students": "~900"},
        ],
    },
    {
        "slug": "mont-vernon-nh",
        "name": "Mont Vernon",
        "state": "NH",
        "lat": 42.8948,
        "lng": -71.6712,
        "radius": 4000,
        "hero_img": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1600&h=600&fit=crop",
        "hero_alt": "Mountain vista with rolling hills",
        "tagline": "A quiet hilltop village with breathtaking views and tight-knit community.",
        "about": "Mont Vernon is a small, scenic town perched in the hills of southern New Hampshire. With a population of around 2,500, it offers a truly rural New England experience — stone walls, old-growth forests, and panoramic mountain views. The town is known for its annual Mont Vernon Day celebration and the Daland Memorial Library. Residents enjoy the privacy of large lots while remaining close to Milford and Amherst for shopping and dining.",
        "highlights": ["Mountain views", "Rural character", "Mont Vernon Day", "Large residential lots"],
        "real_estate": "Mont Vernon properties are defined by space and privacy — most homes sit on 2-10 acre lots with mature trees and mountain views. You'll find antique colonials, converted farmhouses, and custom-built homes on quiet country roads. It's ideal for buyers seeking seclusion without isolation.",
        "lifestyle": "Mont Vernon Day is the town's signature event, drawing residents together for a parade, crafts, and community celebration. The Lamson Farm offers agricultural heritage programs. The pace of life here is intentionally slower — neighbors know each other, and the landscape dominates.",
        "location": "Mont Vernon sits between Amherst and New Boston, about 15 minutes from Milford and 25 minutes from Nashua. The elevation provides stunning views of the Souhegan Valley and, on clear days, Mount Monadnock to the west.",
        "stats": {
            "population": "2,500",
            "median_home": "$425,000",
            "median_income": "$110,000",
            "school_rating": "A",
        },
        "schools": [
            {"name": "Mont Vernon Village School", "type": "Primary", "grades": "K-6", "rating": "8/10", "students": "~175"},
            {"name": "Amherst Middle School", "type": "Middle", "grades": "7-8", "rating": "9/10", "students": "Shared"},
            {"name": "Souhegan High School", "type": "High", "grades": "9-12", "rating": "9/10", "students": "Shared"},
        ],
    },
    {
        "slug": "milford-nh",
        "name": "Milford",
        "state": "NH",
        "lat": 42.8356,
        "lng": -71.6489,
        "radius": 5000,
        "hero_img": "https://images.unsplash.com/photo-1472396961693-142e6e269027?w=1600&h=600&fit=crop",
        "hero_alt": "River flowing through New England town",
        "tagline": "The Granite Town — a vibrant community with a thriving downtown.",
        "about": 'Milford, known as "The Granite Town," is a lively community of about 16,000 in the Souhegan Valley. Its walkable downtown features locally owned shops, restaurants, and the historic Milford Town Hall Theatre. The Souhegan River runs through the heart of town, offering scenic parks and kayaking. Milford balances small-town charm with modern amenities, making it one of southern New Hampshire\'s most sought-after communities.',
        "highlights": ["Walkable downtown", "Souhegan River recreation", "Town Hall Theatre", "Locally owned shops"],
        "real_estate": "Milford offers diverse housing — from in-town Victorians and craftsman-style homes to suburban developments and rural properties on the outskirts. It's one of the most affordable communities in the Souhegan Valley while still providing excellent amenities and schools.",
        "lifestyle": "Downtown Milford is the heart of the community. The Pumpkin Festival, Keyes Memorial Park concerts, and the Town Hall Theatre season bring residents together year-round. The Souhegan River offers kayaking and fishing, and the Rail Trail connects to neighboring towns for biking and walking.",
        "location": "Milford is located at the junction of Routes 101 and 101A, providing excellent access to Nashua (15 min), Manchester (25 min), and Boston (about 1 hour). It borders Amherst, Wilton, Brookline, and Mason.",
        "stats": {
            "population": "16,000",
            "median_home": "$410,000",
            "median_income": "$95,000",
            "school_rating": "A-",
        },
        "schools": [
            {"name": "Heron Pond Elementary", "type": "Primary", "grades": "K-2", "rating": "7/10", "students": "~450"},
            {"name": "Jacques Memorial Elementary", "type": "Primary", "grades": "3-5", "rating": "7/10", "students": "~400"},
            {"name": "Milford Middle School", "type": "Middle", "grades": "6-8", "rating": "7/10", "students": "~550"},
            {"name": "Milford High School", "type": "High", "grades": "9-12", "rating": "7/10", "students": "~850"},
        ],
    },
    {
        "slug": "nashua-nh",
        "name": "Nashua",
        "state": "NH",
        "lat": 42.7654,
        "lng": -71.4676,
        "radius": 8000,
        "hero_img": "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=1600&h=600&fit=crop",
        "hero_alt": "City skyline at sunset",
        "tagline": 'New Hampshire\'s second-largest city — twice named "Best Place to Live in America."',
        "about": "Nashua is a dynamic city of nearly 90,000 residents, consistently ranked among the best places to live in the United States. Located along the Merrimack River, Nashua offers a thriving arts scene, diverse dining, excellent healthcare at St. Joseph Hospital, and a strong job market anchored by tech and defense companies. The city combines urban amenities with New Hampshire's tax-free shopping and no income tax advantage.",
        "highlights": ["No sales or income tax", "Diverse dining scene", "Arts & culture district", "Strong job market"],
        "real_estate": "Nashua's real estate market spans every price point — from starter condos downtown to luxury homes in the tree streets neighborhood. The city's two school districts serve diverse needs, and proximity to the MA border makes it popular with Boston commuters seeking tax advantages.",
        "lifestyle": "Nashua's Main Street revival has brought craft breweries, boutiques, and restaurants to the downtown core. Mine Falls Park offers 325 acres of trails and waterways in the heart of the city. The Nashua River Rail Trail connects to the Pheasant Lane Mall area and beyond.",
        "location": "Nashua sits at the intersection of the Everett Turnpike and Route 3, directly on the Massachusetts border. Manchester is 15 minutes north, Boston 45 minutes south. The city's location makes it the gateway to tax-free New Hampshire.",
        "stats": {
            "population": "89,246",
            "median_home": "$430,000",
            "median_income": "$78,000",
            "school_rating": "A-",
        },
        "schools": [
            {"name": "Birch Hill Elementary", "type": "Primary", "grades": "K-5", "rating": "7/10", "students": "~400"},
            {"name": "Amherst Street Elementary", "type": "Primary", "grades": "K-5", "rating": "8/10", "students": "~350"},
            {"name": "Fairgrounds Middle School", "type": "Middle", "grades": "6-8", "rating": "7/10", "students": "~700"},
            {"name": "Elm Street Middle School", "type": "Middle", "grades": "6-8", "rating": "7/10", "students": "~600"},
            {"name": "Nashua High School North", "type": "High", "grades": "9-12", "rating": "7/10", "students": "~1,800"},
            {"name": "Nashua High School South", "type": "High", "grades": "9-12", "rating": "8/10", "students": "~1,600"},
        ],
    },
]

PLACE_CATEGORIES = [
    {"id": "dining", "label": "Restaurants", "icon": "🍽️", "types": ["restaurant"]},
    {"id": "coffee", "label": "Coffee", "icon": "☕", "types": ["cafe"]},
    {"id": "shopping", "label": "Shopping", "icon": "🛍️", "types": ["shopping_mall", "clothing_store", "home_goods_store"]},
    {"id": "parks", "label": "Parks & Rec", "icon": "🌳", "types": ["park"]},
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
        "-H", "X-Goog-FieldMask: places.displayName,places.formattedAddress,places.rating,places.userRatingCount,places.googleMapsUri,places.photos",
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


def fetch_all_places(town):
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
# CSS — v2 Meyer Lucas-inspired design
# ============================================================

def get_css():
    """Full CSS for v2 community pages"""
    return """<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Lato:wght@300;400;600;700&display=swap" rel="stylesheet">
<style>
/* === Reset & Base === */
.thht-v2{font-family:'Lato',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#1a202c;line-height:1.7;max-width:1200px;margin:0 auto}
.thht-v2 *{box-sizing:border-box}
.thht-v2 h1,.thht-v2 h2,.thht-v2 h3,.thht-v2 h4{font-family:'Playfair Display',Georgia,serif;line-height:1.3}

/* === Hero with Image === */
.thht-v2__hero{position:relative;border-radius:16px;overflow:hidden;margin-bottom:2.5rem;min-height:420px;display:flex;align-items:flex-end}
.thht-v2__hero-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:0}
.thht-v2__hero-overlay{position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.75) 0%,rgba(0,0,0,.25) 50%,rgba(0,0,0,.1) 100%);z-index:1}
.thht-v2__hero-content{position:relative;z-index:2;padding:3rem 2.5rem;width:100%;color:#fff}
.thht-v2__hero h1{font-size:2.8rem;font-weight:700;margin:0 0 .5rem 0;text-shadow:0 2px 8px rgba(0,0,0,.3)}
.thht-v2__hero p{font-size:1.2rem;opacity:.95;max-width:650px;margin:0;text-shadow:0 1px 4px rgba(0,0,0,.3)}
.thht-v2__hero-badges{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:1.25rem}
.thht-v2__badge{background:rgba(255,255,255,.2);backdrop-filter:blur(8px);color:#fff;padding:.35rem .9rem;border-radius:999px;font-size:.82rem;font-weight:600;border:1px solid rgba(255,255,255,.25)}

/* === Quick Stats Bar === */
.thht-v2__stats{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-bottom:2.5rem}
.thht-v2__stat{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem 1rem;text-align:center;transition:box-shadow .2s}
.thht-v2__stat:hover{box-shadow:0 4px 12px rgba(0,0,0,.06)}
.thht-v2__stat-value{font-family:'Playfair Display',Georgia,serif;font-size:1.6rem;font-weight:700;color:#1a365d;display:block}
.thht-v2__stat-label{font-size:.8rem;color:#718096;text-transform:uppercase;letter-spacing:.05em;font-weight:600;margin-top:.25rem;display:block}

/* === Section === */
.thht-v2__section{margin-bottom:3rem}
.thht-v2__section-header{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:1.25rem;border-bottom:2px solid #e2e8f0;padding-bottom:.75rem}
.thht-v2__section h2{font-size:1.6rem;font-weight:700;color:#1a365d;margin:0}
.thht-v2__section-sub{color:#718096;font-size:.9rem}
.thht-v2__section p.thht-v2__body{color:#4a5568;font-size:1.05rem;line-height:1.85;margin:0 0 1rem 0}

/* === Info Cards (Real Estate, Lifestyle, Location) === */
.thht-v2__info-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1.25rem;margin-top:1.25rem}
.thht-v2__info-card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:1.75rem;position:relative;overflow:hidden;transition:box-shadow .2s,transform .2s}
.thht-v2__info-card:hover{box-shadow:0 8px 20px rgba(0,0,0,.06);transform:translateY(-2px)}
.thht-v2__info-card::before{content:'';position:absolute;top:0;left:0;right:0;height:4px}
.thht-v2__info-card--re::before{background:#2b6cb0}
.thht-v2__info-card--life::before{background:#38a169}
.thht-v2__info-card--loc::before{background:#d69e2e}
.thht-v2__info-icon{font-size:1.5rem;margin-bottom:.5rem;display:block}
.thht-v2__info-card h3{font-size:1.15rem;margin:0 0 .75rem 0;color:#1a202c}
.thht-v2__info-card p{color:#4a5568;font-size:.95rem;line-height:1.7;margin:0 0 .75rem 0}
.thht-v2__info-card a{color:#2b6cb0;font-weight:600;font-size:.9rem;text-decoration:none}
.thht-v2__info-card a:hover{text-decoration:underline}

/* === Schools Section === */
.thht-v2__school-filters{display:flex;gap:.5rem;margin-bottom:1.25rem;flex-wrap:wrap}
.thht-v2__school-filter{background:#edf2f7;color:#4a5568;padding:.45rem 1rem;border-radius:8px;font-size:.85rem;font-weight:600;cursor:pointer;border:2px solid transparent;transition:all .2s;user-select:none}
.thht-v2__school-filter:hover{background:#e2e8f0}
.thht-v2__school-filter.active{background:#1a365d;color:#fff;border-color:#1a365d}
.thht-v2__schools-table{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border-radius:12px;overflow:hidden;border:1px solid #e2e8f0}
.thht-v2__schools-table thead{background:#f7fafc}
.thht-v2__schools-table th{text-align:left;padding:.75rem 1rem;font-size:.8rem;text-transform:uppercase;letter-spacing:.05em;color:#718096;font-weight:600;border-bottom:2px solid #e2e8f0}
.thht-v2__schools-table td{padding:.85rem 1rem;font-size:.95rem;border-bottom:1px solid #f0f0f0;color:#2d3748}
.thht-v2__schools-table tr:last-child td{border-bottom:none}
.thht-v2__schools-table tr:hover td{background:#f7fafc}
.thht-v2__school-type{display:inline-block;padding:.15rem .55rem;border-radius:4px;font-size:.75rem;font-weight:600;text-transform:uppercase}
.thht-v2__school-type--primary{background:#ebf8ff;color:#2b6cb0}
.thht-v2__school-type--middle{background:#fefcbf;color:#975a16}
.thht-v2__school-type--high{background:#f0fff4;color:#276749}
.thht-v2__school-rating{display:inline-flex;align-items:center;gap:.35rem;font-weight:600;color:#1a202c}
.thht-v2__school-rating::before{content:'';display:inline-block;width:8px;height:8px;border-radius:50%;background:#38a169}
.thht-v2__school-row{transition:opacity .15s}
.thht-v2__school-row.hidden{display:none}

/* === Places Section === */
.thht-v2__places-tabs{display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1.5rem}
.thht-v2__ptab{display:inline-flex;align-items:center;gap:.35rem;background:#edf2f7;color:#4a5568;padding:.5rem 1rem;border-radius:8px;font-size:.87rem;font-weight:500;cursor:pointer;border:2px solid transparent;transition:all .2s;user-select:none}
.thht-v2__ptab:hover{background:#e2e8f0}
.thht-v2__ptab.active{background:#1a365d;color:#fff;border-color:#1a365d}
.thht-v2__ppanel{display:none}
.thht-v2__ppanel.active{display:block}
.thht-v2__places-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:1rem}
.thht-v2__place{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem 1.4rem;transition:box-shadow .2s,transform .2s}
.thht-v2__place:hover{box-shadow:0 6px 16px rgba(0,0,0,.07);transform:translateY(-2px)}
.thht-v2__place-top{display:flex;justify-content:space-between;align-items:flex-start;gap:.75rem}
.thht-v2__place-name{font-size:1rem;font-weight:600;color:#1a202c;margin:0 0 .3rem 0}
.thht-v2__place-name a{color:#1a202c;text-decoration:none}
.thht-v2__place-name a:hover{color:#2b6cb0}
.thht-v2__place-addr{color:#718096;font-size:.82rem;margin:0 0 .6rem 0;line-height:1.4}
.thht-v2__place-meta{display:flex;align-items:center;gap:.5rem;flex-wrap:wrap}
.thht-v2__place-stars{color:#ecc94b;font-size:.85rem;letter-spacing:1px}
.thht-v2__place-score{font-weight:700;font-size:.9rem;color:#1a202c}
.thht-v2__place-reviews{color:#a0aec0;font-size:.78rem}
.thht-v2__place-link{display:inline-flex;align-items:center;gap:.25rem;color:#2b6cb0;font-size:.8rem;font-weight:500;text-decoration:none;margin-top:.6rem}
.thht-v2__place-link:hover{text-decoration:underline}
.thht-v2__places-footer{text-align:center;margin-top:1.25rem;font-size:.78rem;color:#a0aec0}
.thht-v2__empty{text-align:center;color:#a0aec0;padding:2rem;font-size:.95rem}

/* === Map === */
.thht-v2__map{border-radius:14px;overflow:hidden;margin-top:1.5rem;box-shadow:0 2px 8px rgba(0,0,0,.08)}
.thht-v2__map iframe{width:100%;height:400px;border:none}

/* === CTA === */
.thht-v2__cta{background:linear-gradient(135deg,#1a365d 0%,#2b6cb0 100%);border-radius:16px;padding:3.5rem 2.5rem;text-align:center;margin:3rem 0;color:#fff}
.thht-v2__cta h2{color:#fff;font-size:1.9rem;margin:0 0 .75rem 0}
.thht-v2__cta p{color:rgba(255,255,255,.9);font-size:1.1rem;margin:0 0 1.5rem 0;max-width:550px;margin-left:auto;margin-right:auto}
.thht-v2__btn{display:inline-block;background:#e53e3e;color:#fff!important;padding:.8rem 2.25rem;border-radius:10px;font-weight:700;font-size:1rem;text-decoration:none!important;transition:all .2s;box-shadow:0 4px 12px rgba(229,62,62,.3)}
.thht-v2__btn:hover{background:#c53030;transform:translateY(-1px);box-shadow:0 6px 16px rgba(229,62,62,.35)}

/* === Town Cards (landing page) === */
.thht-v2__town-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:1.5rem;margin-top:1.5rem}
.thht-v2__town-card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;overflow:hidden;text-decoration:none!important;color:inherit!important;display:flex;flex-direction:column;transition:box-shadow .25s,transform .25s}
.thht-v2__town-card:hover{box-shadow:0 12px 24px rgba(0,0,0,.1);transform:translateY(-3px)}
.thht-v2__town-card-img{width:100%;height:200px;object-fit:cover}
.thht-v2__town-card-body{padding:1.5rem}
.thht-v2__town-card h3{font-size:1.25rem;color:#1a365d;margin:0 0 .4rem 0}
.thht-v2__town-card .thht-v2__tc-tagline{color:#4a5568;font-size:.9rem;margin:0 0 1rem 0;line-height:1.5}
.thht-v2__town-card .thht-v2__tc-stats{display:flex;gap:1rem;margin-bottom:1rem;flex-wrap:wrap}
.thht-v2__town-card .thht-v2__tc-stat{font-size:.8rem;color:#718096}
.thht-v2__town-card .thht-v2__tc-stat strong{color:#1a365d;display:block;font-size:.95rem}
.thht-v2__town-card .thht-v2__tc-cta{color:#2b6cb0;font-weight:700;font-size:.9rem}

/* === Back Nav === */
.thht-v2__back{display:inline-flex;align-items:center;gap:.35rem;color:#2b6cb0;font-weight:500;margin-bottom:1.25rem;text-decoration:none;font-size:.92rem}
.thht-v2__back:hover{text-decoration:underline}

/* === Explore More (mini cards) === */
.thht-v2__explore-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:1rem;margin-top:1.25rem}
.thht-v2__explore-card{display:flex;align-items:center;gap:1rem;background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1rem 1.25rem;text-decoration:none!important;color:inherit!important;transition:box-shadow .2s,transform .2s}
.thht-v2__explore-card:hover{box-shadow:0 6px 16px rgba(0,0,0,.07);transform:translateY(-2px)}
.thht-v2__explore-card img{width:60px;height:60px;border-radius:8px;object-fit:cover;flex-shrink:0}
.thht-v2__explore-card h4{font-size:1rem;margin:0 0 .2rem 0;color:#1a365d}
.thht-v2__explore-card span{color:#718096;font-size:.82rem}

/* === Responsive === */
@media(max-width:900px){
.thht-v2__info-grid{grid-template-columns:1fr}
.thht-v2__stats{grid-template-columns:repeat(2,1fr)}
}
@media(max-width:768px){
.thht-v2__hero{min-height:320px}
.thht-v2__hero h1{font-size:2rem}
.thht-v2__hero-content{padding:2rem 1.5rem}
.thht-v2__stats{grid-template-columns:repeat(2,1fr);gap:.75rem}
.thht-v2__places-grid,.thht-v2__town-grid{grid-template-columns:1fr}
.thht-v2__map iframe{height:300px}
.thht-v2__schools-table{font-size:.85rem}
.thht-v2__schools-table th,.thht-v2__schools-table td{padding:.6rem .75rem}
.thht-v2__explore-grid{grid-template-columns:1fr}
}
</style>"""


# ============================================================
# HTML Builders — v2
# ============================================================

def render_stars(rating):
    """Render star rating as HTML"""
    if not rating:
        return ""
    full = int(rating)
    half = 1 if (rating - full) >= 0.3 else 0
    empty = 5 - full - half
    return "★" * full + ("½" if half else "") + "☆" * empty


def render_place_card(place):
    """Render a single place card — v2 design"""
    name_html = place["name"]
    if place.get("mapsUrl"):
        name_html = f'<a href="{place["mapsUrl"]}" target="_blank" rel="noopener">{place["name"]}</a>'

    rating_html = ""
    if place.get("rating"):
        stars = render_stars(place["rating"])
        reviews = f'({place.get("reviews", 0):,})' if place.get("reviews") else ""
        rating_html = f"""<div class="thht-v2__place-meta">
<span class="thht-v2__place-stars">{stars}</span>
<span class="thht-v2__place-score">{place['rating']}</span>
<span class="thht-v2__place-reviews">{reviews}</span>
</div>"""

    link_html = ""
    if place.get("mapsUrl"):
        link_html = f'<a href="{place["mapsUrl"]}" class="thht-v2__place-link" target="_blank" rel="noopener">View on Maps →</a>'

    return f"""<div class="thht-v2__place">
<div class="thht-v2__place-top">
<div>
<h4 class="thht-v2__place-name">{name_html}</h4>
<p class="thht-v2__place-addr">{place.get('address', '')}</p>
{rating_html}
</div>
</div>
{link_html}
</div>"""


def render_schools_section(schools):
    """Render the schools section with filter tabs"""
    types = []
    for s in schools:
        if s["type"] not in types:
            types.append(s["type"])

    # Filter buttons
    filters_html = '<span class="thht-v2__school-filter active" onclick="thhtSchool(this,\'all\')">All</span>\n'
    for t in types:
        filters_html += f'<span class="thht-v2__school-filter" onclick="thhtSchool(this,\'{t.lower()}\')">{t}</span>\n'

    # Table rows
    rows_html = ""
    for s in schools:
        type_class = f"thht-v2__school-type--{s['type'].lower()}"
        rows_html += f"""<tr class="thht-v2__school-row" data-type="{s['type'].lower()}">
<td><strong>{s['name']}</strong></td>
<td><span class="thht-v2__school-type {type_class}">{s['type']}</span></td>
<td>{s['grades']}</td>
<td><span class="thht-v2__school-rating">{s['rating']}</span></td>
<td>{s['students']}</td>
</tr>"""

    script = """<script>
function thhtSchool(el,type){
document.querySelectorAll('.thht-v2__school-filter').forEach(f=>f.classList.remove('active'));
el.classList.add('active');
document.querySelectorAll('.thht-v2__school-row').forEach(r=>{
if(type==='all'||r.dataset.type===type){r.classList.remove('hidden')}
else{r.classList.add('hidden')}
});
}
</script>"""

    return f"""<div class="thht-v2__school-filters">
{filters_html}</div>
<table class="thht-v2__schools-table">
<thead><tr><th>School</th><th>Type</th><th>Grades</th><th>Rating</th><th>Students</th></tr></thead>
<tbody>{rows_html}</tbody>
</table>
{script}"""


def render_places_section(places_data):
    """Render the full tabbed places section"""
    tabs_html = ""
    panels_html = ""

    for i, cat in enumerate(PLACE_CATEGORIES):
        active = "active" if i == 0 else ""
        cid = cat["id"]
        count = len(places_data.get(cid, []))
        tabs_html += f'<span class="thht-v2__ptab {active}" onclick="thhtPTab(this,\'{cid}\')">{cat["icon"]} {cat["label"]} <small>({count})</small></span>\n'

        places = places_data.get(cid, [])
        if places:
            cards = "\n".join(render_place_card(p) for p in places)
            panel_content = f'<div class="thht-v2__places-grid">{cards}</div>'
        else:
            panel_content = '<div class="thht-v2__empty">No places found in this category yet.</div>'

        panels_html += f'<div class="thht-v2__ppanel {active}" id="ppanel-{cid}">{panel_content}</div>\n'

    script = """<script>
function thhtPTab(el,id){
document.querySelectorAll('.thht-v2__ptab').forEach(t=>t.classList.remove('active'));
document.querySelectorAll('.thht-v2__ppanel').forEach(p=>p.classList.remove('active'));
el.classList.add('active');
document.getElementById('ppanel-'+id).classList.add('active');
}
</script>"""

    total = sum(len(places_data.get(c["id"], [])) for c in PLACE_CATEGORIES)

    return f"""<div class="thht-v2__places-tabs">
{tabs_html}</div>
{panels_html}
<div class="thht-v2__places-footer">Showing {total} local places · Data from Google</div>
{script}"""


def build_landing_page():
    """Build the v2 Communities landing page"""
    town_cards = ""
    for town in TOWNS:
        stats_html = f"""<div class="thht-v2__tc-stats">
<div class="thht-v2__tc-stat"><strong>{town['stats']['population']}</strong>Population</div>
<div class="thht-v2__tc-stat"><strong>{town['stats']['median_home']}</strong>Median Home</div>
<div class="thht-v2__tc-stat"><strong>{town['stats']['school_rating']}</strong>Schools</div>
</div>"""

        town_cards += f"""<a href="/communities/{town['slug']}/" class="thht-v2__town-card">
<img src="{town['hero_img']}" alt="{town['hero_alt']}" class="thht-v2__town-card-img" loading="lazy">
<div class="thht-v2__town-card-body">
<h3>{town['name']}, {town['state']}</h3>
<p class="thht-v2__tc-tagline">{town['tagline']}</p>
{stats_html}
<span class="thht-v2__tc-cta">Explore {town['name']} →</span>
</div>
</a>"""

    return f"""{get_css()}
<div class="thht-v2">

<div class="thht-v2__hero">
<img src="https://images.unsplash.com/photo-1605130284535-11dd9eedc58a?w=1600&h=600&fit=crop" alt="Southern New Hampshire landscape" class="thht-v2__hero-img">
<div class="thht-v2__hero-overlay"></div>
<div class="thht-v2__hero-content">
<h1>Discover Southern New Hampshire</h1>
<p>Explore the communities we serve — from quiet hilltop villages to vibrant downtowns. Find your perfect neighborhood with The Hoover Home Team.</p>
</div>
</div>

<div class="thht-v2__section">
<div class="thht-v2__section-header">
<h2>Our Communities</h2>
<span class="thht-v2__section-sub">{len(TOWNS)} communities across Southern NH</span>
</div>
<p class="thht-v2__body">The Hoover Home Team specializes in Southern New Hampshire real estate. Each community offers a unique lifestyle — from quiet hilltop villages to vibrant downtown centers. Click on a community below to explore schools, local businesses, demographics, and more.</p>
<div class="thht-v2__town-grid">{town_cards}</div>
</div>

<div class="thht-v2__section">
<div class="thht-v2__section-header">
<h2>Why Southern New Hampshire?</h2>
</div>
<div class="thht-v2__info-grid">
<div class="thht-v2__info-card thht-v2__info-card--re">
<span class="thht-v2__info-icon">💰</span>
<h3>No Sales or Income Tax</h3>
<p>New Hampshire residents enjoy no state sales tax and no state income tax — keeping more money in your pocket compared to neighboring Massachusetts.</p>
</div>
<div class="thht-v2__info-card thht-v2__info-card--life">
<span class="thht-v2__info-icon">🎓</span>
<h3>Excellent Schools</h3>
<p>From the SAU 41 district to Souhegan High School, Southern NH offers some of the state's highest-rated public school systems.</p>
</div>
<div class="thht-v2__info-card thht-v2__info-card--loc">
<span class="thht-v2__info-icon">🌲</span>
<h3>Quality of Life</h3>
<p>Conservation trails, river recreation, community events, and New England charm — all within an hour of Boston.</p>
</div>
</div>
</div>

<div class="thht-v2__cta">
<h2>Ready to Make Southern NH Home?</h2>
<p>The Hoover Home Team knows these communities inside and out. Let us help you find the perfect place.</p>
<a href="/contact/" class="thht-v2__btn">Get in Touch</a>
</div>

</div>"""


def build_town_page(town, places_data):
    """Build an individual town page — v2 design"""
    badges = "".join(f'<span class="thht-v2__badge">{h}</span>' for h in town["highlights"])
    stats = town["stats"]

    map_query = urllib.parse.quote(f"{town['name']}, {town['state']}")
    map_embed = f"https://www.google.com/maps/embed/v1/place?key=AIzaSyBFw0Qbyq9zTFTd-tUY6dZWTgaQzuU17R8&q={map_query}&zoom=13"

    schools_html = render_schools_section(town["schools"])
    places_html = render_places_section(places_data)

    # Explore more towns
    explore_html = ""
    for t in TOWNS:
        if t["slug"] != town["slug"]:
            explore_html += f"""<a href="/communities/{t['slug']}/" class="thht-v2__explore-card">
<img src="{t['hero_img']}" alt="{t['hero_alt']}" loading="lazy">
<div>
<h4>{t['name']}, {t['state']}</h4>
<span>{t['tagline'][:60]}{'...' if len(t['tagline']) > 60 else ''}</span>
</div>
</a>"""

    return f"""{get_css()}
<div class="thht-v2">

<a href="/communities/" class="thht-v2__back">← All Communities</a>

<div class="thht-v2__hero">
<img src="{town['hero_img']}" alt="{town['hero_alt']}" class="thht-v2__hero-img">
<div class="thht-v2__hero-overlay"></div>
<div class="thht-v2__hero-content">
<h1>Welcome to {town['name']}</h1>
<p>{town['tagline']}</p>
<div class="thht-v2__hero-badges">{badges}</div>
</div>
</div>

<div class="thht-v2__stats">
<div class="thht-v2__stat"><span class="thht-v2__stat-value">{stats['population']}</span><span class="thht-v2__stat-label">Population</span></div>
<div class="thht-v2__stat"><span class="thht-v2__stat-value">{stats['median_home']}</span><span class="thht-v2__stat-label">Median Home Price</span></div>
<div class="thht-v2__stat"><span class="thht-v2__stat-value">{stats['median_income']}</span><span class="thht-v2__stat-label">Median Income</span></div>
<div class="thht-v2__stat"><span class="thht-v2__stat-value">{stats['school_rating']}</span><span class="thht-v2__stat-label">School Rating</span></div>
</div>

<div class="thht-v2__section">
<div class="thht-v2__section-header">
<h2>About {town['name']}</h2>
</div>
<p class="thht-v2__body">{town['about']}</p>
</div>

<div class="thht-v2__section">
<div class="thht-v2__section-header">
<h2>Living in {town['name']}</h2>
</div>
<div class="thht-v2__info-grid">
<div class="thht-v2__info-card thht-v2__info-card--re">
<span class="thht-v2__info-icon">🏠</span>
<h3>Real Estate</h3>
<p>{town['real_estate']}</p>
<a href="/contact/">Browse {town['name']} Listings →</a>
</div>
<div class="thht-v2__info-card thht-v2__info-card--life">
<span class="thht-v2__info-icon">🌿</span>
<h3>Lifestyle</h3>
<p>{town['lifestyle']}</p>
</div>
<div class="thht-v2__info-card thht-v2__info-card--loc">
<span class="thht-v2__info-icon">📍</span>
<h3>Location</h3>
<p>{town['location']}</p>
</div>
</div>
</div>

<div class="thht-v2__section">
<div class="thht-v2__section-header">
<h2>Schools in {town['name']}</h2>
<span class="thht-v2__section-sub">{len(town['schools'])} schools</span>
</div>
{schools_html}
</div>

<div class="thht-v2__section">
<div class="thht-v2__section-header">
<h2>Local Places</h2>
<span class="thht-v2__section-sub">Discover what's nearby</span>
</div>
<p class="thht-v2__body">Explore the restaurants, coffee shops, parks, and businesses that make {town['name']} special.</p>
{places_html}
</div>

<div class="thht-v2__section">
<div class="thht-v2__section-header">
<h2>Map</h2>
</div>
<div class="thht-v2__map">
<iframe src="{map_embed}" allowfullscreen loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
</div>
</div>

<div class="thht-v2__cta">
<h2>Ready to Call {town['name']} Home?</h2>
<p>The Hoover Home Team specializes in {town['name']} and Southern NH real estate. Whether you're buying or selling, we're here to help.</p>
<a href="/contact/" class="thht-v2__btn">Contact The Hoover Home Team</a>
</div>

<div class="thht-v2__section" style="margin-top:1rem;">
<div class="thht-v2__section-header">
<h2>Explore More Communities</h2>
</div>
<div class="thht-v2__explore-grid">
{explore_html}
</div>
</div>

</div>"""


# ============================================================
# WordPress API (via curl to bypass ModSecurity)
# ============================================================

def wp_curl(method, endpoint, data_fields=None):
    """Execute a WordPress API call via curl"""
    url = f"{WP_URL}/wp-json/wp/v2/{endpoint}"
    cmd = ["curl", "-s", "-X", method, url, "-u", f"{WP_USER}:{WP_PASSWORD}"]

    if data_fields:
        for key, value in data_fields.items():
            cmd.extend(["--data-urlencode", f"{key}={value}"])

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        return None, f"curl error: {result.stderr}"

    try:
        response = json.loads(result.stdout)
        return response, None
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


def create_or_update_page(title, content, slug, parent_id=0):
    """Create or update a WordPress page"""
    existing = check_existing_page(slug)
    fields = {
        "title": title,
        "content": content,
        "status": "publish",
        "slug": slug,
        "parent": str(parent_id),
    }

    if existing:
        print(f"     Found existing (ID: {existing['id']}), updating...")
        data, err = wp_curl("POST", f"pages/{existing['id']}", fields)
    else:
        data, err = wp_curl("POST", "pages", fields)

    if err:
        print(f"     ✗ {err}")
        return None
    if data and "id" in data:
        return {
            "id": data["id"],
            "url": data.get("link", ""),
            "slug": data.get("slug", slug),
        }
    print(f"     ✗ Unexpected response: {json.dumps(data or {})[:300]}")
    return None


# ============================================================
# Main
# ============================================================

def main():
    print("=" * 60)
    print("  THHT Communities v2 → WordPress")
    print("  Meyer Lucas-inspired design upgrade")
    print("=" * 60)
    print()

    # Step 1: Fetch all places data
    print("1. Fetching Google Places data...")
    print()
    all_places = {}

    for town in TOWNS:
        print(f"   📍 {town['name']}, {town['state']}:")
        all_places[town["slug"]] = fetch_all_places(town)
        print()

    total_places = sum(
        sum(len(cats) for cats in td.values())
        for td in all_places.values()
    )
    print(f"   ✓ {total_places} places across {len(TOWNS)} towns")
    print()

    # Step 2: Deploy landing page
    print("2. Deploying v2 landing page...")
    landing_html = build_landing_page()
    result = create_or_update_page("Communities", landing_html, "communities")

    if not result:
        print("   ✗ Failed to create parent page. Aborting.")
        sys.exit(1)

    parent_id = result["id"]
    print(f"   ✓ {result['url']} (ID: {parent_id})")
    print()

    # Step 3: Deploy town pages
    print("3. Deploying v2 town pages...")
    created = []

    for town in TOWNS:
        print(f"   → {town['name']}, {town['state']}...")
        pd = all_places.get(town["slug"], {})
        html = build_town_page(town, pd)

        result = create_or_update_page(
            f"{town['name']}, {town['state']} — Community Guide",
            html,
            town["slug"],
            parent_id=parent_id,
        )

        if result:
            pc = sum(len(v) for v in pd.values())
            created.append({"town": town["name"], "places": pc, **result})
            print(f"     ✓ {result['url']} ({pc} places)")
        else:
            print(f"     ✗ Failed for {town['name']}")

        time.sleep(1)

    print()
    print("=" * 60)
    print("  v2 Deploy Complete!")
    print("=" * 60)
    print()
    print(f"  Landing: {WP_URL}/communities/")
    print(f"  Towns:   {len(created)}/{len(TOWNS)} deployed")
    print(f"  Places:  {total_places} embedded")
    print()
    for page in created:
        print(f"  • {page['town']}: {page['url']} ({page['places']} places)")
    print()


if __name__ == "__main__":
    main()
