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


RECRUIT_FAQS = [
    ("How fast can you send a shortlist?",
     "For priority roles we aim to send a screened shortlist within 72 hours of a 45-minute role calibration call. Each candidate comes with technical screening notes, availability and rate or salary expectations."),
    ("Who screens the candidates?",
     "Senior data practitioners who have delivered enterprise data and AI programmes, not generalist recruiters. You see their written notes before you decide whom to interview."),
]

RECRUIT_ENGAGEMENTS = [
    ("Permanent", "Full-time hires for long-term roles. We calibrate the role, search, screen and manage the process through to offer."),
    ("Contract", "Experienced contractors for defined programmes, deadlines and specialist skills."),
    ("Contract-to-hire", "Start on a contract and convert to permanent once both sides are sure it is the right fit."),
]


def is_recruit(p):
    return p["group"] == "Recruitment"


def shared_faqs(p):
    return RECRUIT_FAQS if is_recruit(p) else SHARED_FAQS


def sections_html(p):
    out = []
    for i, sec in enumerate(p.get("sections", [])):
        table = ""
        if len(sec) > 2:
            head_row, *rows = sec[2]
            table = ('<div class="lp-table" tabindex="0" role="region" aria-label="' + e(sec[0]) + '"><table><thead><tr>'
                     + "".join(f'<th scope="col">{e(c)}</th>' for c in head_row) + "</tr></thead><tbody>"
                     + "".join("<tr>" + "".join(f'<th scope="row">{e(c)}</th>' if j == 0 else f"<td>{e(c)}</td>" for j, c in enumerate(row)) + "</tr>" for row in rows)
                     + "</tbody></table></div>")
        out.append(f'<div class="lp-guide" data-reveal><h2>{e(sec[0])}</h2><p>{e(sec[1])}</p>{table}</div>')
    if not out:
        return ""
    return f'<section class="section" id="guide"><div class="container container--narrow">{"".join(out)}</div></section>'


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
    faqs = p["faqs"] + shared_faqs(p)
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
    if is_recruit(p):
        return ("Recruitment", "recruitment/")
    return ("Industries", "industries/") if p["group"] == "Industries" else ("Consultancy", "consultancy/")


def render(p):
    from site_kit import (ARROW, EMAIL_SOLUTIONS, EMAIL_TALENT, breadcrumb_html, consult_form, contact_points, cta_band,
                          employer_form, faq_html, footer, head, header, icon)
    rec = is_recruit(p)
    if rec:
        pill = "Data &amp; AI recruitment · Permanent, contract &amp; contract-to-hire"
        btns = f'<a class="btn btn--primary" href="#contact">Request a shortlist {ARROW}</a><a class="btn btn--ghost" href="/recruitment/#candidates">Register as a candidate</a>'
        process = [("Calibrate", "A 45-minute call to agree what the person needs to deliver, your stack and seniority."),
                   ("Search", "Our network, referrals and targeted search for people with the specific experience you need."),
                   ("Screen", "Practitioner interviews and exercises, with a written scorecard for each candidate."),
                   ("Hire", "We manage interviews, feedback and the offer, and keep both sides informed.")]
        contact_h2 = "Request a talent shortlist"
        contact_p = "Tell us about the role. We reply within one working day."
        email, more = EMAIL_TALENT, '<a class="link-arrow" href="/recruitment/">See how our recruitment service works</a>'
        form_card = f'<h3>Hiring brief</h3><p>The more detail you share, the better the shortlist.</p>{employer_form("employer-form", p["path"])}'
    else:
        pill = f'{e(p["group"])} · Fixed-scope projects or contract consultants'
        btns = f'<a class="btn btn--primary" href="#contact">Book a free 30-minute call {ARROW}</a><a class="btn btn--ghost" href="/recruitment/">Hire a contractor</a>'
        process = [("Discover", "A free 30-minute call, then short workshops to understand your goals, data and constraints."),
                   ("Design", "A written proposal with architecture, scope, timeline and a fixed price or day rate."),
                   ("Build", "Delivery in 2 to 3 week sprints with working increments you can review."),
                   ("Hand over", "Documentation, training and optional ongoing support so your team owns the result.")]
        contact_h2 = f'Discuss your {e(p["name"])} project'
        contact_p = "Tell us what you need: a project, a contractor or a permanent hire. We reply within one working day."
        email, more = EMAIL_SOLUTIONS, '<a class="link-arrow" href="/contact/#book">Or book a 30-minute strategy call</a>'
        form_card = f'<h3>Start a project</h3><p>Everything you send is confidential.</p>{consult_form("contact-form", p["path"], segment=p["name"], subject="Website enquiry: " + p["name"])}'
    steps = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in process)
    deliver = "".join(f"<li>{e(d)}</li>" for d in p["deliver"])
    eng_icons = ["doc", "user", "users"]
    engagements = "".join(
        f'<div class="card" data-reveal style="--d:{i * 0.05:.2f}s"><span class="card-icon">{icon(eng_icons[i])}</span><h3>{e(t)}</h3><p>{d}</p></div>'
        for i, (t, d) in enumerate(RECRUIT_ENGAGEMENTS if rec else ENGAGEMENTS)
    )
    related = "".join(f'<li><a href="/{r}">{e(BY_PATH[r]["name"])}</a></li>' for r in p["related"])
    if not rec:
        related += '<li><a href="/case-studies/">Case studies</a></li><li><a href="/consultancy/#projects">Typical projects</a></li>'
    crumbs = [("Home", ""), parent(p), (p["name"], p["path"])]
    active = "recruitment" if rec else "industries" if p["group"] == "Industries" else "consultancy"
    body = f"""
    <main id="main">
    <section class="hero hero--page hero--compact">
        <div class="container">
            {breadcrumb_html(crumbs)}
            <span class="status-pill"><i></i>{pill}</span>
            <h1>{e(p["h1"])}</h1>
            <p class="lead">{e(p["lead"])}</p>
            <div class="btn-row">{btns}</div>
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
                <p><strong>Futuresight Analytics</strong> is an Ireland-registered data and AI consultancy and specialist recruiter, delivering remotely to clients worldwide. We have been in business since 2021, and our consultants each bring 12+ years of hands-on experience.</p>
            </div>
        </div>
    </section>

    <section class="section section--mist" id="what-we-deliver">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Scope</span><h2>What our {e(p["name"])} service includes</h2></div>
            <ul class="lp-deliver" data-reveal>{deliver}</ul>
        </div>
    </section>

    {sections_html(p)}

    <section class="section" id="engagement">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Engagement models</span><h2>How you can work with us</h2></div>
            <div class="grid grid-3">{engagements}</div>
        </div>
    </section>

    <section class="section section--dark" id="process">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Process</span><h2>How an engagement runs</h2></div>
            <ol class="steps" style="--n:4" data-reveal>{steps}</ol>
        </div>
    </section>

    <section class="section" id="faq">
        <div class="container container--narrow">
            <div class="section-head" data-reveal><span class="eyebrow">FAQ</span><h2>{e(p["name"])}: frequently asked questions</h2></div>
            {faq_html(p["faqs"] + shared_faqs(p))}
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
                <h2>{contact_h2}</h2>
                <p class="lead" style="margin-top:1rem">{contact_p}</p>
                {contact_points(email)}
                <p style="margin-top:1.5rem">{more}</p>
            </div>
            <div class="form-card" data-reveal style="--d:.08s">{form_card}</div>
        </div>
    </section>
    </main>
"""
    return head(title=p["title"], description=p["description"], path=p["path"], jsonld=jsonld(p)) + (
        header(active, ("Request a shortlist", "#contact")) + body + footer(("Send a brief", "#contact", "mail"), emails=(EMAIL_TALENT,))
        if rec else header(active) + body + footer(emails=(EMAIL_SOLUTIONS,)))


def llms_txt():
    """Plain-text summary for AI assistants, generated so it cannot drift from the site."""
    with open(os.path.join(ROOT, "scripts", "site", "llms_intro.md"), encoding="utf-8") as f:
        out = [f.read().rstrip(), ""]
    for g in GROUP_ORDER[:3] + ["Recruitment"] + GROUP_ORDER[3:]:
        out += [f"## {g}", ""]
        out += [f'- [{p["name"]}]({url(p["path"])}): {p["description"]}' for p in PAGES if p["group"] == g]
        out.append("")
    return "\n".join(out)


def main():
    from site_kit import newest, urlset, write
    for p in PAGES:
        write(p["path"], render(p))
    paths = [p["path"] for p in PAGES]
    write("sitemap_services.xml", urlset(paths))
    from build_site import MAIN_PATHS
    rows = "".join(f"  <sitemap>\n    <loc>{SITE}/{f}</loc>\n    <lastmod>{newest(ps)}</lastmod>\n  </sitemap>\n"
                   for f, ps in (("sitemap_pages.xml", MAIN_PATHS), ("sitemap_services.xml", paths)))
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</sitemapindex>\n')
    write("llms.txt", llms_txt())
    print(f"Built {len(PAGES)} landing pages, sitemap_services.xml, sitemap.xml and llms.txt")


if __name__ == "__main__":
    main()
