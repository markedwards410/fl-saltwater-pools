#!/usr/bin/env python3
"""Florida Saltwater Pools (floridasaltwaterpools.com) static site generator.

Standard library only. Reads data/listings.json and writes HTML pages, assets,
sitemap.xml and robots.txt into the repo root. CNAME is never touched.

  python3 -W error generate.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SITE_NAME = "Florida Saltwater Pools"
BASE_URL = "https://floridasaltwaterpools.com/"
CONTACT = "hello@floridasaltwaterpools.com"
CONTACT_LINK = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'
DBPR = "https://www.myfloridalicense.com/wl11.asp"
UPDATED = "December 24, 2026"
REPO = "https://github.com/markedwards410/fl-saltwater-pools"
e = html.escape

COUNTIES = [
    ("alachua", "Alachua", "North Central"), ("baker", "Baker", "Northeast"), ("bay", "Bay", "Panhandle"),
    ("bradford", "Bradford", "Northeast"), ("brevard", "Brevard", "Space Coast"), ("broward", "Broward", "South Florida"),
    ("calhoun", "Calhoun", "Panhandle"), ("charlotte", "Charlotte", "Southwest"), ("citrus", "Citrus", "Nature Coast"),
    ("clay", "Clay", "Northeast"), ("collier", "Collier", "Southwest"), ("columbia", "Columbia", "North Central"),
    ("desoto", "DeSoto", "Southwest"), ("dixie", "Dixie", "Nature Coast"), ("duval", "Duval", "Northeast"),
    ("escambia", "Escambia", "Panhandle"), ("flagler", "Flagler", "Northeast"), ("franklin", "Franklin", "Panhandle"),
    ("gadsden", "Gadsden", "Panhandle"), ("gilchrist", "Gilchrist", "North Central"), ("glades", "Glades", "Southwest"),
    ("gulf", "Gulf", "Panhandle"), ("hamilton", "Hamilton", "North Central"), ("hardee", "Hardee", "Central"),
    ("hendry", "Hendry", "Southwest"), ("hernando", "Hernando", "Tampa Bay"), ("highlands", "Highlands", "Central"),
    ("hillsborough", "Hillsborough", "Tampa Bay"), ("holmes", "Holmes", "Panhandle"), ("indian-river", "Indian River", "Treasure Coast"),
    ("jackson", "Jackson", "Panhandle"), ("jefferson", "Jefferson", "Panhandle"), ("lafayette", "Lafayette", "North Central"),
    ("lake", "Lake", "Central"), ("lee", "Lee", "Southwest"), ("leon", "Leon", "Panhandle"),
    ("levy", "Levy", "Nature Coast"), ("liberty", "Liberty", "Panhandle"), ("madison", "Madison", "North Central"),
    ("manatee", "Manatee", "Tampa Bay"), ("marion", "Marion", "North Central"), ("martin", "Martin", "Treasure Coast"),
    ("miami-dade", "Miami-Dade", "South Florida"), ("monroe", "Monroe", "Florida Keys"), ("nassau", "Nassau", "Northeast"),
    ("okaloosa", "Okaloosa", "Panhandle"), ("okeechobee", "Okeechobee", "Central"), ("orange", "Orange", "Central"),
    ("osceola", "Osceola", "Central"), ("palm-beach", "Palm Beach", "South Florida"), ("pasco", "Pasco", "Tampa Bay"),
    ("pinellas", "Pinellas", "Tampa Bay"), ("polk", "Polk", "Central"), ("putnam", "Putnam", "Northeast"),
    ("santa-rosa", "Santa Rosa", "Panhandle"), ("sarasota", "Sarasota", "Southwest"), ("seminole", "Seminole", "Central"),
    ("st-johns", "St. Johns", "Northeast"), ("st-lucie", "St. Lucie", "Treasure Coast"), ("sumter", "Sumter", "Central"),
    ("suwannee", "Suwannee", "North Central"), ("taylor", "Taylor", "North Central"), ("union", "Union", "Northeast"),
    ("volusia", "Volusia", "Central"), ("wakulla", "Wakulla", "Panhandle"), ("walton", "Walton", "Panhandle"),
    ("washington", "Washington", "Panhandle"),
]
COUNTY_NAMES = {s: n for s, n, _ in COUNTIES}

GUIDES = [
    ("ph-drift", "pH Drift & Muriatic Acid in Saltwater Pools"),
    ("stabilizer-cya", "CYA / Stabilizer in the Florida Sun"),
    ("hurricane-prep", "Hurricane Prep & Post-Storm Recovery"),
    ("salt-cell-cleaning", "Acid-Clean vs. Replace a Salt Cell"),
]


def load_listings():
    with open(DATA / "listings.json", encoding="utf-8") as f:
        return json.load(f)["listings"]


def by_county(listings):
    out = {s: [] for s, _, _ in COUNTIES}
    for item in listings:
        for slug in [item["county"]] + item.get("also", []):
            out.setdefault(slug, []).append(item)
    return out


LOGO = ('<svg class="logo" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="10" fill="#0b6e8a"/>'
        '<path d="M6 24c4-4 8-4 12 0s8 4 12 0 6-3 6-3" fill="none" stroke="#bff3ff" stroke-width="3" stroke-linecap="round"/>'
        '<path d="M6 31c4-4 8-4 12 0s8 4 12 0 6-3 6-3" fill="none" stroke="#7fd8ee" stroke-width="3" stroke-linecap="round"/>'
        '<circle cx="27" cy="12" r="5" fill="#ffd166"/></svg>')

NAV = [("", "Home"), ("#salt-calculator", "Salt Calculator"), ("#cell-finder", "Salt Cell Finder"),
       ("#conversion-estimator", "Conversion"), ("guides/", "Guides"), ("counties/", "Directory")]


LD_SITE_DESCRIPTION = "Florida saltwater pool directory with a pool salt addition calculator, salt cell replacement and sizing finder, saltwater conversion cost estimator, care guides, and service and conversion companies in all 67 counties."
LD_ORG_DESCRIPTION = "Independent informational directory of Florida saltwater pool service and conversion companies, with salt, salt cell, and conversion tools. Not affiliated with or endorsed by Hayward, Pentair, Jandy, CircuPool, or the Florida Department of Business and Professional Regulation (DBPR)."
LD_SECTIONS = [
    ("Pool Salt Addition Calculator", "#salt-calculator"),
    ("Salt Cell Replacement & Sizing Finder", "#cell-finder"),
    ("Saltwater Conversion Cost Estimator", "#conversion-estimator"),
    ("Florida Saltwater Pool Guides", "guides/"),
    ("Saltwater Pool Service & Conversion Companies by County", "counties/"),
    ("Pool Pros: List Your Business Free", "#list-your-business"),
]
LD_COUNTY_TITLE = "{name} County Saltwater Pool Service & Conversion Companies"
LD_COUNTY_DESC = "Saltwater pool service, salt cell repair, and salt conversion companies in {name} County, Florida, with a link to verify Florida DBPR pool contractor licenses."
LD_COUNTY_LIST = "Saltwater pool companies listed for {name} County"
LD_HUB_TITLE = "Saltwater Pool Companies by County"
LD_GUIDES_TITLE = "Florida Saltwater Pool Guides"
LD_GUIDES_CRUMB = "Guides"
LD_LLMS_SUMMARY = "Florida saltwater pool tools and an independent directory of saltwater pool service and chlorine-to-salt conversion companies, with {listings} listings across {covered} of the 67 Florida counties."
LD_LLMS_NOTE = "Florida Saltwater Pools is an independent informational directory and is not affiliated with or endorsed by Hayward, Pentair, Jandy, CircuPool, or the Florida Department of Business and Professional Regulation (DBPR). Listings describe what each company publicly states on its own website. Listings do not verify licenses, insurance, or reviews; always verify a contractor's license on the official Florida DBPR license search (https://www.myfloridalicense.com/wl11.asp). Calculator and estimator results are estimates, not quotes."
LD_LLMS_TOOLS = [
    ("Homepage", "", "overview of the tools, guides, and county directory", None),
    ("Pool Salt Addition Calculator", "#salt-calculator", "pounds of salt needed to reach a target salt level from pool volume and current salt", None),
    ("Salt Cell Replacement & Sizing Finder", "#cell-finder", "which salt cell size fits a pool, by brand and volume", None),
    ("Saltwater Conversion Cost Estimator", "#conversion-estimator", "estimated cost range to convert a chlorine pool to saltwater", None),
    ("Florida Saltwater Pool Guides", "guides/", "pH drift, stabilizer, hurricane prep, and salt cell care", None),
    ("Saltwater Pool Companies by County", "counties/", "all 67 Florida county pages", None),
    ("List Your Business Free", "#list-your-business", "for pool pros who want to be listed", None),
]


# ---------------------------------------------------------------------------
# Schema.org JSON-LD structured data + llms.txt (for Google and AI search)
# ---------------------------------------------------------------------------
def jsonld_script(data):
    """Serialize JSON-LD safely for embedding in HTML (</ becomes backslash-slash)."""
    payload = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return '<script type="application/ld+json">\n' + payload + "\n</script>"


def _breadcrumb(items, crumb_id):
    return {
        "@type": "BreadcrumbList",
        "@id": crumb_id,
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": item}
            for i, (name, item) in enumerate(items)
        ],
    }


def _listing_item(position, entry):
    item = {"@type": "LocalBusiness", "name": entry["name"]}
    if entry.get("url"):
        item["url"] = entry["url"]
    if entry.get("city"):
        item["address"] = {"@type": "PostalAddress", "addressLocality": entry["city"], "addressRegion": "FL", "addressCountry": "US"}
    if entry.get("phone"):
        item["telephone"] = entry["phone"]
    if entry.get("services"):
        item["description"] = "Services listed: " + ", ".join(entry["services"])
    return {"@type": "ListItem", "position": position, "item": item}


def _home_jsonld():
    org_id = BASE_URL + "#organization"
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": BASE_URL + "#website",
                "url": BASE_URL,
                "name": SITE_NAME,
                "description": LD_SITE_DESCRIPTION,
                "inLanguage": "en-US",
                "publisher": {"@id": org_id},
            },
            {
                "@type": "Organization",
                "@id": org_id,
                "name": SITE_NAME,
                "url": BASE_URL,
                "email": CONTACT,
                "description": LD_ORG_DESCRIPTION,
                "areaServed": {"@type": "State", "name": "Florida"},
                "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": CONTACT},
            },
            {
                "@type": "ItemList",
                "@id": BASE_URL + "#sections",
                "name": "Key sections and tools on " + SITE_NAME,
                "numberOfItems": len(LD_SECTIONS),
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": name, "url": BASE_URL + p}
                    for i, (name, p) in enumerate(LD_SECTIONS)
                ],
            },
        ],
    }


def _county_jsonld(slug, items):
    name = COUNTY_NAMES[slug]
    page_url = BASE_URL + "counties/" + slug + "/"
    graph = [
        {
            "@type": "CollectionPage",
            "@id": page_url + "#webpage",
            "url": page_url,
            "name": LD_COUNTY_TITLE.format(name=name),
            "description": LD_COUNTY_DESC.format(name=name),
            "inLanguage": "en-US",
            "isPartOf": {"@id": BASE_URL + "#website"},
            "about": {"@type": "AdministrativeArea", "name": f"{name} County, Florida"},
            "breadcrumb": {"@id": page_url + "#breadcrumb"},
        },
        _breadcrumb([
            (SITE_NAME, BASE_URL),
            ("Counties", BASE_URL + "counties/"),
            (f"{name} County", page_url),
        ], page_url + "#breadcrumb"),
    ]
    if items:
        graph[0]["mainEntity"] = {"@id": page_url + "#listings"}
        graph.append({
            "@type": "ItemList",
            "@id": page_url + "#listings",
            "name": LD_COUNTY_LIST.format(name=name),
            "numberOfItems": len(items),
            "itemListElement": [_listing_item(i + 1, x) for i, x in enumerate(items)],
        })
    return {"@context": "https://schema.org", "@graph": graph}


LD_SUBPAGES = {
    "counties/": (LD_HUB_TITLE, "Counties"),
    "guides/": (LD_GUIDES_TITLE, LD_GUIDES_CRUMB),
    "privacy/": ("Privacy Policy", "Privacy Policy"),
    "terms/": ("Terms of Use & Disclaimer", "Terms & Disclaimer"),
    "disclosure/": ("Affiliate & Sponsorship Disclosure", "Affiliate & Sponsorship Disclosure"),
}


def _subpage_jsonld(path, description):
    title, crumb = LD_SUBPAGES[path]
    page_url = BASE_URL + path
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": page_url + "#webpage",
                "url": page_url,
                "name": title,
                "description": description,
                "inLanguage": "en-US",
                "isPartOf": {"@id": BASE_URL + "#website"},
                "breadcrumb": {"@id": page_url + "#breadcrumb"},
            },
            _breadcrumb([(SITE_NAME, BASE_URL), (crumb, page_url)], page_url + "#breadcrumb"),
        ],
    }


def _meta_description(content):
    m = re.search(r'<meta name="description" content="([^"]*)"', content)
    return html.unescape(m.group(1)) if m else ""


_LD_GROUPS = {}


def add_jsonld(path, content):
    """Inject the right JSON-LD block into <head> of a generated page."""
    data = None
    if path == "index.html":
        data = _home_jsonld()
    elif path.startswith("counties/") and path.endswith("/index.html") and path != "counties/index.html":
        slug = path.split("/")[1]
        if slug in COUNTY_NAMES:
            data = _county_jsonld(slug, _LD_GROUPS.get(slug, []))
    elif path.endswith("/index.html") and path[: -len("index.html")] in LD_SUBPAGES:
        data = _subpage_jsonld(path[: -len("index.html")], _meta_description(content))
    if data is None or "application/ld+json" in content:
        return content
    return content.replace("</head>", jsonld_script(data) + "\n</head>", 1)


def build_llms_txt(listings, groups):
    rows = sorted(((len(groups.get(s, [])), n, s) for s, n, _ in COUNTIES), key=lambda r: (-r[0], r[1]))
    covered = sum(1 for r in rows if r[0])
    top = "\n".join(f"- [{n} County]({BASE_URL}counties/{s}/): {k} listing{'s' if k != 1 else ''}" for k, n, s in rows[:12] if k)
    all_counties = ", ".join(f"[{n}]({BASE_URL}counties/{s}/)" for _, n, s in sorted(rows, key=lambda r: r[1]))
    guides = "\n".join(f"- [{t}]({BASE_URL}guides/#{g})" for g, t in GUIDES)
    tools = "\n".join((f"- [{name}]({BASE_URL}{p})" if p is not None else f"- [{name}]({ext})") + (f": {desc}" if desc else "") for name, p, desc, ext in LD_LLMS_TOOLS)
    return f"""# {SITE_NAME}

> {LD_LLMS_SUMMARY.format(listings=len(listings), covered=covered)}

{LD_LLMS_NOTE}

## Key pages and tools

{tools}

## Guides

{guides}

## Counties with the most listings

{top}

## All 67 county pages

{all_counties}

## Legal

- [Privacy Policy]({BASE_URL}privacy/)
- [Terms of Use & Disclaimer]({BASE_URL}terms/)
- [Affiliate & Sponsorship Disclosure]({BASE_URL}disclosure/)

## Contact

- Email: {CONTACT}
- Sitemap: {BASE_URL}sitemap.xml
"""


def layout(path, title, description, body):
    links = []
    for p, label in NAV:
        if p.startswith("#"):
            href = ("/" + p) if path == "" else ("/" + p)
        else:
            href = "/" + p
        current = ' aria-current="page"' if p == path else ""
        links.append(f'<a href="{href}"{current}>{e(label)}</a>')
    nav = "\n".join(links)
    full_title = title if path == "" else f"{title} | {SITE_NAME}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(BASE_URL + path)}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0b6e8a">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/">{LOGO}<span>{SITE_NAME}</span></a>
    <nav class="nav" aria-label="Main">{nav}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p class="footer-brand">{SITE_NAME}</p>
    <p class="footer-disclaimer">Florida Saltwater Pools is an independent informational directory and is <strong>not affiliated with or endorsed by</strong> Hayward, Pentair, Jandy, CircuPool, or the Florida Department of Business and Professional Regulation (DBPR). Listings describe what each company publicly states on its own website as of {UPDATED}. Always verify a contractor's license on the <a href="{DBPR}" target="_blank" rel="noopener noreferrer">official Florida DBPR license search</a>.</p>
    <p class="sister-footer"><a href="/counties/">All 67 counties</a> · <a href="/guides/">Florida saltwater guides</a> · <a href="https://floridapoolcagedirectory.com/" rel="noopener">Need pool cage rescreening or repair? Visit Florida Pool Cage Directory</a> · <a href="/#list-your-business">List your business free</a> · <a href="mailto:{CONTACT}">{CONTACT}</a></p>
    <p class="footer-legal"><a href="/privacy/">Privacy Policy</a> · <a href="/terms/">Terms &amp; Disclaimer</a> · <a href="/disclosure/">Affiliate &amp; Sponsorship Disclosure</a> · <a href="{REPO}" rel="noopener">Source on GitHub</a></p>
  </div>
</footer>
<script src="/assets/app.js" defer></script>
</body>
</html>
"""


def hero(kicker, title, lead):
    return f"""<section class="page-hero"><div class="wrap">
<p class="kicker">{e(kicker)}</p>
<h1>{e(title)}</h1>
<p class="lead">{lead}</p>
</div></section>"""


def dbpr_note(county_name):
    return f"""<aside class="note note-license" role="note"><strong>Check the license before you hire.</strong> Pool construction and many equipment installations in Florida require a state license. Verify any pool contractor's Florida license (for example CPC, Certified Pool/Spa Contractor, or RP, Registered Pool/Spa Contractor) for free on the official Florida DBPR license search: <a href="{DBPR}" target="_blank" rel="noopener noreferrer">myfloridalicense.com license verification</a>. A listing on this {e(county_name)} County page is not a license check or an endorsement.</aside>"""


def listing_card(item, page_slug):
    home = item["county"]
    serves = ""
    if home != page_slug:
        serves = f'<span class="badge badge-muted">Based in {e(COUNTY_NAMES.get(home, home))} County</span>'
    chips = "".join(f"<li>{e(s)}</li>" for s in item.get("services", []))
    meta = [f'<span>{e(item["city"])}, FL</span>']
    if item.get("phone"):
        tel = "".join(ch for ch in item["phone"] if ch.isdigit())
        meta.append(f'<a href="tel:{tel}">{e(item["phone"])}</a>')
    lic = item.get("license", "")
    if lic.startswith(("CPC", "RP")):
        meta.append(f"<span>License shown on its site: {e(lic)}</span>")
    search = e(" ".join([item["name"], item["city"], " ".join(item.get("services", [])), item.get("summary", "")]).lower())
    return f"""<article class="card listing" data-search="{search}">
  <div class="card-top"><span class="badge">{e(COUNTY_NAMES.get(home, home))} County</span>{serves}</div>
  <h3>{e(item["name"])}</h3>
  <p class="meta">{" · ".join(meta)}</p>
  <p>{e(item["summary"])}</p>
  <ul class="chips">{chips}</ul>
  <div class="card-actions">
    <a class="btn btn-primary btn-sm" href="{e(item["url"])}" target="_blank" rel="noopener noreferrer">Visit website</a>
    <a class="btn btn-outline btn-sm" href="{DBPR}" target="_blank" rel="noopener noreferrer">Verify FL license</a>
  </div>
</article>"""


def county_options():
    return "\n".join(f'<option value="/counties/{s}/">{e(n)} County</option>' for s, n, _ in sorted(COUNTIES, key=lambda c: c[1]))


def county_grid(groups):
    cards = []
    for s, n, region in sorted(COUNTIES, key=lambda c: c[1]):
        k = len(groups.get(s, []))
        label = f"{k} listing{'s' if k != 1 else ''}" if k else "List your business free"
        cards.append(f'<a class="county-card{" has" if k else ""}" href="/counties/{s}/" data-county="{e(n.lower())}"><span class="county-name">{e(n)}</span><span class="county-count">{label}</span></a>')
    return "\n".join(cards)


SALT_CALC = """
<section class="section" id="salt-calculator"><div class="wrap">
  <div class="tool">
    <div class="tool-head"><p class="kicker">Free tool</p><h2>Pool Salt Addition Calculator</h2>
    <p>Find out how many pounds of pool salt, and how many 40-lb bags, you need to reach your target salt level.</p></div>
    <form class="tool-grid" id="salt-form" novalidate>
      <div class="fields">
        <label>Pool volume (gallons)<input type="number" id="salt-gallons" min="100" max="200000" step="100" placeholder="e.g. 15000" inputmode="numeric"></label>
        <details class="volume-helper"><summary>Don't know your gallons? Estimate from size</summary>
          <div class="helper-grid">
            <label>Length (ft)<input type="number" id="v-length" min="1" step="0.5" inputmode="decimal"></label>
            <label>Width (ft)<input type="number" id="v-width" min="1" step="0.5" inputmode="decimal"></label>
            <label>Avg depth (ft)<input type="number" id="v-depth" min="1" step="0.1" inputmode="decimal" placeholder="(shallow + deep) / 2"></label>
          </div>
          <p class="small muted">Rectangular pool: length &times; width &times; average depth &times; 7.5. <button type="button" class="linklike" id="v-apply">Use this volume</button></p>
          <p class="small" id="v-result" aria-live="polite"></p>
        </details>
        <div class="two">
          <label>Current salt (ppm)<input type="number" id="salt-current" min="0" max="10000" step="50" placeholder="e.g. 2400" inputmode="numeric"></label>
          <label>Target salt (ppm)<input type="number" id="salt-target" min="0" max="10000" step="50" value="3200" inputmode="numeric"></label>
        </div>
        <button type="submit" class="btn btn-primary">Calculate salt needed</button>
      </div>
      <div class="result" id="salt-result" aria-live="polite">
        <p class="muted">Enter your pool volume and current salt level to see results.</p>
      </div>
    </form>
    <p class="small muted">Formula: lbs = gallons &times; (target ppm &minus; current ppm) &times; 8.34 &divide; 1,000,000. Estimates only; salt purity and test accuracy vary. Add salt gradually with the pump running, brush to dissolve, and retest after about 24 hours. Check your salt system's manual for its recommended salt range.</p>
  </div>
</div></section>"""

CELL_FINDER = """
<section class="section section-alt" id="cell-finder"><div class="wrap">
  <div class="tool">
    <div class="tool-head"><p class="kicker">Free tool</p><h2>Salt Cell Replacement &amp; Sizing Finder</h2>
    <p>Florida pools run nearly year-round, so many pros recommend a cell rated for more than your actual pool volume. Pick your brand and pool size to see a recommendation sized at about 1.5&times; or 2&times; your pool volume.</p></div>
    <form class="tool-grid" id="cell-form" novalidate>
      <div class="fields">
        <label>Brand / system<select id="cell-brand">
          <option value="hayward">Hayward AquaRite (T-CELL)</option>
          <option value="pentair">Pentair IntelliChlor (IC)</option>
          <option value="jandy">Jandy AquaPure (PLC)</option>
          <option value="circupool-rj">CircuPool RJ+</option>
          <option value="circupool-sj">CircuPool SJ</option>
        </select></label>
        <label>Pool volume (gallons)<input type="number" id="cell-gallons" min="100" max="200000" step="100" placeholder="e.g. 15000" inputmode="numeric"></label>
        <fieldset class="radios"><legend>Florida sizing cushion</legend>
          <label><input type="radio" name="cushion" value="1.5" checked> 1.5&times; pool volume</label>
          <label><input type="radio" name="cushion" value="2"> 2&times; pool volume</label>
        </fieldset>
        <button type="submit" class="btn btn-primary">Find my cell</button>
      </div>
      <div class="result" id="cell-result" aria-live="polite"><p class="muted">Choose your system and enter your pool volume.</p></div>
    </form>
    <p class="small muted">Cell ratings are commonly published manufacturer maximum pool sizes. Replacement price ranges are typical online prices seen in late 2026 and change often. Confirm compatibility with your control unit, because cells are generally not interchangeable across brands. Retail links are ordinary search links today; see our <a href="/disclosure/">disclosure</a>.</p>
  </div>
</div></section>"""

CONVERSION = """
<section class="section" id="conversion-estimator"><div class="wrap">
  <div class="tool">
    <div class="tool-head"><p class="kicker">Free tool</p><h2>Saltwater Conversion Cost Estimator</h2>
    <p>Compare a realistic budget for converting a chlorine pool to salt, as a DIY project or with a licensed Florida pool contractor.</p></div>
    <form class="tool-grid" id="conv-form" novalidate>
      <div class="fields">
        <label>Pool size<select id="conv-size">
          <option value="small">Small (up to 15,000 gal)</option>
          <option value="medium" selected>Medium (15,000&ndash;25,000 gal)</option>
          <option value="large">Large (25,000&ndash;40,000 gal)</option>
        </select></label>
        <fieldset class="radios"><legend>Who installs it?</legend>
          <label><input type="radio" name="installer" value="diy"> DIY installation</label>
          <label><input type="radio" name="installer" value="pro" checked> Licensed Florida pool contractor</label>
        </fieldset>
        <button type="submit" class="btn btn-primary">Estimate cost</button>
      </div>
      <div class="result" id="conv-result" aria-live="polite"></div>
    </form>
    <p class="small muted">Budget ranges are compiled from published 2026 Florida and national conversion cost guides and are estimates only, not quotes. Electrical work may require a permit and a licensed electrician. Get written quotes from licensed contractors and verify their license on the <a href="https://www.myfloridalicense.com/wl11.asp" target="_blank" rel="noopener noreferrer">DBPR license search</a>.</p>
  </div>
</div></section>"""


# ---- Request Free Local Quotes form (runs in the browser; opens a pre-filled mailto: email to {CONTACT}) ----
QUOTE_SERVICES = [
    'Weekly saltwater pool service',
    'Salt cell repair or replacement',
    'Chlorine-to-saltwater conversion',
    'Water chemistry / troubleshooting',
    'Other saltwater pool project',
]
QUOTE_DETAILS_PLACEHOLDER = 'e.g. pool size (gallons), city, or what the problem is'
QUOTE_SHORT = 'Saltwater Pool'


def quote_county_options(selected=None):
    opts = ['<option value="">Choose your Florida county&hellip;</option>']
    for slug, n, _ in sorted(COUNTIES, key=lambda x: x[1]):
        sel = " selected" if slug == selected else ""
        opts.append(f'<option value="{e(n)} County"{sel}>{e(n)} County</option>')
    return "\n        ".join(opts)


def quote_form(slug=None, name=None, heading="h2"):
    """Quote request form. On a county page, pass slug/name to pre-select that county."""
    if slug:
        fid = f"quote-{slug}"
    else:
        fid = "quote-home"
    services = "\n        ".join(f'<option value="{e(sv)}">{e(sv)}</option>' for sv in QUOTE_SERVICES)
    where = f" in {e(name)} County" if slug else " in your Florida county"
    return f"""<section class="section quote-section" id="quote-request"><div class="wrap">
  <div class="quote-card">
    <div class="quote-head"><p class="kicker">Free &middot; No obligation</p>
    <{heading}>Request Free Local Quotes</{heading}>
    <p>Tell us what you need and we will share your request with local Florida companies offering saltwater pool service, repair, or conversion{where}, so they can send you a quote.</p></div>
    <form class="quote-form" data-quote-to="{CONTACT}" data-quote-kind="{e(QUOTE_SHORT)}" action="mailto:{CONTACT}" method="get">
      <div class="two">
        <label for="{fid}-name">Your name<input type="text" id="{fid}-name" name="name" required autocomplete="name" maxlength="120"></label>
        <label for="{fid}-contact">Email or phone<input type="text" id="{fid}-contact" name="contact" required placeholder="you@email.com or (813) 555-0199" maxlength="160"></label>
      </div>
      <div class="two">
        <label for="{fid}-county">Florida County<select id="{fid}-county" name="county" required>
        {quote_county_options(slug)}
        </select></label>
        <label for="{fid}-service">Service needed<select id="{fid}-service" name="service" required>
        <option value="">Choose a service&hellip;</option>
        {services}
        </select></label>
      </div>
      <label for="{fid}-details">Short project details <span class="muted" style="font-weight:400">(optional)</span><textarea id="{fid}-details" name="details" rows="3" placeholder="{e(QUOTE_DETAILS_PLACEHOLDER)}" maxlength="2000"></textarea></label>
      <p class="small quote-consent">By submitting, you ask us to share your request with local Florida companies serving your county so they can send you a quote. We never sell your information to data brokers. See our <a href="/privacy/">Privacy Policy</a>.</p>
      <button type="submit" class="btn btn-primary quote-submit">Open Pre-Filled Quote Email</button>
      <div class="quote-status" id="{fid}-status" role="status" aria-live="polite" hidden></div>
      <noscript><p class="small quote-noscript">This form needs JavaScript to build your email. You can also email your request directly to {CONTACT_LINK}.</p></noscript>
      <p class="small muted quote-fallback">Prefer to write it yourself? Send your request directly to {CONTACT_LINK}.</p>
    </form>
  </div>
</div></section>"""


def build_thanks():
    body = f"""<section class="page-hero"><div class="wrap">
<p class="kicker">Quote request</p>
<h1>Quote Request Received &mdash; Thanks!</h1>
<p class="lead">We received your request and will match it with local pros serving your Florida county.</p>
<p><a class="btn btn-primary" href="/">Back to {SITE_NAME}</a></p>
<p class="small muted">Questions? Email {CONTACT_LINK}.</p>
</div></section>"""
    page = layout("thanks/", "Quote Request Received", f"Thank you for your quote request to {SITE_NAME}.", body)
    return page.replace('<meta name="viewport" content="width=device-width, initial-scale=1">',
                        '<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="robots" content="noindex">', 1)


def guide_cards():
    blurbs = {
        "ph-drift": "Why salt systems push pH up, how Florida's hard fill water adds to it, and how to add muriatic acid safely.",
        "stabilizer-cya": "Florida UV burns off chlorine fast. Learn why stabilizer matters in salt pools and how rain dilutes it.",
        "hurricane-prep": "What to do with your salt system before a storm, and how to test and rebalance salt after flooding rain.",
        "salt-cell-cleaning": "How to tell when a scaled cell just needs cleaning, and the signs a cell is worn out and needs replacing.",
    }
    return "\n".join(
        f'<a class="card guide-card" href="/guides/#{gid}"><h3>{e(t)}</h3><p>{e(blurbs[gid])}</p><span class="more">Read guide &rarr;</span></a>'
        for gid, t in GUIDES)


def list_cta():
    subject = "mailto:hello@floridasaltwaterpools.com?subject=Free%20Listing%20Request"
    featured = "mailto:hello@floridasaltwaterpools.com?subject=Featured%20Sponsor%20Inquiry"
    return f"""<section class="section" id="list-your-business"><div class="wrap">
  <div class="callout">
    <div><h2>Pool pros: list your business free</h2>
    <p>Basic listings are free for Florida pool service, repair, and conversion companies. Email your business name, website, city, county, and saltwater services. Featured sponsor placements may be offered later and will always be clearly labeled <strong>Sponsored</strong> or <strong>Paid Placement</strong>.</p></div>
    <div class="callout-actions"><a class="btn btn-sun" href="{subject}">Request a free listing</a><a class="btn btn-light" href="{featured}">Ask about featured spots</a></div>
  </div>
</div></section>"""


def build_index(listings, groups):
    total = len(listings)
    covered = sum(1 for s, _, _ in COUNTIES if groups.get(s))
    body = f"""<section class="hero"><div class="wrap hero-inner">
  <div>
    <p class="kicker kicker-light">Florida's saltwater pool directory &amp; tools</p>
    <h1>Find saltwater pool pros, size your salt cell, and get your salt right.</h1>
    <p class="lead">Free calculators and plain-English Florida guides for saltwater pool owners, plus a county-by-county directory of local saltwater pool service and conversion companies.</p>
    <div class="quick-jumps">
      <a class="btn btn-sun" href="#salt-calculator">Salt Calculator</a>
      <a class="btn btn-light" href="#cell-finder">Salt Cell Finder</a>
      <a class="btn btn-light" href="#conversion-estimator">Conversion Estimator</a>
      <a class="btn btn-light" href="/guides/">Florida Guides</a>
      <a class="btn btn-light" href="#quote-request">Request Free Local Quotes</a>
    </div>
  </div>
  <form class="county-jump" id="county-jump">
    <label for="county-select"><strong>Jump to your county</strong></label>
    <select id="county-select" required>
      <option value="">Choose a Florida county&hellip;</option>
      {county_options()}
    </select>
    <button class="btn btn-primary" type="submit">Go</button>
    <p class="small">{total} verified listings across {covered} counties &middot; <a href="#counties">browse all 67</a></p>
  </form>
</div></section>

{SALT_CALC}
{CELL_FINDER}
{CONVERSION}

<section class="section section-alt" id="guides"><div class="wrap">
  <p class="kicker">Florida Saltwater Pool Guides</p>
  <h2>Saltwater care, Florida style</h2>
  <div class="grid grid-4">{guide_cards()}</div>
  <p><a class="btn btn-outline" href="/guides/">See all Florida saltwater pool guides</a></p>
</div></section>

<section class="section" id="counties"><div class="wrap">
  <p class="kicker">Provider Directory</p>
  <h2>Saltwater pool service &amp; conversion companies by county</h2>
  <p>Browse all 67 Florida counties. Every county page links to the official Florida DBPR license search so you can verify a pool contractor before hiring.</p>
  <label class="small" for="county-filter">Filter counties</label>
  <input type="search" id="county-filter" class="search" placeholder="Type a county name, e.g. Hillsborough" autocomplete="off">
  <div class="county-grid" id="county-grid">
  {county_grid(groups)}
  </div>
  <p class="empty" id="county-empty" hidden>No county matches that name.</p>
</div></section>

{quote_form()}

{list_cta()}
"""
    return layout("", "Florida Saltwater Pools | Salt Calculator, Salt Cell Finder & County Directory",
                  "Florida saltwater pool directory with a pool salt calculator, salt cell replacement and sizing finder, saltwater conversion cost estimator, Florida guides, and saltwater pool companies in all 67 counties.", body)


def build_counties_hub(groups):
    body = hero("Provider Directory", "Saltwater Pool Companies by Florida County",
                "All 67 Florida counties have a page. Counties without listings yet show a free listing callout.")
    body += f"""<section class="section"><div class="wrap">
  <label class="small" for="county-filter">Filter counties</label>
  <input type="search" id="county-filter" class="search" placeholder="Type a county name" autocomplete="off">
  <div class="county-grid" id="county-grid">
  {county_grid(groups)}
  </div>
  <p class="empty" id="county-empty" hidden>No county matches that name.</p>
</div></section>
{list_cta()}"""
    return layout("counties/", "Saltwater Pool Companies by County", "Browse saltwater pool service and conversion companies in all 67 Florida counties.", body)


def build_county_page(slug, name, region, items):
    n = len(items)
    body = hero(f"{name} County · {region} Florida", f"{name} County Saltwater Pool Services",
                e(f"Saltwater pool service, salt cell repair, and chlorine-to-salt conversion companies serving {name} County, Florida."))
    if n:
        cards = "\n".join(listing_card(i, slug) for i in items)
        listing_block = f"""<label class="small" for="listing-filter">Search {e(name)} County listings</label>
  <input type="search" id="listing-filter" class="search" placeholder="Search by name, city, or service" autocomplete="off">
  <div class="grid grid-3 listings" id="listing-grid">
  {cards}
  </div>
  <p class="empty" id="listing-empty" hidden>No listings match. Try a different search.</p>"""
    else:
        subj = f"Free%20Listing%20Request%20-%20{name.replace(' ', '%20').replace('.', '')}%20County"
        listing_block = f"""<div class="callout callout-empty">
    <div><h3>List Your Business Free</h3><p>We don't have verified saltwater pool listings in {e(name)} County yet. If you service, repair, or convert saltwater pools here, email {CONTACT_LINK} with your business name, website, city, and services to be added for free.</p></div>
    <a class="btn btn-sun" href="mailto:{CONTACT}?subject={subj}">List Your Business Free</a>
  </div>"""
    nearby = ""
    same = [(s, nm) for s, nm, r in COUNTIES if r == region and s != slug]
    if same:
        nearby = '<p class="nearby">Other counties in ' + e(region) + ' Florida: ' + " · ".join(
            f'<a href="/counties/{s}/">{e(nm)}</a>' for s, nm in sorted(same, key=lambda x: x[1])) + "</p>"
    body += f"""<section class="section"><div class="wrap">
  {dbpr_note(name)}
  <h2>{n} saltwater pool listing{'s' if n != 1 else ''} in {e(name)} County</h2>
  {listing_block}
  <p class="small muted">Listings summarize what each company states on its own website as of {UPDATED}. We do not verify licenses, insurance, or reviews. Check the DBPR license search above before hiring.</p>
  {nearby}
  <p><a href="/counties/">&larr; All 67 counties</a> · <a href="/#salt-calculator">Salt calculator</a> · <a href="/#cell-finder">Salt cell finder</a> · <a href="/guides/">Florida guides</a></p>
</div></section>
{quote_form(slug, name, "h2")}
{list_cta()}"""
    return layout(f"counties/{slug}/", f"{name} County Saltwater Pool Service & Conversion Companies",
                  f"Saltwater pool service, salt cell repair, and salt conversion companies in {name} County, Florida, with a link to verify Florida DBPR pool contractor licenses.", body)


GUIDE_BODY = """
<article class="guide" id="ph-drift">
<h2>pH Drift &amp; Muriatic Acid in Saltwater Pools</h2>
<p>Salt chlorine generators make chlorine by running an electric current through salty water. That process also tends to push pH upward over time, so many salt pool owners find themselves adding acid more often than they did with a chlorine pool. Florida adds to the effect: much of the state's tap and well water is hard and alkaline, and topping off after evaporation or splash-out brings more of it in.</p>
<h3>What usually helps</h3>
<ul>
  <li>Test pH at least weekly in summer. Many pool pros aim for roughly 7.4&ndash;7.6.</li>
  <li>Keep total alkalinity in a moderate range. Very high alkalinity makes pH climb faster.</li>
  <li>Use muriatic acid (or dry acid) to lower pH, following the product label and your salt system's manual for target ranges.</li>
</ul>
<h3>Acid safety basics</h3>
<ul>
  <li>Wear eye protection and gloves, and work in a ventilated area.</li>
  <li>Always add acid to water, never water to acid.</li>
  <li>Never mix acid with chlorine products. Store acid away from chlorine and other pool chemicals.</li>
  <li>Pour slowly near a return jet with the pump running, then retest after the water circulates.</li>
</ul>
</article>

<article class="guide" id="stabilizer-cya">
<h2>CYA / Stabilizer in the Florida Sun</h2>
<p>Cyanuric acid (CYA, or stabilizer) shields chlorine from ultraviolet light. Florida's intense, year-round sun destroys unstabilized chlorine quickly, so stabilizer matters even more here. Salt systems make chlorine continuously, but without enough CYA much of it can burn off during the day.</p>
<ul>
  <li>Many salt system manufacturers and pool professionals suggest a higher CYA range for salt pools than for traditional chlorine pools. Check your system's manual for its recommended range.</li>
  <li>Too little CYA means chlorine disappears fast; too much can make chlorine less effective and usually requires partial draining to dilute.</li>
  <li>Heavy Florida rain, tropical storms, and partial drain-downs dilute CYA along with salt, so retest both after major weather.</li>
  <li>Stabilizer dissolves slowly. Follow label directions, keep the pump running, and retest after several days.</li>
</ul>
</article>

<article class="guide" id="hurricane-prep">
<h2>Hurricane Prep &amp; Post-Storm Recovery</h2>
<p>Florida's hurricane season runs June through November. Salt pools need a little extra planning before and after a storm.</p>
<h3>Before the storm</h3>
<ul>
  <li>Follow official guidance from <a href="https://www.floridadisaster.org/" target="_blank" rel="noopener noreferrer">FloridaDisaster.org</a> and your county emergency management office first. Pool prep comes after people and property are safe.</li>
  <li>Balance the water ahead of time, since debris and runoff add contaminants.</li>
  <li>Turn off power to pool equipment at the breaker before the storm if flooding is possible. Never handle electrical equipment while standing in water.</li>
  <li>Secure or store loose items, and photograph equipment for insurance records.</li>
  <li>Most experts advise against draining a pool before a storm, because an empty pool can shift or pop out of the ground when the water table rises.</li>
</ul>
<h3>After the storm</h3>
<ul>
  <li>Have a licensed electrician or pool pro check equipment that was flooded before turning it back on.</li>
  <li>Remove debris, clean the filter, and test salt, CYA, pH, alkalinity, and chlorine. Flooding rain dilutes salt and stabilizer.</li>
  <li>Use the <a href="/#salt-calculator">Pool Salt Addition Calculator</a> to work out how much salt to add back, then retest after about 24 hours.</li>
  <li>Inspect the salt cell for debris or scale before running the system.</li>
</ul>
</article>

<article class="guide" id="salt-cell-cleaning">
<h2>When to Acid-Clean vs. Replace a Salt Cell</h2>
<p>Salt cells build up white calcium scale, especially with Florida's hard water and warm temperatures. Scale reduces chlorine output, but a scaled cell is not necessarily a dead cell.</p>
<h3>Signs the cell may just need cleaning</h3>
<ul>
  <li>Visible white, crusty buildup on the cell plates.</li>
  <li>A "check cell" or low-output warning that clears after cleaning.</li>
  <li>The cell is still within its expected service life.</li>
</ul>
<p>Many cells are self-cleaning (reverse polarity), but Florida pools often still need periodic inspection. If cleaning is needed, follow the manufacturer's instructions. Some makers discourage frequent acid soaking because it can shorten plate life.</p>
<h3>Signs the cell may need replacing</h3>
<ul>
  <li>Chlorine output stays low even after cleaning and with correct salt, temperature, and flow.</li>
  <li>Worn, flaking, or damaged plates.</li>
  <li>The system reports end of cell life, or the cell is several years old and struggling through Florida's long swim season.</li>
</ul>
<p>Use the <a href="/#cell-finder">Salt Cell Replacement &amp; Sizing Finder</a> to see which cell size fits your pool, and consider upsizing for Florida's year-round use. A local pro from the <a href="/counties/">county directory</a> can test the cell for you.</p>
</article>
"""


def build_guides():
    toc = " · ".join(f'<a href="#{gid}">{e(t)}</a>' for gid, t in GUIDES)
    body = hero("Florida Saltwater Pool Guides", "Florida Saltwater Pool Guides",
                "Plain-English guides for Florida saltwater pool owners: pH drift, stabilizer, hurricane recovery, and salt cell care.")
    body += f"""<section class="section"><div class="wrap prose">
<p class="toc">{toc}</p>
<div class="note">These guides are general information, not professional advice. Always follow your equipment manufacturer's instructions and chemical labels.</div>
{GUIDE_BODY}
</div></section>"""
    return layout("guides/", "Florida Saltwater Pool Guides",
                  "Florida saltwater pool guides: pH drift and muriatic acid, CYA stabilizer in the Florida sun, hurricane prep and post-storm recovery, and when to acid-clean vs. replace a salt cell.", body)


def legal_hero(kicker, title, lead, updated=None):
    return f"""<section class="page-hero"><div class="wrap">
<p class="kicker">{e(kicker)}</p>
<h1>{e(title)}</h1>
<p class="lead">{lead}</p>
<p class="verified">Effective / Last updated: {updated or UPDATED}</p>
</div></section>"""


def build_privacy():
    body = legal_hero("Your privacy", "Privacy Policy", "What information Florida Saltwater Pools may receive and how we use it.", updated="December 25, 2026")
    body += f"""<section class="section"><div class="wrap prose">
<h2>About this website</h2>
<p>Florida Saltwater Pools (<a href="{BASE_URL}">floridasaltwaterpools.com</a>) is a static informational website. It has <strong>no user accounts, no logins, and no payment processing</strong>. The calculators run entirely in your browser; the numbers you enter are not sent to us. You can browse every page without signing up or giving us personal information.</p>

<h2>Information we may collect</h2>
<ul>
  <li><strong>Emails you send us.</strong> If you email {CONTACT_LINK}, we receive your email address, anything you write, and any listing details you include (such as a business name, website, location, and services). We use this only to respond and to verify, update, correct, or remove listings.</li>
  <li><strong>Basic technical logs.</strong> Our hosting provider, GitHub Pages, may automatically record basic technical information such as IP addresses, browser type, and pages requested, for security and operations, under GitHub's own privacy practices.</li>
  <li><strong>Quote requests you submit.</strong> If you use the <strong>Request Free Local Quotes</strong> form on our homepage or a county page, the quote form runs locally in your browser and opens a pre-filled email in your own email app, addressed to {CONTACT_LINK}. No third-party form processor receives your data. Nothing reaches us unless you choose to send that email; if you do, we receive the name, email address or phone number, Florida county, service needed, and any project details you entered (plus your email address, which your email app includes as the sender).</li>
  <li><strong>No analytics.</strong> We do not currently use analytics trackers.</li>
</ul>

<h2>How we use quote requests</h2>
<p>We use quote request information only to connect you with local Florida service providers serving your county so they can send you a quote, and to respond to you about your request. We may share the details you submitted with local companies serving your county for that purpose. We <strong>never sell</strong> your information to data brokers. You can email {CONTACT_LINK} anytime to ask us to delete your request, and we will delete it.</p>

<h2>No sale of personal data (Florida Digital Bill of Rights)</h2>
<p>We do <strong>not sell</strong> personal data, and we do <strong>not sell sensitive personal data</strong>, as those terms are used in the Florida Digital Bill of Rights, including Florida Statutes &sect; 501.715. If we add privacy-friendly analytics or advertising in the future, we will update this page to describe them.</p>

<h2>External links</h2>
<p>This directory links to third-party websites, including pool companies, manufacturers, retailers, and the Florida DBPR. Those sites have their own privacy policies, and we are not responsible for their practices.</p>

<h2>Audience &amp; children's privacy</h2>
<p>This site is intended for adults (18 and older), such as homeowners and pool professionals. We do not knowingly collect personal information from children under 13 (COPPA). If you believe a child under 13 has sent us personal information, email {CONTACT_LINK} and we will delete it.</p>

<h2>Corrections and deletion</h2>
<p>You can ask us to correct or delete information you sent us (including a quote request), or to correct or remove a listing, at any time by emailing {CONTACT_LINK}.</p>

<h2>Changes to this policy</h2>
<p>If we change how the site handles information, we will update this page and the date above.</p>

<h2>Contact</h2>
<p>Privacy questions: {CONTACT_LINK}. See also our <a href="/terms/">Terms of Use &amp; Disclaimer</a> and <a href="/disclosure/">Affiliate &amp; Sponsorship Disclosure</a>.</p>
</div></section>"""
    return layout("privacy/", "Privacy Policy", "Privacy Policy for Florida Saltwater Pools: a static site with no accounts or payments, no sale of personal data under Fla. Stat. 501.715, and contact details.", body)


def build_terms():
    body = legal_hero("Please read", "Terms of Use & Directory Disclaimer", "By using Florida Saltwater Pools, you agree to these terms.")
    body += f"""<section class="section"><div class="wrap prose">
<h2>Independent informational directory (no affiliation)</h2>
<p>Florida Saltwater Pools is an independent informational directory. It is <strong>not</strong> affiliated with, endorsed by, or sponsored by Hayward, Pentair, Jandy, CircuPool, or the Florida Department of Business and Professional Regulation (DBPR). Brand and agency names appear only to help pool owners identify equipment and official resources. All trademarks belong to their respective owners.</p>

<h2>Informational only</h2>
<p>Calculators, estimators, cell recommendations, cost ranges, and guides are <strong>general informational content only</strong>. They are not professional, engineering, electrical, chemical-handling, or legal advice. Pool equipment, chemistry, and electrical work can be dangerous. Follow manufacturer instructions and product labels, and consult a licensed pool contractor or electrician when appropriate.</p>

<h2>No endorsement or license guarantee</h2>
<p>Listings are compiled from public information on each company's own website. We do <strong>not</strong> endorse any listed company, and we do <strong>not</strong> guarantee that any company is licensed, insured, or qualified. Being listed does not mean a company holds a Florida license. Verify licenses yourself on the <a href="{DBPR}" target="_blank" rel="noopener noreferrer">official Florida DBPR license search</a>, and check references and insurance before hiring.</p>

<h2>Prices and third-party details ("AS IS")</h2>
<p>Price ranges, cell ratings, and company details are estimates or summaries as of their review date, may change without notice, and are provided <strong>"AS IS"</strong>. Confirm current details directly with the manufacturer, retailer, or contractor.</p>

<h2>Copyright / DMCA &amp; listing takedown</h2>
<ul>
  <li>Businesses that submit a listing confirm they are authorized to represent that business and permit us to display the submitted business information.</li>
  <li><strong>Listing corrections or removal:</strong> any business or trademark holder may email {CONTACT_LINK} at any time to claim, correct, or request prompt removal of a listing.</li>
  <li><strong>Copyright complaints:</strong> if you believe content on this site infringes your copyright, email {CONTACT_LINK} with the URL of the material, a description of the copyrighted work, your contact information, a statement that you have a good-faith belief the use is not authorized, a statement that the information in your notice is accurate, and your physical or electronic signature. We will review and respond promptly, including removing material where appropriate.</li>
  <li>We reserve the right to edit, decline, or remove any listing at our discretion.</li>
</ul>

<h2>External links</h2>
<p>Links to third-party websites are provided for convenience. We do not control and are not responsible for their content, availability, or practices.</p>

<h2>No warranties &amp; limitation of liability</h2>
<p>This website and its content are provided <strong>"AS IS"</strong> and "as available," without warranties of any kind, express or implied, including accuracy, completeness, or fitness for a particular purpose. To the fullest extent permitted by Florida law, Florida Saltwater Pools and its operators are not liable for any direct, indirect, incidental, special, or consequential loss or damage arising from your use of this site, reliance on its content, or dealings with any listed company or linked website.</p>

<h2>Indemnification</h2>
<p>You agree to indemnify and hold harmless Florida Saltwater Pools and its operators from any claims, losses, liabilities, and expenses (including reasonable attorneys' fees) arising out of your use of this site, your violation of these terms, or any listing information you submit, to the extent permitted by law.</p>

<h2>Governing law &amp; venue</h2>
<p>These terms are governed by the laws of the State of Florida, without regard to conflict-of-law rules. Any dispute arising out of or relating to this site or these terms shall be brought exclusively in the state or federal courts located in Hillsborough County, Florida, and you consent to the jurisdiction of those courts.</p>

<h2>Changes to these terms</h2>
<p>We may update these terms from time to time. Changes take effect when posted on this page.</p>

<h2>Contact</h2>
<p>Questions: {CONTACT_LINK}. See also our <a href="/privacy/">Privacy Policy</a> and <a href="/disclosure/">Affiliate &amp; Sponsorship Disclosure</a>.</p>
</div></section>"""
    return layout("terms/", "Terms of Use & Disclaimer", "Terms of Use and Directory Disclaimer for Florida Saltwater Pools: informational only, no endorsement or license guarantee, DMCA takedown, Florida law and Hillsborough County venue.", body)


def build_disclosure():
    body = legal_hero("Transparency", "Affiliate & Sponsorship Disclosure", "How Florida Saltwater Pools may be supported, explained in plain English.")
    body += f"""<section class="section"><div class="wrap prose">
<div class="note"><strong>As of {UPDATED}:</strong> <strong>As an Amazon Associate I earn from qualifying purchases.</strong> Outbound Amazon equipment links in our Salt Cell Finder and Pool Salt Calculator carry our affiliate tag and are marked clearly nearby. No paid or sponsored local directory placements are currently active.</div>

<h2>Free for pool owners and businesses</h2>
<p>The directory and tools are free for Florida pool owners, and basic listings are free for pool service, repair, and conversion companies.</p>

<h2>Affiliate links</h2>
<p>To help keep the site free, outbound product links—such as replacement salt cell links in the Salt Cell Finder and test kit links in the Pool Salt Calculator—are affiliate links (including through the Amazon Services LLC Associates Program). <strong>As an Amazon Associate I earn from qualifying purchases.</strong> If you buy through an affiliate link, we may earn a small commission at no extra cost to you. In line with the U.S. Federal Trade Commission (FTC) Endorsement Guides, affiliate links carry a clear nearby disclosure and use <code>rel="sponsored"</code>. Buying is always your choice, and you can go directly to any retailer instead.</p>

<h2>Sponsored and featured placements</h2>
<p>We may offer paid placements to pool companies in the future. Our labeling policy:</p>
<ul>
  <li>Every paid listing will be clearly labeled <strong>"Sponsored"</strong> or <strong>"Paid Placement"</strong> on the listing itself, not only described as "Featured."</li>
  <li>Paid placement only means a company paid for visibility. It <strong>never</strong> means the company is licensed, insured, vetted, or endorsed by us.</li>
  <li>Payment will not change calculator results, cell recommendations, or guide content.</li>
</ul>

<h2>Our approach</h2>
<p>We aim to list companies and recommend equipment sizes because they are useful to Florida saltwater pool owners, not because of any payment. If this changes, we will update this page.</p>

<h2>Contact</h2>
<p>Questions: {CONTACT_LINK}. See also our <a href="/privacy/">Privacy Policy</a> and <a href="/terms/">Terms of Use &amp; Disclaimer</a>.</p>
</div></section>"""
    return layout("disclosure/", "Affiliate & Sponsorship Disclosure", "Affiliate and Sponsorship Disclosure for Florida Saltwater Pools: FTC affiliate disclosure and Sponsored / Paid Placement labeling policy.", body)


def build_404():
    body = """<section class="section"><div class="wrap prose"><h1>Page not found</h1><p>That page doesn't exist. Try the <a href="/">homepage</a> or browse <a href="/counties/">all 67 counties</a>.</p></div></section>"""
    return layout("404", "Page not found", "Page not found.", body)


CSS = r""":root{--navy:#073b4c;--navy-2:#0b5563;--teal:#0b7f9e;--teal-d:#08627b;--aqua:#e6f7fb;--sun:#ffc857;--sun-d:#f0b429;--bg:#f4fafc;--ink:#16303b;--muted:#566b75;--line:#d6e6ec;--card:#fff;--radius:16px;--shadow:0 1px 2px rgba(7,59,76,.06),0 8px 24px rgba(7,59,76,.07)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.6;font-size:16px}
h1,h2,h3{color:var(--navy);line-height:1.2;margin:0 0 .5em;letter-spacing:-.01em}
h1{font-size:clamp(1.9rem,4.6vw,3rem)}h2{font-size:clamp(1.4rem,3vw,1.9rem)}h3{font-size:1.15rem}
a{color:var(--teal-d)}a:hover{color:var(--navy)}
.wrap{max-width:1140px;margin:0 auto;padding:0 18px}
.skip{position:absolute;left:-999px;top:0;background:#fff;padding:8px 12px;z-index:10}.skip:focus{left:8px}
.site-header{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
.header-inner{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-top:10px;padding-bottom:10px}
.brand{display:flex;align-items:center;gap:9px;font-weight:800;color:var(--navy);text-decoration:none;font-size:1.12rem}
.logo{width:34px;height:34px;flex:none}
.nav{display:flex;gap:4px 14px;flex-wrap:wrap}
.nav a{color:var(--navy-2);text-decoration:none;font-weight:600;font-size:.94rem;padding:4px 2px;border-bottom:2px solid transparent}
.nav a:hover,.nav a[aria-current=page]{border-bottom-color:var(--teal);color:var(--navy)}
.hero{background:linear-gradient(150deg,#07506a 0%,#0b7f9e 55%,#19a7b8 100%);color:#eafaff;padding:48px 0 44px}
.hero h1{color:#fff}.hero .lead{color:#dff6fb}
.hero-inner{display:grid;gap:28px;grid-template-columns:1fr}
@media(min-width:900px){.hero-inner{grid-template-columns:1.6fr 1fr;align-items:center}}
.kicker{text-transform:uppercase;letter-spacing:.08em;font-size:.78rem;font-weight:800;color:var(--teal-d);margin:0 0 8px}
.kicker-light{color:#bff3ff}
.lead{font-size:1.12rem;max-width:60ch}
.quick-jumps{display:flex;gap:10px;flex-wrap:wrap;margin-top:20px}
.county-jump{background:#fff;color:var(--ink);border-radius:var(--radius);padding:20px 22px;box-shadow:var(--shadow);display:grid;gap:10px}
.county-jump label{color:var(--navy)}
.county-jump a{color:var(--teal-d)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:10px 16px;border-radius:11px;font-weight:700;text-decoration:none;border:2px solid transparent;font-size:.95rem;cursor:pointer;font-family:inherit;min-height:44px}
.btn-sm{padding:7px 12px;font-size:.88rem;min-height:38px}
.btn-primary{background:var(--teal);color:#fff}.btn-primary:hover{background:var(--teal-d);color:#fff}
.btn-outline{border-color:var(--teal);color:var(--teal-d);background:#fff}.btn-outline:hover{background:var(--aqua)}
.btn-sun{background:var(--sun);color:#3b2a00}.btn-sun:hover{background:var(--sun-d);color:#3b2a00}
.btn-light{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.6);color:#fff}.btn-light:hover{background:#fff;color:var(--navy)}
.section{padding:42px 0}.section-alt{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.section[id],section[id]{scroll-margin-top:76px}
.page-hero{background:linear-gradient(160deg,#e6f7fb,#f4fafc);padding:36px 0 28px;border-bottom:1px solid var(--line)}
.verified{display:inline-block;margin:6px 0 0;font-size:.85rem;color:var(--navy);background:#fff;border:1px solid var(--line);border-radius:999px;padding:2px 10px}
.tool{background:#fff;border:1px solid var(--line);border-radius:20px;padding:24px;box-shadow:var(--shadow)}
.section-alt .tool{background:var(--bg)}
.tool-head p:last-child{color:var(--muted);max-width:70ch}
.tool-grid{display:grid;gap:20px;grid-template-columns:1fr;margin-top:10px}
@media(min-width:820px){.tool-grid{grid-template-columns:1fr 1fr}}
.fields{display:grid;gap:14px;align-content:start}
label{display:grid;gap:5px;font-weight:600;color:var(--navy);font-size:.95rem}
input[type=number],select,input[type=search]{font:inherit;font-weight:400;padding:11px 13px;border:1.5px solid #bcd3dc;border-radius:10px;background:#fff;color:var(--ink);width:100%;min-height:44px}
input:focus,select:focus{outline:3px solid rgba(11,127,158,.25);border-color:var(--teal)}
.two{display:grid;gap:12px;grid-template-columns:1fr 1fr}
.radios{border:1.5px solid var(--line);border-radius:10px;padding:8px 12px 10px;margin:0;display:grid;gap:6px}
.radios legend{font-weight:700;color:var(--navy);font-size:.92rem;padding:0 4px}
.radios label{display:flex;align-items:center;gap:8px;font-weight:500;color:var(--ink)}
.radios.two{grid-template-columns:1fr}
fieldset.two{grid-template-columns:1fr}
.volume-helper{background:var(--aqua);border-radius:10px;padding:8px 12px}
.volume-helper summary{cursor:pointer;font-weight:600;color:var(--teal-d)}
.helper-grid{display:grid;gap:10px;grid-template-columns:repeat(3,1fr);margin-top:10px}
.linklike{background:none;border:0;color:var(--teal-d);font:inherit;font-weight:700;text-decoration:underline;cursor:pointer;padding:0}
.result{background:linear-gradient(160deg,#f2fbfd,#e6f7fb);border:1px solid #c4e6ef;border-radius:14px;padding:18px 20px}
.result h3{margin-bottom:.4em}
.big{font-size:clamp(1.8rem,4vw,2.4rem);font-weight:800;color:var(--teal-d);line-height:1.1;margin:.1em 0}
.result-row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:8px 0 12px}
.result-box{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.result-box small{display:block;margin-top:4px;color:var(--muted)}
.result-box span{display:block;font-size:.8rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:700}
.reminder{background:#fff8e6;border:1px solid #f3d58a;border-radius:10px;padding:10px 12px;font-size:.92rem;margin-top:10px}
.breakdown{width:100%;border-collapse:collapse;font-size:.95rem;background:#fff;border-radius:10px;overflow:hidden}
.breakdown th,.breakdown td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left}
.breakdown td:last-child,.breakdown th:last-child{text-align:right;white-space:nowrap}
.breakdown tfoot td{font-weight:800;color:var(--navy)}
.links-row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.grid{display:grid;gap:18px;grid-template-columns:1fr}
@media(min-width:640px){.grid-3,.grid-4{grid-template-columns:repeat(2,1fr)}}
@media(min-width:960px){.grid-3{grid-template-columns:repeat(3,1fr)}.grid-4{grid-template-columns:repeat(4,1fr)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px;box-shadow:var(--shadow);display:flex;flex-direction:column}
.card h3{margin-bottom:.3em}.card p{margin:.35em 0}
.card-top{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
.badge{display:inline-block;font-size:.75rem;font-weight:700;padding:2px 9px;border-radius:999px;background:var(--aqua);color:var(--teal-d)}
.badge-muted{background:#eef1f3;color:#5b6b76}
.meta{color:var(--muted);font-size:.9rem}.meta a{color:var(--muted)}
.chips{list-style:none;display:flex;gap:6px;flex-wrap:wrap;padding:0;margin:6px 0 0}
.chips li{font-size:.76rem;background:#f1f8fa;border:1px solid var(--line);border-radius:6px;padding:1px 7px;color:#3f5560}
.card-actions{margin-top:auto;padding-top:12px;display:flex;gap:8px;flex-wrap:wrap}
.guide-card{text-decoration:none;color:var(--ink);border-top:4px solid var(--teal)}
.guide-card:hover{border-color:var(--sun-d)}
.guide-card p{color:var(--muted);font-size:.93rem}
.more{margin-top:auto;font-weight:700;color:var(--teal-d)}
.county-grid{display:grid;gap:10px;grid-template-columns:repeat(2,1fr);margin-top:12px}
@media(min-width:640px){.county-grid{grid-template-columns:repeat(3,1fr)}}
@media(min-width:960px){.county-grid{grid-template-columns:repeat(5,1fr)}}
.county-card{display:flex;flex-direction:column;background:#fff;border:1px dashed #bcd3dc;border-radius:12px;padding:10px 12px;text-decoration:none;color:var(--ink)}
.county-card.has{border:1.5px solid var(--teal);background:#f2fbfd}
.county-card:hover{box-shadow:var(--shadow)}
.county-name{font-weight:700;color:var(--navy)}
.county-count{font-size:.8rem;color:var(--muted)}
.search{max-width:420px;margin:4px 0 10px}
.note{background:#eef6fb;border:1px solid #c5dcec;border-radius:12px;padding:12px 16px;margin:0 0 18px}
.note-license{background:#fff8e6;border-color:#f3d58a}
.callout{display:flex;gap:18px;align-items:center;justify-content:space-between;flex-wrap:wrap;background:var(--navy);color:#fff;border-radius:var(--radius);padding:24px 26px}
.callout h2,.callout h3{color:#fff;margin-bottom:.2em}.callout p{margin:0;color:#d6ecf3}
.callout a:not(.btn){color:#bff3ff}
.callout-actions{display:flex;gap:10px;flex-wrap:wrap}
.callout .btn-light{border-color:rgba(255,255,255,.6)}
.callout-empty{margin:8px 0 18px}
.empty{padding:20px;text-align:center;color:var(--muted)}
.nearby{font-size:.93rem}
.prose{max-width:900px}.prose ul,.prose ol{padding-left:1.3em}.prose li{margin:.3em 0}
.guide{padding:18px 0;border-bottom:1px solid var(--line);scroll-margin-top:80px}
.guide:last-child{border-bottom:0}
.toc{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 14px}
.small{font-size:.88rem}.muted{color:var(--muted)}
.site-footer{background:var(--navy);color:#d6ecf3;padding:30px 0;margin-top:20px;font-size:.92rem}
.site-footer a{color:#ffe08a}.footer-brand{font-weight:800;color:#fff;font-size:1.05rem;margin:0 0 6px}
.footer-legal{margin-top:4px}
.sister-footer{margin:6px 0}
.sister-footer a{font-weight:700}
[hidden]{display:none!important}
.quote-card{background:#fff;border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);padding:24px 22px;display:grid;gap:18px}
@media(min-width:900px){.quote-card{grid-template-columns:1fr 1.5fr;padding:30px 32px}}
.quote-form{display:grid;gap:14px}
.quote-form input[type=text],.quote-form textarea{font:inherit;font-weight:400;padding:11px 13px;border:1.5px solid #b9cbc9;border-radius:10px;background:#fff;color:var(--ink);width:100%;min-height:44px}
.quote-form textarea{resize:vertical;min-height:90px}
.quote-form .two{display:grid;gap:12px;grid-template-columns:1fr}
@media(min-width:640px){.quote-form .two{grid-template-columns:1fr 1fr}}
.quote-consent{margin:0;color:var(--muted)}
.quote-submit{justify-self:start}
.quote-fallback{margin:0}
.quote-noscript{margin:0}
.quote-status{background:var(--aqua);border:1.5px solid var(--teal);border-radius:12px;padding:14px 16px;color:var(--ink)}
.quote-status[hidden]{display:none}
.quote-status p{margin:0 0 10px}
.quote-status-actions{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.quote-status .quote-copy-done{font-weight:600;color:var(--teal-d)}
.quote-status textarea.quote-copy-fallback{width:100%;margin-top:10px;font:inherit;font-size:.9rem;padding:8px 10px;border:1px solid var(--line);border-radius:8px}

"""

JS = r"""(function(){
  "use strict";
  function $(id){return document.getElementById(id);}
  function num(id){var el=$(id); if(!el) return NaN; var v=parseFloat(el.value); return isFinite(v)?v:NaN;}
  function fmt(n,d){return n.toLocaleString("en-US",{maximumFractionDigits:d===undefined?0:d,minimumFractionDigits:d===undefined?0:d});}
  function money(n){return "$"+fmt(Math.round(n/10)*10);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}

  // County jump
  var jump=$("county-jump");
  if(jump){jump.addEventListener("submit",function(ev){ev.preventDefault();var v=$("county-select").value; if(v){window.location.href=v;}});}

  // County filter
  var cf=$("county-filter"), grid=$("county-grid");
  if(cf&&grid){cf.addEventListener("input",function(){
    var q=cf.value.trim().toLowerCase(), shown=0;
    grid.querySelectorAll(".county-card").forEach(function(c){var ok=!q||c.getAttribute("data-county").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("county-empty").hidden=shown>0;
  });}

  // Listing filter
  var lf=$("listing-filter"), lg=$("listing-grid");
  if(lf&&lg){lf.addEventListener("input",function(){
    var q=lf.value.trim().toLowerCase(), shown=0;
    lg.querySelectorAll(".listing").forEach(function(c){var ok=!q||c.getAttribute("data-search").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("listing-empty").hidden=shown>0;
  });}

  // Volume helper
  var apply=$("v-apply");
  function volume(){var l=num("v-length"),w=num("v-width"),d=num("v-depth"); if(!(l>0&&w>0&&d>0)) return NaN; return l*w*d*7.5;}
  ["v-length","v-width","v-depth"].forEach(function(id){var el=$(id); if(el) el.addEventListener("input",function(){var v=volume(); $("v-result").textContent=isFinite(v)?"Estimated volume: "+fmt(v)+" gallons":"";});});
  if(apply){apply.addEventListener("click",function(){var v=volume(); if(isFinite(v)){$("salt-gallons").value=Math.round(v); $("v-result").textContent="Estimated volume: "+fmt(v)+" gallons (copied to pool volume).";}else{$("v-result").textContent="Enter length, width, and average depth first.";}});}

  // Salt calculator
  var sf=$("salt-form");
  if(sf){sf.addEventListener("submit",function(ev){
    ev.preventDefault();
    var out=$("salt-result"), g=num("salt-gallons"), cur=num("salt-current"), tgt=num("salt-target");
    if(!(g>0)){out.innerHTML='<p class="reminder">Please enter your pool volume in gallons.</p>';return;}
    if(!(cur>=0)){out.innerHTML='<p class="reminder">Please enter your current salt level in ppm (enter 0 if unknown or freshly filled).</p>';return;}
    if(!(tgt>0)){out.innerHTML='<p class="reminder">Please enter a target salt level in ppm.</p>';return;}
    var rain='<div class="reminder"><strong>Florida rain &amp; hurricane reminder:</strong> heavy summer downpours, tropical storms, and hurricane flooding can dilute salt (and stabilizer). After big rain or a storm, pump out excess water only down to the normal level, then retest salt before adding more. Add salt gradually and retest after about 24 hours.</div>';
    if(tgt<=cur){
      out.innerHTML='<h3>No salt needed</h3><p>Your current salt ('+fmt(cur)+' ppm) is already at or above your target ('+fmt(tgt)+' ppm). If salt is far above the manufacturer\'s range, partial draining and refilling is usually how it is lowered.</p>'+rain;
      return;
    }
    var lbs=g*(tgt-cur)*8.34/1000000, bags=lbs/40;
    out.innerHTML='<h3>Salt to add</h3><div class="result-row"><div class="result-box"><span>Pool salt</span><div class="big">'+fmt(lbs,1)+' lbs</div></div><div class="result-box"><span>40-lb bags (exact)</span><div class="big">'+fmt(bags,2)+'</div><small class="buy-note">Buy '+Math.ceil(bags-1e-9)+' bag'+(Math.ceil(bags-1e-9)===1?'':'s')+'</small></div></div>'+
      '<p>To raise '+fmt(g)+' gallons from '+fmt(cur)+' ppm to '+fmt(tgt)+' ppm ('+fmt(tgt-cur)+' ppm increase).</p>'+rain;
  });}

  // Salt cell finder
  var CELLS={
    hayward:{name:"Hayward AquaRite", cells:[{m:"T-CELL-3",r:15000,p:"$250–$500"},{m:"T-CELL-9",r:25000,p:"$450–$900"},{m:"T-CELL-15",r:40000,p:"$500–$1,100"}], spec:"https://www.hayward.com/", specLabel:"Hayward official site"},
    pentair:{name:"Pentair IntelliChlor", cells:[{m:"IC20",r:20000,p:"$600–$1,600"},{m:"IC40",r:40000,p:"$700–$1,900"},{m:"IC60",r:60000,p:"$900–$2,100"}], spec:"https://www.pentair.com/en-us/pool-spa/education-support/professional-support/pool-and-spa-education/intellichlor-ic20-ic40-ic60-salt-chlorine-generators.html", specLabel:"Pentair IntelliChlor specs"},
    jandy:{name:"Jandy AquaPure", cells:[{m:"PLC700",r:12000,p:"$500–$900"},{m:"PLC1400",r:40000,p:"$700–$1,300"}], spec:"https://www.jandy.com/", specLabel:"Jandy official site"},
    "circupool-rj":{name:"CircuPool RJ+", cells:[{m:"RJ-30+",r:30000,p:"$250–$500 (replacement cell)"},{m:"RJ-45+",r:45000,p:"$300–$600 (replacement cell)"},{m:"RJ-60+",r:60000,p:"$350–$700 (replacement cell)"}], spec:"https://www.circupool.com/compare-model-lines.html", specLabel:"CircuPool model comparison"},
    "circupool-sj":{name:"CircuPool SJ", cells:[{m:"SJ-20",r:20000,p:"$150–$350 (replacement cell)"},{m:"SJ-35",r:35000,p:"$200–$400 (replacement cell)"},{m:"SJ-45",r:45000,p:"$250–$450 (replacement cell)"}], spec:"https://www.circupool.com/compare-model-lines.html", specLabel:"CircuPool model comparison"}
  };
  var cfm=$("cell-form");
  if(cfm){
    if(!$("cell-gallons").value && $("salt-gallons")){}
    cfm.addEventListener("submit",function(ev){
      ev.preventDefault();
      var out=$("cell-result"), brand=$("cell-brand").value, g=num("cell-gallons");
      var cushEl=document.querySelector('input[name="cushion"]:checked'), cush=cushEl?parseFloat(cushEl.value):1.5;
      if(!(g>0)){out.innerHTML='<p class="reminder">Please enter your pool volume in gallons.</p>';return;}
      var sys=CELLS[brand], need=g*cush, pick=null, base=null;
      sys.cells.forEach(function(c){ if(!pick && c.r>=need) pick=c; if(!base && c.r>=g) base=c; });
      var largest=sys.cells[sys.cells.length-1];
      var html='<h3>'+esc(sys.name)+' recommendation</h3>';
      if(pick){
        html+='<div class="result-box"><span>Recommended cell (sized for '+cush+'× your pool)</span><div class="big">'+esc(pick.m)+'</div><small>Rated up to '+fmt(pick.r)+' gallons</small></div>';
        html+='<p>Your pool: '+fmt(g)+' gallons. Florida sizing target: '+fmt(need)+' gallons ('+cush+'×). Typical replacement price: <strong>'+esc(pick.p)+'</strong>.</p>';
        if(base && base.m!==pick.m){html+='<p class="small">A cell rated just for your actual volume would be the '+esc(base.m)+' (up to '+fmt(base.r)+' gal). Upsizing lets the cell run at a lower output, which helps it keep up in Florida\'s long swim season and can extend cell life.</p>';}
      }else{
        html+='<div class="reminder">A '+cush+'× target of '+fmt(need)+' gallons is larger than the biggest single '+esc(sys.name)+' cell listed here ('+esc(largest.m)+', up to '+fmt(largest.r)+' gal). Ask a pool pro about the largest available cell or a multi-cell setup.</div>';
        pick=largest;
      }
      var q=encodeURIComponent(sys.name.split(" (")[0]+" "+pick.m+" salt cell");
      html+='<div class="links-row"><a class="btn btn-outline btn-sm" href="'+sys.spec+'" target="_blank" rel="noopener noreferrer">'+esc(sys.specLabel)+'</a><a class="btn btn-primary btn-sm" href="https://www.amazon.com/s?k='+q+'&tag=mefromdm-20" target="_blank" rel="noopener noreferrer sponsored">Check '+esc(pick.m)+' on Amazon</a></div><p class="small muted" style="margin-top:.5rem"><em>Affiliate link: As an Amazon Associate I earn from qualifying purchases, at no extra cost to you.</em></p>';
      out.innerHTML=html;
    });
  }

  // Conversion estimator
  var CONV={
    small:{label:"small pool (up to 15,000 gal)", sys:[500,1400], salt:[30,80], bags:"about 8–12"},
    medium:{label:"medium pool (15,000–25,000 gal)", sys:[700,1800], salt:[50,110], bags:"about 12–19"},
    large:{label:"large pool (25,000–40,000 gal)", sys:[1000,2600], salt:[80,170], bags:"about 19–30"}
  };
  var conv=$("conv-form");
  function renderConv(){
    var out=$("conv-result"); if(!out) return;
    var size=$("conv-size").value, instEl=document.querySelector('input[name="installer"]:checked'), inst=instEl?instEl.value:"pro";
    var c=CONV[size], rows=[], lo=0, hi=0;
    function row(label,a,b,note){lo+=a;hi+=b;rows.push('<tr><td>'+label+(note?'<br><small class="muted">'+note+'</small>':'')+'</td><td>'+money(a)+' – '+money(b)+'</td></tr>');}
    row("Salt chlorine generator system (upsized for Florida)",c.sys[0],c.sys[1]);
    row("Pool salt for the initial fill",c.salt[0],c.salt[1],c.bags+" 40-lb bags, depending on volume");
    if(inst==="pro"){
      row("Licensed installation labor (plumbing, electrical hookup, bonding)",400,1500);
    }else{
      row("DIY fittings, bonding wire & supplies",50,250,"Electrical connections may still need a licensed electrician");
    }
    var who=inst==="pro"?"licensed Florida pool contractor":"DIY";
    out.innerHTML='<h3>Estimated budget: '+who+'</h3><table class="breakdown"><thead><tr><th>Item</th><th>Estimate</th></tr></thead><tbody>'+rows.join("")+'</tbody><tfoot><tr><td>Estimated total, '+esc(c.label)+'</td><td>'+money(lo)+' – '+money(hi)+'</td></tr></tfoot></table>'+
      '<div class="reminder"><strong>First-year note:</strong> after converting, you buy far fewer chlorine tabs or liquid chlorine, which offsets part of the upfront cost. You will still buy salt occasionally, plus acid for pH, stabilizer, and eventually a replacement cell (often several hundred to over a thousand dollars). Actual savings depend on your pool and chemical prices.</div>';
  }
  if(conv){conv.addEventListener("submit",function(ev){ev.preventDefault();renderConv();}); renderConv();}

  // Quote request form: build a pre-filled mailto: email locally (no third-party form service)
  function qval(form,name){var el=form.elements[name]; return el?String(el.value||"").trim():"";}
  function copyText(text,done,fallbackBox){
    function fallback(){
      var ta=fallbackBox;
      if(ta){ta.hidden=false; ta.value=text; ta.focus(); ta.select();
        try{ if(document.execCommand("copy")){ done("Copied!"); return; } }catch(e){}
        done("Select the text below and copy it.");
      } else { done("Copying isn't available in this browser."); }
    }
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){done("Copied!");},fallback);
    } else { fallback(); }
  }
  var qforms=document.querySelectorAll("form.quote-form");
  Array.prototype.forEach.call(qforms,function(form){
    form.addEventListener("submit",function(ev){
      ev.preventDefault();
      var missing=null;
      ["name","contact","county","service"].forEach(function(n){
        var el=form.elements[n]; if(!el) return;
        var ok=qval(form,n)!=="";
        if(el.setCustomValidity) el.setCustomValidity(ok?"":"Please fill out this field.");
        if(!ok&&!missing) missing=el;
      });
      if(missing){ if(form.reportValidity) form.reportValidity(); else missing.focus(); return; }
      var to=form.getAttribute("data-quote-to");
      var kind=form.getAttribute("data-quote-kind")||"Quote";
      var name=qval(form,"name"), contact=qval(form,"contact"), county=qval(form,"county"), service=qval(form,"service"), details=qval(form,"details");
      var subj=county+" "+kind+" Quote Request";
      var body="Hello,\n\nI would like to request a free local quote.\n\n"+
        "Name: "+name+"\n"+
        "Contact (email or phone): "+contact+"\n"+
        "County: "+county+"\n"+
        "Service needed: "+service+"\n"+
        "Project details: "+(details||"(none provided)")+"\n\n"+
        "Thank you!";
      var href="mailto:"+to+"?subject="+encodeURIComponent(subj)+"&body="+encodeURIComponent(body);
      var status=form.querySelector(".quote-status");
      if(status){
        status.innerHTML='<p>Your email app should open with your quote request pre-filled to <strong>'+esc(to)+'</strong>. Didn\'t open? <a class="quote-open-link" href="'+esc(href)+'">Open email link</a> or tap <strong>Copy request text</strong> below.</p>'+
          '<div class="quote-status-actions"><button type="button" class="btn btn-primary btn-sm quote-copy">Copy request text</button><span class="quote-copy-done" aria-live="polite"></span></div>'+
          '<textarea class="quote-copy-fallback" rows="7" readonly hidden aria-label="Quote request text"></textarea>';
        status.hidden=false;
        var btn=status.querySelector(".quote-copy");
        var full="To: "+to+"\nSubject: "+subj+"\n\n"+body;
        btn.addEventListener("click",function(){
          copyText(full,function(msg){status.querySelector(".quote-copy-done").textContent=msg;},status.querySelector(".quote-copy-fallback"));
        });
      }
      window.location.href=href;
    });
    form.addEventListener("input",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
    form.addEventListener("change",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
  });
})();
"""

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="10" fill="#0b6e8a"/>'
           '<path d="M6 24c4-4 8-4 12 0s8 4 12 0 6-3 6-3" fill="none" stroke="#bff3ff" stroke-width="3" stroke-linecap="round"/>'
           '<path d="M6 31c4-4 8-4 12 0s8 4 12 0 6-3 6-3" fill="none" stroke="#7fd8ee" stroke-width="3" stroke-linecap="round"/>'
           '<circle cx="27" cy="12" r="5" fill="#ffd166"/></svg>\n')


def write(path, content):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    if path.endswith(".html"):
        content = add_jsonld(path, content)
    p.write_text(content, encoding="utf-8")


def main():
    listings = load_listings()
    groups = by_county(listings)
    _LD_GROUPS.clear()
    _LD_GROUPS.update(groups)
    write("index.html", build_index(listings, groups))
    write("counties/index.html", build_counties_hub(groups))
    for slug, name, region in COUNTIES:
        write(f"counties/{slug}/index.html", build_county_page(slug, name, region, groups.get(slug, [])))
    write("guides/index.html", build_guides())
    write("privacy/index.html", build_privacy())
    write("terms/index.html", build_terms())
    write("disclosure/index.html", build_disclosure())
    write("thanks/index.html", build_thanks())
    write("404.html", build_404())
    write("assets/style.css", CSS)
    write("assets/app.js", JS)
    write("assets/favicon.svg", FAVICON)
    write(".nojekyll", "")

    paths = ["", "counties/", "guides/", "privacy/", "terms/", "disclosure/"]
    paths += [f"counties/{slug}/" for slug, _, _ in COUNTIES]
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join(f"  <url><loc>{html.escape(BASE_URL + p)}</loc></url>\n" for p in paths) + "</urlset>\n")
    write("sitemap.xml", sitemap)
    write("llms.txt", build_llms_txt(listings, groups))
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n")
    covered = sum(1 for slug, _, _ in COUNTIES if groups.get(slug))
    print(f"done: {len(COUNTIES)} county pages, {len(paths) + 1} HTML pages, {len(listings)} listings across {covered} counties")


if __name__ == "__main__":
    main()
