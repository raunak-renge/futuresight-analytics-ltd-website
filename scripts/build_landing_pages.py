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
            f'<a href="../{p["path"]}">{e(p["name"])}</a>' for p in PAGES if p["group"] == g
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
                {"@type": "ListItem", "position": 2, "name": "Consultancy", "item": f"{SITE}/consultancy/"},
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
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def render(p):
    deliver = "".join(f"<li>{e(d)}</li>" for d in p["deliver"])
    engagements = "".join(
        f'<div class="service-card"><h3>{e(t)}</h3><p>{d}</p></div>' for t, d in ENGAGEMENTS
    )
    faqs = "".join(
        f'<div class="value-item"><h3>{e(q)}</h3><p>{e(a)}</p></div>'
        for q, a in p["faqs"] + SHARED_FAQS
    )
    related = "".join(
        f'<li><a href="../{r}">{e(BY_PATH[r]["name"])}</a></li>' for r in p["related"]
    )
    og_img = f"{SITE}/assets/img/futuresight-logo.png"
    return f"""<!DOCTYPE html>
<html lang="en-IE">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{e(p["title"])}</title>
    <meta name="description" content="{e(p["description"])}">
    <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
    <link rel="canonical" href="{url(p["path"])}">
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="Futuresight Analytics">
    <meta property="og:locale" content="en_IE">
    <meta property="og:url" content="{url(p["path"])}">
    <meta property="og:title" content="{e(p["title"])}">
    <meta property="og:description" content="{e(p["description"])}">
    <meta property="og:image" content="{og_img}">
    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="{e(p["title"])}">
    <meta name="twitter:description" content="{e(p["description"])}">
    <meta name="theme-color" content="#0A2540">
    <link rel="icon" type="image/png" sizes="32x32" href="../assets/img/favicon-32.png">
    <link rel="apple-touch-icon" sizes="180x180" href="../assets/img/favicon-180.png">
    <link rel="icon" type="image/x-icon" href="../assets/img/favicon.ico">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Inter+Tight:wght@600;700&family=JetBrains+Mono:wght@400;500&display=swap">
    <link rel="stylesheet" href="../assets/css/styles.css?v=20261216e">
    <link rel="stylesheet" href="../assets/css/theme.css?v=20261216e">
    <style>
        .lp-breadcrumb {{ display: block; padding: 0; background: none; box-shadow: none; position: static; font-size: .9rem; margin-bottom: 1rem; opacity: .85; }}
        .lp-breadcrumb a {{ color: inherit; }}
        .lp-answer {{ max-width: 820px; margin: 0 auto; font-size: 1.15rem; line-height: 1.8; }}
        .lp-related {{ list-style: none; padding: 0; display: flex; flex-wrap: wrap; gap: .75rem 1.5rem; justify-content: center; }}
        .lp-faq {{ display: grid; gap: 1.5rem; }}
        .lp-faq h3 {{ font-size: 1.15rem; margin-bottom: .5rem; }}
    </style>
    <script type="application/ld+json">
{jsonld(p)}
    </script>
</head>
<body id="top">
    <div class="scroll-progress"></div>
    <header>
        <nav class="primary-nav" aria-label="Main navigation">
            <a class="logo" href="../">
                <img src="../assets/img/futuresight-logo-dark-128.png" alt="Futuresight Analytics logo" class="logo-mark" width="40" height="40">
                <span>Futuresight Analytics</span>
            </a>
            <button class="mobile-menu-toggle" type="button" aria-expanded="false" aria-controls="navLinks" aria-label="Toggle navigation" onclick="toggleMenu()">☰</button>
            <ul class="nav-links" id="navLinks">
                <li><a href="../consultancy/">Consultancy</a></li>
                <li><a href="../consultancy/#expertise">All Services</a></li>
                <li><a href="../recruitment/">Hire Data Talent</a></li>
                <li><a href="#contact">Contact</a></li>
            </ul>
        </nav>
    </header>
    <main>
    <div class="hero">
        <div class="hero-content">
            <nav class="lp-breadcrumb" aria-label="Breadcrumb"><a href="../">Home</a> › <a href="../consultancy/">Consultancy</a> › {e(p["name"])}</nav>
            <span class="hero-badge"><span class="dot"></span><strong>{e(p["group"])}</strong> · Fixed-scope projects or contract consultants</span>
            <h1>{e(p["h1"])}</h1>
            <h2>{e(p["lead"])}</h2>
            <div class="cta-buttons">
                <a href="#contact" class="btn btn-primary">Book a free 30-minute call</a>
                <a href="../recruitment/" class="btn btn-secondary">Hire a contractor</a>
            </div>
        </div>
    </div>

    <section id="overview">
        <h2>{e(p["what_q"])}</h2>
        <p class="lp-answer">{e(p["what_a"])}</p>
        <p class="lp-answer" style="margin-top:1rem;"><strong>Futuresight Analytics</strong> is an Ireland-registered data and AI consultancy and specialist recruiter, delivering remotely to clients worldwide. We have been in business for six years, and our consultants bring 12+ years of enterprise experience in Snowflake, Informatica, SQL Server, Teradata, Tableau, Power BI and machine learning. Our AI work is led by a PhD-qualified machine learning researcher.</p>
    </section>

    <section id="what-we-deliver">
        <h2>What Our {e(p["name"])} Service Includes</h2>
        <div class="services-grid"><div class="service-card" style="grid-column:1/-1;"><ul>{deliver}</ul></div></div>
    </section>

    <section id="engagement">
        <h2>How You Can Work With Us</h2>
        <div class="services-grid">{engagements}</div>
    </section>

    <section id="process">
        <h2>How an Engagement Runs</h2>
        <div class="process-steps">
            <div class="step"><div class="step-number">1</div><h3>Discover</h3><p>A free 30-minute call, then short workshops to understand your goals, data and constraints.</p></div>
            <div class="step"><div class="step-number">2</div><h3>Design</h3><p>A written proposal with architecture, scope, timeline and a fixed price or day rate.</p></div>
            <div class="step"><div class="step-number">3</div><h3>Build</h3><p>Delivery in 2 to 3 week sprints with working increments you can review.</p></div>
            <div class="step"><div class="step-number">4</div><h3>Hand over</h3><p>Documentation, training and optional ongoing support so your team owns the result.</p></div>
        </div>
    </section>

    <section id="faq">
        <h2>{e(p["name"])}: Frequently Asked Questions</h2>
        <div class="lp-faq">{faqs}</div>
    </section>

    <section id="related">
        <h2>Related Services</h2>
        <ul class="lp-related">{related}<li><a href="../consultancy/#case-studies">Selected client work</a></li><li><a href="../consultancy/#projects">Typical projects</a></li></ul>
    </section>

    <section id="contact">
        <h2>Discuss Your {e(p["name"])} Project</h2>
        <p class="contact-phone">Tell us what you need: a project, a contractor or a permanent hire. Call or WhatsApp <a href="tel:+353899776644">+353 89 977 6644</a>, email <a href="mailto:solutions@futuresightanalytics.eu">solutions@futuresightanalytics.eu</a>, or use the form.</p>
        <div class="form-success" id="form-success">✓ Thank you! We'll reply within one working day.</div>
        <div class="form-error" id="form-error">⚠️ Please review the form and try again.</div>
        <form class="contact-form" id="contact-form" action="https://formspree.io/f/mdkrqyja" method="POST">
            <input type="hidden" name="segment" value="{e(p["name"])}">
            <input type="hidden" name="_subject" value="Website enquiry: {e(p["name"])}">
            <div class="form-group"><label for="name">Your Name *</label><input type="text" id="name" name="name" required minlength="2" autocomplete="name"></div>
            <div class="form-group"><label for="email">Work Email *</label><input type="email" id="email" name="email" required autocomplete="email"></div>
            <div class="form-group"><label for="company">Company</label><input type="text" id="company" name="company" autocomplete="organization"></div>
            <div class="form-group"><label for="engagement">What are you looking for?</label>
                <select id="engagement" name="engagement">
                    <option>Fixed-scope project</option>
                    <option>Contract / day-rate consultant</option>
                    <option>Permanent or contract hire (recruitment)</option>
                    <option>Not sure yet</option>
                </select></div>
            <div class="form-group"><label for="message">Project details *</label><textarea id="message" name="message" required minlength="10" placeholder="Goals, tech stack, timeline and budget range"></textarea></div>
            <button type="submit" class="submit-btn" id="submit-btn">Send enquiry</button>
        </form>
    </section>
    </main>

    <footer>
        <div class="footer-content">
            <div class="footer-section">
                <img src="../assets/img/futuresight-logo-dark-128.png" alt="Futuresight Analytics logo" class="footer-logo-mark" width="48" height="48" loading="lazy">
                <h4>Futuresight Analytics Limited</h4>
                <p>Data &amp; AI consultancy and recruitment serving clients worldwide. Registered in Ireland, company no. 698820.</p>
                <a href="../consultancy/">Consultancy</a>
                <a href="../recruitment/">Recruitment</a>
                <a href="mailto:solutions@futuresightanalytics.eu">solutions@futuresightanalytics.eu</a>
                <a href="https://www.linkedin.com/company/105539261/" target="_blank" rel="noopener">LinkedIn</a>
                <a href="tel:+353899776644">+353 89 977 6644</a>
            </div>
            {footer_links()}
        </div>
        <div class="footer-bottom"><p>&copy; {date.today().year} Futuresight Analytics Limited. All rights reserved.</p></div>
    </footer>
    <button class="back-to-top" aria-label="Back to top">↑</button>
    <script src="../assets/js/main.js?v=20261216e"></script>
</body>
</html>
"""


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
