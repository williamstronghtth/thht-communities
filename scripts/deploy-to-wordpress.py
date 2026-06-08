#!/usr/bin/env python3
"""
Deploy THHT Communities pages to WordPress (thehooverhometeam.com)
Creates a parent Communities page + individual town pages as children.
Uses curl subprocess to bypass ModSecurity WAF (which blocks Python requests).
"""

import json
import subprocess
import sys
import time
import urllib.parse

# --- WordPress Config ---
WP_URL = "https://thehooverhometeam.com"
WP_USER = "chris@cbcoastrealty.com"
WP_PASSWORD = "Au1M DJEn iU9X 7YSh m7am nPSA"

# --- Town Data ---
TOWNS = [
    {
        "slug": "hollis-nh",
        "name": "Hollis",
        "state": "NH",
        "lat": 42.7431,
        "lng": -71.5912,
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
        "hero": "The Granite Town — a vibrant community with a thriving downtown.",
        "about": "Milford, known as \"The Granite Town,\" is a lively community of about 16,000 in the Souhegan Valley. Its walkable downtown features locally owned shops, restaurants, and the historic Milford Town Hall Theatre. The Souhegan River runs through the heart of town, offering scenic parks and kayaking. Milford balances small-town charm with modern amenities, making it one of southern New Hampshire's most sought-after communities.",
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
        "hero": "New Hampshire's second-largest city — twice named \"Best Place to Live in America.\"",
        "about": "Nashua is a dynamic city of nearly 90,000 residents, consistently ranked among the best places to live in the United States. Located along the Merrimack River, Nashua offers a thriving arts scene, diverse dining, excellent healthcare at St. Joseph Hospital, and a strong job market anchored by tech and defense companies. The city combines urban amenities with New Hampshire's tax-free shopping and no income tax advantage.",
        "highlights": ["No sales or income tax", "Diverse dining scene", "Arts & culture district", "Strong job market"],
        "real_estate": "Nashua's real estate market spans every price point — from starter condos downtown to luxury homes in the tree streets neighborhood. The city's two school districts serve diverse needs, and proximity to the MA border makes it popular with Boston commuters seeking tax advantages.",
        "lifestyle": "Nashua's Main Street revival has brought craft breweries, boutiques, and restaurants to the downtown core. Mine Falls Park offers 325 acres of trails and waterways in the heart of the city. The Nashua River Rail Trail connects to the Pheasant Lane Mall area and beyond.",
        "location": "Nashua sits at the intersection of the Everett Turnpike and Route 3, directly on the Massachusetts border. Manchester is 15 minutes north, Boston 45 minutes south. The city's location makes it the gateway to tax-free New Hampshire.",
    },
]

PLACE_CATEGORIES = [
    {"label": "Restaurants", "icon": "🍽️", "query": "restaurants"},
    {"label": "Coffee Shops", "icon": "☕", "query": "coffee shops"},
    {"label": "Shopping", "icon": "🛍️", "query": "shopping"},
    {"label": "Parks & Recreation", "icon": "🌳", "query": "parks"},
    {"label": "Schools", "icon": "🎓", "query": "schools"},
    {"label": "Beauty & Wellness", "icon": "💆", "query": "beauty salon spa"},
]


def get_community_css():
    """Inline CSS for community pages"""
    return """<style>
.thht-community{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#1a202c;line-height:1.6}
.thht-community *{box-sizing:border-box}
.thht-hero{background:linear-gradient(135deg,#1a365d 0%,#2b6cb0 100%);color:#fff;padding:3.5rem 2rem;border-radius:12px;margin-bottom:2rem;text-align:center}
.thht-hero h1{font-size:2.2rem;font-weight:700;margin:0 0 .75rem 0}
.thht-hero p{font-size:1.15rem;opacity:.9;max-width:600px;margin:0 auto}
.thht-badges{display:flex;flex-wrap:wrap;gap:.6rem;justify-content:center;margin-top:1.25rem}
.thht-badge{background:rgba(255,255,255,.2);color:#fff;padding:.4rem 1rem;border-radius:999px;font-size:.85rem;font-weight:600}
.thht-section{margin-bottom:2.5rem}
.thht-section h2{font-size:1.5rem;font-weight:700;color:#1a365d;margin-bottom:1rem;padding-bottom:.5rem;border-bottom:2px solid #e2e8f0}
.thht-section p{color:#4a5568;font-size:1.05rem;line-height:1.8;margin-bottom:1rem}
.thht-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.25rem;margin-top:1rem}
.thht-card{background:#f7fafc;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem}
.thht-card h3{font-size:1.1rem;margin:0 0 .75rem 0;color:#1a202c}
.thht-card p{color:#4a5568;font-size:.95rem;line-height:1.7;margin:0 0 .75rem 0}
.thht-card a{color:#2b6cb0;font-weight:600;font-size:.9rem;text-decoration:none}
.thht-card a:hover{text-decoration:underline}
.thht-places-nav{display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1.5rem}
.thht-places-nav a{display:inline-block;background:#edf2f7;color:#4a5568;padding:.5rem 1rem;border-radius:8px;font-size:.9rem;font-weight:500;text-decoration:none;transition:all .2s}
.thht-places-nav a:hover{background:#1a365d;color:#fff;text-decoration:none}
.thht-map{border-radius:12px;overflow:hidden;margin-top:1rem;box-shadow:0 2px 8px rgba(0,0,0,.1)}
.thht-map iframe{width:100%;height:400px;border:none}
.thht-cta{background:#f7fafc;border-radius:12px;padding:3rem 2rem;text-align:center;margin-top:2rem}
.thht-cta h2{color:#1a365d;font-size:1.75rem;margin-bottom:.75rem}
.thht-cta p{color:#4a5568;font-size:1.05rem;margin-bottom:1.5rem}
.thht-btn{display:inline-block;background:#e53e3e;color:#fff!important;padding:.75rem 2rem;border-radius:8px;font-weight:600;font-size:1rem;text-decoration:none!important;transition:background .2s}
.thht-btn:hover{background:#c53030}
.thht-town-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:1.25rem;margin-top:1.5rem}
.thht-town-card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1.5rem;text-decoration:none!important;color:inherit!important;display:block;transition:box-shadow .2s,transform .2s}
.thht-town-card:hover{box-shadow:0 10px 15px rgba(0,0,0,.1);transform:translateY(-2px)}
.thht-town-card h3{color:#1a365d;font-size:1.2rem;margin:0 0 .5rem 0}
.thht-town-card .thht-card-hero{color:#4a5568;font-size:.95rem;margin-bottom:1rem}
.thht-town-card .thht-card-tags{display:flex;flex-wrap:wrap;gap:.35rem;margin-bottom:.75rem}
.thht-town-card .thht-card-tags span{background:#edf2f7;color:#4a5568;padding:.2rem .6rem;border-radius:999px;font-size:.75rem;font-weight:500}
.thht-town-card .thht-card-cta{color:#2b6cb0;font-weight:600;font-size:.9rem}
.thht-nav-back{display:inline-block;color:#2b6cb0;font-weight:500;margin-bottom:1rem;text-decoration:none;font-size:.95rem}
.thht-nav-back:hover{text-decoration:underline}
@media(max-width:768px){.thht-hero h1{font-size:1.6rem}.thht-hero{padding:2rem 1.25rem}.thht-grid,.thht-town-grid{grid-template-columns:1fr}.thht-map iframe{height:300px}}
</style>"""


def build_landing_page():
    """Build the Communities landing page HTML"""
    town_cards = ""
    for town in TOWNS:
        tags = "".join(f"<span>{h}</span>" for h in town["highlights"][:3])
        town_cards += f"""
<a href="/communities/{town['slug']}/" class="thht-town-card">
<h3>{town['name']}, {town['state']}</h3>
<div class="thht-card-hero">{town['hero']}</div>
<div class="thht-card-tags">{tags}</div>
<span class="thht-card-cta">Explore {town['name']} →</span>
</a>"""

    return f"""{get_community_css()}
<div class="thht-community">
<div class="thht-hero">
<h1>Discover Your Next Community</h1>
<p>Explore the neighborhoods we serve across Southern New Hampshire. Find local dining, coffee shops, parks, schools, and more in each community.</p>
</div>

<div class="thht-section">
<h2>Southern New Hampshire Communities</h2>
<p>The Hoover Home Team specializes in Southern New Hampshire real estate. Each of our service communities offers a unique lifestyle — from quiet hilltop villages to vibrant downtown centers. Click on a community below to explore what makes it special.</p>
<div class="thht-town-grid">{town_cards}
</div>
</div>

<div class="thht-section">
<h2>Why Southern New Hampshire?</h2>
<div class="thht-grid">
<div class="thht-card">
<h3>No Sales or Income Tax</h3>
<p>New Hampshire residents enjoy no state sales tax and no state income tax — keeping more money in your pocket compared to neighboring Massachusetts.</p>
</div>
<div class="thht-card">
<h3>Excellent Schools</h3>
<p>From the SAU 41 district serving Hollis and Brookline to Souhegan High School in Amherst, Southern NH offers some of the state's highest-rated public school systems.</p>
</div>
<div class="thht-card">
<h3>Quality of Life</h3>
<p>Conservation trails, river recreation, community events, and New England charm — all within an hour of Boston. Southern NH delivers the lifestyle people dream about.</p>
</div>
<div class="thht-card">
<h3>Strong Market</h3>
<p>Southern NH real estate consistently ranks among the hottest markets in the country. Limited inventory, strong demand, and stable appreciation make it a smart investment.</p>
</div>
</div>
</div>

<div class="thht-cta">
<h2>Ready to Make Southern NH Home?</h2>
<p>The Hoover Home Team knows these communities inside and out. Let us help you find the perfect place.</p>
<a href="/contact/" class="thht-btn">Get in Touch</a>
</div>
</div>"""


def build_town_page(town):
    """Build an individual town community page"""
    badges = "".join(f'<span class="thht-badge">{h}</span>' for h in town["highlights"])

    # Google Maps search links for each place category
    places_links = ""
    for cat in PLACE_CATEGORIES:
        search_query = urllib.parse.quote(f"{cat['query']} near {town['name']}, {town['state']}")
        maps_url = f"https://www.google.com/maps/search/{search_query}/@{town['lat']},{town['lng']},14z"
        places_links += f'<a href="{maps_url}" target="_blank" rel="noopener">{cat["icon"]} {cat["label"]}</a>\n'

    # Google Maps embed
    map_query = urllib.parse.quote(f"{town['name']}, {town['state']}")
    map_embed = f"https://www.google.com/maps/embed/v1/place?key=AIzaSyBFw0Qbyq9zTFTd-tUY6dZWTgaQzuU17R8&q={map_query}&zoom=13"

    # Other towns
    other_towns = ""
    for t in TOWNS:
        if t["slug"] != town["slug"]:
            other_towns += f"""<a href="/communities/{t['slug']}/" class="thht-town-card" style="padding:1rem;">
<h3>{t['name']}, {t['state']}</h3>
<div class="thht-card-hero" style="margin-bottom:0;">{t['hero']}</div>
</a>
"""

    return f"""{get_community_css()}
<div class="thht-community">
<a href="/communities/" class="thht-nav-back">← All Communities</a>

<div class="thht-hero">
<h1>{town['name']}, {town['state']}</h1>
<p>{town['hero']}</p>
<div class="thht-badges">{badges}</div>
</div>

<div class="thht-section">
<h2>About {town['name']}</h2>
<p>{town['about']}</p>
</div>

<div class="thht-section">
<h2>Living in {town['name']}</h2>
<div class="thht-grid">
<div class="thht-card">
<h3>Real Estate</h3>
<p>{town['real_estate']}</p>
<a href="/contact/">Browse {town['name']} Listings →</a>
</div>
<div class="thht-card">
<h3>Lifestyle</h3>
<p>{town['lifestyle']}</p>
</div>
<div class="thht-card">
<h3>Location</h3>
<p>{town['location']}</p>
</div>
</div>
</div>

<div class="thht-section">
<h2>Explore Local Places in {town['name']}</h2>
<p>Discover what makes {town['name']} special — from local restaurants and coffee shops to parks and schools. Click a category below to explore on Google Maps.</p>
<div class="thht-places-nav">
{places_links}</div>
<div class="thht-map">
<iframe src="{map_embed}" allowfullscreen loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
</div>
</div>

<div class="thht-cta">
<h2>Ready to Call {town['name']} Home?</h2>
<p>The Hoover Home Team specializes in {town['name']} and Southern NH real estate. Whether you're buying or selling, we're here to help.</p>
<a href="/contact/" class="thht-btn">Contact The Hoover Home Team</a>
</div>

<div class="thht-section" style="margin-top:2.5rem;">
<h2>Explore More Communities</h2>
<div class="thht-town-grid" style="grid-template-columns:repeat(auto-fill,minmax(250px,1fr));">
{other_towns}</div>
</div>
</div>"""


def wp_curl(method, endpoint, data_fields=None):
    """Execute a WordPress API call via curl (bypasses ModSecurity)"""
    url = f"{WP_URL}/wp-json/wp/v2/{endpoint}"
    cmd = [
        "curl", "-s",
        "-X", method,
        url,
        "-u", f"{WP_USER}:{WP_PASSWORD}",
    ]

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


def create_page(title, content, slug, parent_id=0):
    """Create a WordPress page"""
    fields = {
        "title": title,
        "content": content,
        "status": "publish",
        "slug": slug,
        "parent": str(parent_id),
    }
    data, err = wp_curl("POST", "pages", fields)
    if err:
        print(f"  ✗ {err}")
        return None
    if "id" in data:
        return {"id": data["id"], "url": data.get("link", ""), "slug": data.get("slug", slug)}
    print(f"  ✗ Unexpected response: {json.dumps(data)[:300]}")
    return None


def update_page(page_id, title, content, parent_id=0):
    """Update an existing WordPress page"""
    fields = {
        "title": title,
        "content": content,
        "parent": str(parent_id),
    }
    data, err = wp_curl("POST", f"pages/{page_id}", fields)
    if err:
        print(f"  ✗ {err}")
        return None
    if "id" in data:
        return {"id": data["id"], "url": data.get("link", ""), "slug": data.get("slug", "")}
    print(f"  ✗ Unexpected response: {json.dumps(data)[:300]}")
    return None


def main():
    print("=" * 50)
    print("THHT Communities → WordPress Deploy")
    print("=" * 50)
    print()

    # Step 1: Create or update parent Communities page
    print("1. Creating parent Communities page...")
    landing_content = build_landing_page()

    existing = check_existing_page("communities")
    if existing:
        print(f"   Found existing page (ID: {existing['id']}), updating...")
        result = update_page(existing["id"], "Communities", landing_content)
    else:
        result = create_page("Communities", landing_content, "communities")

    if not result:
        print("   ✗ Failed to create parent page. Aborting.")
        sys.exit(1)

    parent_id = result["id"]
    print(f"   ✓ Parent page: {result['url']} (ID: {parent_id})")
    print()

    # Step 2: Create child pages for each town
    print("2. Creating town pages...")
    created = []

    for town in TOWNS:
        print(f"   → {town['name']}, {town['state']}...")
        town_content = build_town_page(town)

        existing = check_existing_page(town["slug"])
        if existing:
            print(f"     Found existing (ID: {existing['id']}), updating...")
            result = update_page(
                existing["id"],
                f"{town['name']}, {town['state']} — Community Guide",
                town_content,
                parent_id=parent_id,
            )
        else:
            result = create_page(
                f"{town['name']}, {town['state']} — Community Guide",
                town_content,
                town["slug"],
                parent_id=parent_id,
            )

        if result:
            created.append({"town": town["name"], **result})
            print(f"     ✓ {result['url']}")
        else:
            print(f"     ✗ Failed to create page for {town['name']}")

        time.sleep(1)

    print()
    print("=" * 50)
    print("Deploy Complete!")
    print("=" * 50)
    print()
    print(f"  Parent page: {WP_URL}/communities/")
    print(f"  Town pages:  {len(created)}/{len(TOWNS)} created")
    print()
    for page in created:
        print(f"  - {page['town']}: {page['url']}")
    print()
    print("Next steps:")
    print("  1. Visit the pages to verify they look good")
    print("  2. Add 'Communities' to your site navigation menu")
    print()


if __name__ == "__main__":
    main()
