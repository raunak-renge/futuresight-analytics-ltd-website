#!/usr/bin/env python3
"""Build the service / solution / industry / location landing pages.

Usage (from the repo root):
    python3 scripts/build_landing_pages.py

Edit copy in scripts/landing_pages_data.py, then re-run. Also rewrites
sitemap_services.xml so the sitemap always matches the pages.
"""
import html
import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from landing_pages_data import PAGES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://futuresightanalytics.eu"
ORG_ID = f"{SITE}/#organization"
TODAY = date.today().isoformat()
BY_PATH = {p["path"]: p for p in PAGES}
GROUP_ORDER = ["Services", "AI & Emerging Tech", "Technology", "Industries", "Locations"]

AREA_SERVED = [
    {"@type": "Country", "name": "Ireland"},
    {"@type": "Country", "name": "United Kingdom"},
    {"@type": "Place", "name": "Europe"},
    {"@type": "Country", "name": "United States"},
    {"@type": "Country", "name": "Canada"},
    {"@type": "Place", "name": "Middle East"},
    {"@type": "Place", "name": "Worldwide"},
]

SHARED_FAQS = [
    ("Can I hire Futuresight Analytics on a contract or day-rate basis?",
     "Yes. You can engage us for a fixed-scope project, hire one of our consultants on a contract or day-rate basis, or have us recruit contract and permanent data specialists for your team. Contact us with your scope and start date and we will reply within one working day."),
    ("Do you work with international clients?",
     "Yes. Futuresight Analytics is registered in Ireland and delivers remotely to clients in Ireland, the UK, continental Europe, North America, the Middle East and beyond. Our Irish working day overlaps fully with Europe and with US East Coast mornings, and we travel on site for workshops and key milestones."),
]

ENGAGEMENTS = [
    ("Fixed-scope project", "A defined outcome, timeline and price. Best for builds such as a new warehouse, a dashboard suite or a migration."),
    ("Contract or day-rate consultant", "A senior specialist embedded in your team for weeks or months. Best when you need hands-on capacity quickly."),
    ("Team augmentation and recruitment", "We source and screen contract or permanent data talent for you. <a href=\"../recruitment/\">See our recruitment service</a>."),
]


def e(s):
    return html.escape(s, quote=True)


def url(path):
    return f"{SITE}/{path}"


def footer_links():
    cols = []
    for g in GROUP_ORDER:
        items = "".join(
            f'<a href="../{p["path"]}">{e(p.get("footer_name", p["name"]))}</a>' for p in PAGES if p["group"] == g
        )
        cols.append(f'<div class="footer-section"><h4>{e(g)}</h4>{items}</div>')
    return "".join(cols)


def jsonld(p):
    faqs = p["faqs"] + SHARED_FAQS
    graph = [
        {
            "@type": "WebPage",
            "@id": url(p["path"]) + "#webpage",
            "url": url(p["path"]),
            "name": p["title"],
            "description": p["description"],
            "inLanguage": "en-IE",
            "isPartOf": {"@id": f"{SITE}/#website"},
            "about": {"@id": url(p["path"]) + "#service"},
            "dateModified": TODAY,
        },
        {
            "@type": "Service",
            "@id": url(p["path"]) + "#service",
            "name": p["name"],
            "serviceType": p["name"],
            "description": p["what_a"],
            "url": url(p["path"]),
            "provider": {
                "@type": "ProfessionalService",
                "@id": ORG_ID,
                "name": "Futuresight Analytics Limited",
                "url": f"{SITE}/",
                "sameAs": ["https://www.linkedin.com/company/105539261/"],
            },
            "areaServed": AREA_SERVED,
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": f"{p['name']} deliverables",
                "itemListElement": [
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": d}}
                    for d in p["deliver"]
                ],
            },
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": parent(p)[0], "item": f"{SITE}/{parent(p)[1]}"},
                {"@type": "ListItem", "position": 3, "name": p["name"], "item": url(p["path"])},
            ],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in [(p["what_q"], p["what_a"])] + faqs
            ],
        },
    ]
    return {"@context": "https://schema.org", "@graph": graph}


def parent(p):
    return ("Industries", "industries/") if p["group"] == "Industries" else ("Consultancy", "consultancy/")


def render(p):
    from site_kit import (ARROW, EMAIL_SOLUTIONS, breadcrumb_html, consult_form, contact_points, cta_band,
                          faq_html, footer, head, header, icon)
    deliver = "".join(f"<li>{e(d)}</li>" for d in p["deliver"])
    eng_icons = ["doc", "user", "users"]
    engagements = "".join(
        f'<div class="card" data-reveal style="--d:{i * 0.05:.2f}s"><span class="card-icon">{icon(eng_icons[i])}</span><h3>{e(t)}</h3><p>{d}</p></div>'
        for i, (t, d) in enumerate(ENGAGEMENTS)
    )
    related = "".join(f'<li><a href="/{r}">{e(BY_PATH[r]["name"])}</a></li>' for r in p["related"])
    related += '<li><a href="/case-studies/">Case studies</a></li><li><a href="/consultancy/#projects">Typical projects</a></li>'
    crumbs = [("Home", ""), parent(p), (p["name"], p["path"])]
    active = "industries" if p["group"] == "Industries" else "consultancy"
    body = f"""
    <main id="main">
    <section class="hero hero--page hero--compact">
        <div class="container">
            {breadcrumb_html(crumbs)}
            <span class="status-pill"><i></i>{e(p["group"])} · Fixed-scope projects or contract consultants</span>
            <h1>{e(p["h1"])}</h1>
            <p class="lead">{e(p["lead"])}</p>
            <div class="btn-row"><a class="btn btn--primary" href="#contact">Book a free 30-minute call {ARROW}</a><a class="btn btn--ghost" href="/recruitment/">Hire a contractor</a></div>
        </div>
    </section>

    <section class="section" id="overview">
        <div class="container split">
            <div data-reveal>
                <span class="eyebrow">Overview</span>
                <h2 style="font-size:clamp(1.6rem,2.8vw,2.3rem)">{e(p["what_q"])}</h2>
            </div>
            <div class="prose" data-reveal style="--d:.06s">
                <p class="lead lp-intro">{e(p["what_a"])}</p>
                <p><strong>Futuresight Analytics</strong> is an Ireland-registered data and AI consultancy and specialist recruiter, delivering remotely to clients worldwide. We have been in business for six years, and our consultants each bring 12+ years of hands-on experience.</p>
            </div>
        </div>
    </section>

    <section class="section section--mist" id="what-we-deliver">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Scope</span><h2>What our {e(p["name"])} service includes</h2></div>
            <ul class="lp-deliver" data-reveal>{deliver}</ul>
        </div>
    </section>

    <section class="section" id="engagement">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Engagement models</span><h2>How you can work with us</h2></div>
            <div class="grid grid-3">{engagements}</div>
        </div>
    </section>

    <section class="section section--dark" id="process">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Process</span><h2>How an engagement runs</h2></div>
            <ol class="steps" style="--n:4" data-reveal>
                <li><h3>Discover</h3><p>A free 30-minute call, then short workshops to understand your goals, data and constraints.</p></li>
                <li><h3>Design</h3><p>A written proposal with architecture, scope, timeline and a fixed price or day rate.</p></li>
                <li><h3>Build</h3><p>Delivery in 2 to 3 week sprints with working increments you can review.</p></li>
                <li><h3>Hand over</h3><p>Documentation, training and optional ongoing support so your team owns the result.</p></li>
            </ol>
        </div>
    </section>

    <section class="section" id="faq">
        <div class="container container--narrow">
            <div class="section-head" data-reveal><span class="eyebrow">FAQ</span><h2>{e(p["name"])}: frequently asked questions</h2></div>
            {faq_html(p["faqs"] + SHARED_FAQS)}
        </div>
    </section>

    <section class="section section--mist section--tight" id="related">
        <div class="container">
            <div class="section-head" style="margin-bottom:1.5rem"><span class="eyebrow">Related</span><h2 style="font-size:1.6rem">Related services</h2></div>
            <ul class="lp-related">{related}</ul>
        </div>
    </section>

    <section class="section" id="contact">
        <div class="container contact-grid">
            <div data-reveal>
                <span class="eyebrow">Contact</span>
                <h2>Discuss your {e(p["name"])} project</h2>
                <p class="lead" style="margin-top:1rem">Tell us what you need: a project, a contractor or a permanent hire. We reply within one working day.</p>
                {contact_points(EMAIL_SOLUTIONS)}
                <p style="margin-top:1.5rem"><a class="link-arrow" href="/contact/#book">Or book a 30-minute strategy call</a></p>
            </div>
            <div class="form-card" data-reveal style="--d:.08s"><h3>Start a project</h3><p>Everything you send is confidential.</p>{consult_form("contact-form", p["path"], segment=p["name"], subject="Website enquiry: " + p["name"])}</div>
        </div>
    </section>
    </main>
"""
    return head(title=p["title"], description=p["description"], path=p["path"], jsonld=jsonld(p)) + header(active) + body + footer(emails=(EMAIL_SOLUTIONS,))


def sitemap():
    rows = "".join(
        f"  <url>\n    <loc>{url(p['path'])}</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>\n" for p in PAGES
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n'


def main():
    for p in PAGES:
        with open(os.path.join(ROOT, p["path"]), "w", encoding="utf-8") as f:
            f.write(render(p))
    with open(os.path.join(ROOT, "sitemap_services.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap())
    print(f"Built {len(PAGES)} landing pages and sitemap_services.xml")


if __name__ == "__main__":
    main()
