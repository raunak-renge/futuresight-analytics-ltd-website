"""Shared building blocks for every generated page.

Used by scripts/build_site.py (main pages) and scripts/build_landing_pages.py
(service, technology, industry and location pages) so the header, footer,
forms and design system stay identical everywhere.
"""
import html
import hashlib
import json
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from landing_pages_data import PAGES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://futuresightanalytics.eu"
ORG_ID = f"{SITE}/#organization"
ASSET_V = "20261231a"
YEAR = date.today().year
TODAY = date.today().isoformat()

FORM_ACTION = "https://formspree.io/f/mdkrqyja"
PHONE = "+353899776644"
PHONE_DISPLAY = "+353 89 977 6644"
WHATSAPP = "https://wa.me/353899776644"
EMAIL_SOLUTIONS = "solutions@futuresightanalytics.eu"
EMAIL_TALENT = "talent@futuresightanalytics.eu"
LINKEDIN = "https://www.linkedin.com/company/105539261/"
CALENDLY = "https://calendly.com/raunakrenge/30min"
# The free Calendly plan ignores embed colour settings, so site.css darkens the widget instead
CALENDLY_EMBED = CALENDLY + "?hide_gdpr_banner=1"

GROUP_ORDER = ["Services", "AI & Emerging Tech", "Technology", "Industries", "Locations"]


def e(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- icons
_ICON_PATHS = {
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "mail": '<rect x="2.5" y="4.5" width="19" height="15" rx="3"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>',
    "calendar": '<rect x="3" y="4.5" width="18" height="16.5" rx="3"/><path d="M8 2.5v4M16 2.5v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 17.5h.01M12 17.5h.01"/>',
    "layers": '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>',
    "pipeline": '<circle cx="5" cy="6" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M7.5 6H14a4 4 0 0 1 0 8h-4a4 4 0 0 0 0 8h0M16.5 18"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M7 15l4-5 4 3 5-7"/>',
    "brain": '<circle cx="6" cy="12" r="2.4"/><circle cx="18" cy="5" r="2.4"/><circle cx="18" cy="19" r="2.4"/><circle cx="12" cy="12" r="1.6"/><path d="M8.4 12h2M13.6 11l2.5-4.4M13.6 13l2.5 4.4"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M18.4 5.6l-2.8 2.8M8.4 15.6l-2.8 2.8"/>',
    "shield": '<path d="M12 3 4 6v6c0 4.5 3.4 8.3 8 9 4.6-.7 8-4.5 8-9V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "refresh": '<path d="M20 11a8 8 0 0 0-14.9-3.9L4 9M4 4v5h5"/><path d="M4 13a8 8 0 0 0 14.9 3.9L20 15M20 20v-5h-5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.9-3.4 3.4-5.5 6.5-5.5s5.6 2.1 6.5 5.5"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18.5 14.8c1.6.8 2.6 2.6 3 5.2"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4.2-6.5 8-6.5s7 2.5 8 6.5"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
    "doc": '<path d="M6 2.5h8l4.5 4.5v14.5H6z"/><path d="M14 2.5V7h4.5M9 12h6M9 16h6"/>',
    "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M13.5 4l-3 16"/>',
    "cap": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c2 2 10 2 12 0v-5M22 9v6"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
    "lock": '<rect x="4.5" y="10.5" width="15" height="10" rx="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    "handshake": '<path d="m11 17 2 2a1.5 1.5 0 0 0 2-2"/><path d="m14 14 2.5 2.5a1.5 1.5 0 0 0 2-2l-3.8-3.8a3 3 0 0 0-4.2 0l-.9.9a1.5 1.5 0 1 1-2-2l2.8-2.8a5 5 0 0 1 6.1-.7l.5.3a2 2 0 0 0 1.4.3L21 6"/><path d="m21 3 1 11h-2M3 3 2 14l6.5 6.5a1.5 1.5 0 0 0 2-2M3 4h8"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
    "building": '<rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M9 21v-4h6v4M8 7h.01M12 7h.01M16 7h.01M8 11h.01M12 11h.01M16 11h.01"/>',
    "linkedin": '<path d="M4.98 3.5C4.98 4.88 3.87 6 2.5 6S0 4.88 0 3.5 1.12 1 2.5 1s2.48 1.12 2.48 2.5zM.2 8.2h4.6V23H.2zM8.2 8.2h4.4v2h.06c.62-1.17 2.12-2.4 4.36-2.4 4.66 0 5.52 3.07 5.52 7.06V23h-4.6v-7.1c0-1.7-.03-3.88-2.36-3.88-2.37 0-2.73 1.85-2.73 3.76V23H8.2z"/>',
}
WHATSAPP_PATH = ('<path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413z"/>')


def icon(name, size=20):
    if name == "whatsapp":
        return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="currentColor" aria-hidden="true">{WHATSAPP_PATH}</svg>'
    if name == "linkedin":
        return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="currentColor" aria-hidden="true">{_ICON_PATHS["linkedin"]}</svg>'
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_ICON_PATHS[name]}</svg>')


ARROW = '<span class="arr" aria-hidden="true">→</span>'


# ---------------------------------------------------------------- head
def head(*, title, description, path, jsonld, og_title=None, og_description=None,
         tw_title=None, tw_description=None, extra=""):
    url = f"{SITE}/{path}"
    og_title = og_title or title
    og_description = og_description or description
    ld = json.dumps(jsonld, indent=2, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{e(title)}</title>
    <meta name="description" content="{e(description)}">
    <meta name="author" content="Futuresight Analytics Limited">
    <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
    <meta name="theme-color" content="#040814">
    <link rel="canonical" href="{url}">

    <meta property="og:type" content="website">
    <meta property="og:site_name" content="Futuresight Analytics">
    <meta property="og:locale" content="en_IE">
    <meta property="og:url" content="{url}">
    <meta property="og:title" content="{e(og_title)}">
    <meta property="og:description" content="{e(og_description)}">
    <meta property="og:image" content="{SITE}/assets/img/og-image.png">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{e(tw_title or og_title)}">
    <meta name="twitter:description" content="{e(tw_description or og_description)}">
    <meta name="twitter:image" content="{SITE}/assets/img/og-image.png">

    <link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
    <link rel="icon" type="image/png" sizes="180x180" href="/assets/img/favicon-180.png">
    <link rel="apple-touch-icon" sizes="180x180" href="/assets/img/favicon-180.png">
    <link rel="icon" type="image/x-icon" href="/assets/img/favicon.ico">

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@300..700&family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&family=Inter+Tight:wght@500;600&display=swap">
    <link rel="stylesheet" href="/assets/css/site.css?v={ASSET_V}">
    <script>document.documentElement.classList.add('js')</script>
{extra}    <script type="application/ld+json">
{ld}
    </script>
</head>
"""


# ---------------------------------------------------------------- header
NAV = [
    ("consultancy", "/consultancy/", "Consultancy"),
    ("recruitment", "/recruitment/", "Recruitment"),
    ("industries", "/industries/", "Industries"),
    ("case-studies", "/case-studies/", "Case Studies"),
    ("about", "/about/", "About"),
    ("contact", "/contact/", "Contact"),
]


def header(active=None, cta=("Book a strategy call", "/contact/#book")):
    cur = ' aria-current="page"'
    items = "".join(
        f'<li><a href="{href}"{cur if key == active else ""}>{label}</a></li>'
        for key, href, label in NAV
    )
    return f"""<body>
    <a class="skip-link" href="#main">Skip to content</a>
    <div class="scroll-progress" aria-hidden="true"></div>
    <header class="site-header">
        <div class="container">
            <a class="brand" href="/" aria-label="Futuresight Analytics home">
                <img src="/assets/img/futuresight-logo-dark-128.png" alt="" width="34" height="34">
                <span>Futuresight Analytics</span>
            </a>
            <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu"><span></span></button>
            <nav class="nav" id="site-nav" aria-label="Primary">
                <ul class="nav-list">{items}</ul>
                <a class="btn btn--primary btn--sm nav-cta" href="{cta[1]}">{cta[0]}</a>
            </nav>
        </div>
    </header>
"""


def subnav(label, links, cta=None):
    lis = "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in links)
    btn = f'<a class="btn btn--primary btn--sm" href="{cta[1]}">{cta[0]}</a>' if cta else ""
    return f"""
    <nav class="subnav" aria-label="{e(label)} sections">
        <div class="container"><span class="subnav-label">{e(label)}</span><ul>{lis}</ul>{btn}</div>
    </nav>
"""


# ---------------------------------------------------------------- footer
def footer(third=("Book a call", "/contact/#book", "calendar"), emails=None):
    # emails: which addresses the Contact column shows; consultancy pages pass
    # (EMAIL_SOLUTIONS,), recruitment (EMAIL_TALENT,), other pages show both.
    emails = emails or (EMAIL_SOLUTIONS, EMAIL_TALENT)
    mail_lis = "".join(f'<li><a href="mailto:{m}">{m}</a></li>' for m in emails)
    recruit_lis = "".join(f'<li><a href="/{p["path"]}">{e(p["name"])}</a></li>' for p in PAGES if p["group"] == "Recruitment")
    groups = []
    for g in GROUP_ORDER:
        links = "".join(f'<li><a href="/{p["path"]}">{e(p.get("footer_name", p["name"]))}</a></li>' for p in PAGES if p["group"] == g)
        groups.append(f'<div class="footer-col"><h4>{e(g)}</h4><ul>{links}</ul></div>')
    return f"""
    <footer class="site-footer">
        <div class="container">
            <div class="footer-top">
                <div class="footer-brand">
                    <a class="brand" href="/"><img src="/assets/img/futuresight-logo-dark-128.png" alt="" width="34" height="34" loading="lazy"><span>Futuresight Analytics</span></a>
                    <p>Data &amp; AI consultancy and specialist recruitment. Registered in Ireland, delivering for organisations in Europe, the UK and North America.</p>
                    <div class="footer-social">
                        <a href="{LINKEDIN}" target="_blank" rel="noopener" aria-label="Futuresight Analytics on LinkedIn">{icon("linkedin", 17)}</a>
                        <a href="{WHATSAPP}" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp">{icon("whatsapp", 17)}</a>
                        <a href="mailto:{emails[0]}" aria-label="Email">{icon("mail", 17)}</a>
                    </div>
                </div>
                <div class="footer-col"><h4>Consultancy</h4><ul>
                    <li><a href="/consultancy/">Overview</a></li>
                    <li><a href="/consultancy/#service-data-strategy">Strategy &amp; architecture</a></li>
                    <li><a href="/consultancy/#service-etl">Data engineering</a></li>
                    <li><a href="/consultancy/#service-bi">BI &amp; analytics</a></li>
                    <li><a href="/consultancy/#service-ml">AI &amp; machine learning</a></li>
                    <li><a href="/consultancy/#service-genai">Generative AI</a></li>
                </ul></div>
                <div class="footer-col"><h4>Recruitment</h4><ul>
                    <li><a href="/recruitment/">Overview</a></li>
                    <li><a href="/recruitment/#employers">For employers</a></li>
                    <li><a href="/recruitment/#models">Hiring models</a></li>
                    <li><a href="/recruitment/#roles">Roles we recruit</a></li>
                    {recruit_lis}
                    <li><a href="/recruitment/#candidates">For candidates</a></li>
                    <li><a href="/recruitment/cv-checker/">CV checker</a></li>
                </ul></div>
                <div class="footer-col"><h4>Company</h4><ul>
                    <li><a href="/about/">About us</a></li>
                    <li><a href="/industries/">Industries</a></li>
                    <li><a href="/case-studies/">Case studies</a></li>
                    <li><a href="/consultancy/#how-we-work">How we work</a></li>
                    <li><a href="/contact/">Contact</a></li>
                </ul></div>
                <div class="footer-col"><h4>Contact</h4><ul>
                    {mail_lis}
                    <li><a href="tel:{PHONE}">{PHONE_DISPLAY}</a></li>
                    <li><a href="{WHATSAPP}" target="_blank" rel="noopener noreferrer">WhatsApp</a></li>
                </ul></div>
            </div>
            <div class="footer-more">{"".join(groups)}</div>
            <div class="footer-bottom">
                <p>&copy; {YEAR} Futuresight Analytics Limited</p>
                <p>Data engineering · Business intelligence · AI · Recruitment</p>
            </div>
        </div>
    </footer>

    <div class="floating-cta" aria-label="Quick contact actions">
        <a href="{WHATSAPP}" class="floating-btn whatsapp" target="_blank" rel="noopener noreferrer" aria-label="Chat on WhatsApp" data-label="WhatsApp">{icon("whatsapp", 23)}</a>
        <a href="tel:{PHONE}" class="floating-btn call" aria-label="Call us" data-label="Call us">{icon("phone", 22)}</a>
        <a href="{third[1]}" class="floating-btn calendly" aria-label="{third[0]}" data-label="{third[0]}">{icon(third[2], 22)}</a>
    </div>
    <button class="back-to-top" type="button" aria-label="Back to top"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6"/></svg></button>

    <script src="/assets/js/site.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def cta_band(title_html, text, primary, secondary=None):
    sec = f'<a class="btn btn--ghost" href="{secondary[1]}">{secondary[0]}</a>' if secondary else ""
    return f"""
    <section class="cta-band">
        <div class="container">
            <div data-reveal>
                <h2>{title_html}</h2>
                <p>{text}</p>
            </div>
            <div class="btn-row" data-reveal style="--d:.1s"><a class="btn btn--primary" href="{primary[1]}">{primary[0]} {ARROW}</a>{sec}</div>
        </div>
    </section>
"""


# ---------------------------------------------------------------- forms
def field(fid, name, label, *, kind="text", required=False, full=False, placeholder="",
          options=None, auto="", minlength=None, error="", optional_label=True):
    req = " required" if required else ""
    ml = f' minlength="{minlength}"' if minlength else ""
    ph = f' placeholder="{e(placeholder)}"' if placeholder else ""
    ac = f' autocomplete="{auto}"' if auto else ""
    opt = "" if required or not optional_label else ' <span class="opt">(optional)</span>'
    lab = f'<label for="{fid}">{e(label)}{opt}</label>'
    err = f'<span class="field-error" id="{fid}-err">{e(error or "Please complete this field.")}</span>'
    desc = f' aria-describedby="{fid}-err"'
    if kind == "textarea":
        ctl = f'<textarea id="{fid}" name="{name}"{req}{ml}{ph}{desc}></textarea>'
    elif kind == "select":
        opts = "".join(f"<option>{e(o)}</option>" for o in options)
        ctl = f'<select id="{fid}" name="{name}"{req}{desc}>{opts}</select>'
    else:
        ctl = f'<input type="{kind}" id="{fid}" name="{name}"{req}{ml}{ph}{ac}{desc}>'
    return f'<div class="field{" field--full" if full else ""}">{lab}{ctl}{err}</div>'


def choice(fid, name, label, options, default=0):
    opts = "".join(
        f'<label><input type="radio" name="{name}" value="{e(o)}"{" checked" if i == default else ""}><span>{e(o)}</span></label>'
        for i, o in enumerate(options)
    )
    return f'<fieldset class="field field--full" style="border:0;padding:0;margin:0;"><legend style="font-size:.86rem;font-weight:500;color:var(--ink);margin-bottom:.5rem;padding:0;">{e(label)}</legend><div class="choice" id="{fid}">{opts}</div></fieldset>'


def form(form_id, *, segment, subject, return_path, fields_html, submit, ok, note):
    return f"""<form class="js-form" id="{form_id}" action="{FORM_ACTION}" method="POST" novalidate>
        <div class="form-msg form-msg--ok" role="status">{ok}</div>
        <div class="form-msg form-msg--err" role="alert">Please check the highlighted fields and try again.</div>
        <input type="hidden" name="segment" value="{e(segment)}">
        <input type="hidden" name="_subject" value="{e(subject)}">
        <input type="hidden" name="_next" value="{SITE}/{return_path}?sent={form_id}">
        <input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
        <div class="form-grid">{fields_html}</div>
        <div class="form-foot"><p>{note}</p><button type="submit" class="btn btn--primary">{submit} {ARROW}</button></div>
    </form>"""


SERVICE_OPTIONS = ["Not sure yet", "Data strategy & architecture", "Data engineering & integration",
                   "BI & analytics", "AI & machine learning", "Generative AI & automation",
                   "Data governance & quality", "Technology modernisation", "Contract consultant"]


def consult_form(form_id, return_path, segment="consultancy", subject="Consultancy enquiry from website"):
    p = form_id
    fields = "".join([
        field(f"{p}-name", "name", "Name", required=True, auto="name", minlength=2, error="Please enter your name."),
        field(f"{p}-email", "email", "Work email", kind="email", required=True, auto="email", error="Please enter a valid email address."),
        field(f"{p}-company", "company", "Company", auto="organization"),
        field(f"{p}-country", "country", "Country / time zone", placeholder="e.g. Germany, UK, US East"),
        field(f"{p}-service", "service", "Area of interest", kind="select", options=SERVICE_OPTIONS, full=True, optional_label=False),
        field(f"{p}-message", "message", "What are you working on?", kind="textarea", required=True, full=True, minlength=10,
              placeholder="The problem, your current tools and your timeline. For example: our nightly Informatica jobs overrun and we want to move to IICS by Q3.",
              error="Please add a few words (at least 10 characters)."),
    ])
    return form(form_id, segment=segment, subject=subject, return_path=return_path,
                fields_html=fields, submit="Send enquiry",
                ok="Thank you. Your enquiry has been sent and we will reply within one working day.",
                note="We reply within one working day and only use your details to respond.")


def employer_form(form_id, return_path):
    p = form_id
    fields = "".join([
        field(f"{p}-name", "name", "Name", required=True, auto="name", minlength=2, error="Please enter your name."),
        field(f"{p}-email", "email", "Work email", kind="email", required=True, auto="email", error="Please enter a valid email address."),
        field(f"{p}-company", "company", "Company", required=True, auto="organization", error="Please enter your company."),
        field(f"{p}-role", "role", "Role you are hiring for", required=True, placeholder="e.g. Senior Data Engineer", error="Please tell us the role."),
        choice(f"{p}-type", "hire_type", "Type of hire", ["Permanent", "Contract", "Contract-to-hire", "Leadership", "Not sure"]),
        field(f"{p}-location", "location", "Location / remote policy", placeholder="e.g. Dublin hybrid, fully remote (EU)", full=True),
        field(f"{p}-message", "message", "Key requirements", kind="textarea", required=True, full=True, minlength=10,
              placeholder="Core tech stack, seniority, team, start date and budget or rate range.",
              error="Please add a few words (at least 10 characters)."),
    ])
    return form(form_id, segment="recruitment-employer", subject="Recruitment brief from website", return_path=return_path,
                fields_html=fields, submit="Send hiring brief",
                ok="Thank you. Your brief has been sent and we will be in touch within one working day.",
                note="A specialist recruiter replies within one working day.")


def candidate_form(form_id, return_path):
    p = form_id
    fields = "".join([
        field(f"{p}-name", "name", "Name", required=True, auto="name", minlength=2, error="Please enter your name."),
        field(f"{p}-email", "email", "Email", kind="email", required=True, auto="email", error="Please enter a valid email address."),
        field(f"{p}-role", "role", "Current or target role", required=True, placeholder="e.g. Analytics Engineer", error="Please tell us your role."),
        field(f"{p}-location", "location", "Location", required=True, placeholder="e.g. Dublin, Ireland", auto="address-level2", error="Please tell us where you are based."),
        field(f"{p}-skills", "skills", "Main skills and tools", required=True, full=True, placeholder="e.g. Snowflake, dbt, Python, Airflow, Power BI", error="Please list your main skills."),
        choice(f"{p}-type", "work_type", "Looking for", ["Permanent", "Contract", "Either"], default=2),
        field(f"{p}-link", "profile_link", "LinkedIn or CV link", kind="url", full=True, placeholder="https://", error="Please enter a full link starting with https://"),
        field(f"{p}-message", "message", "Anything else we should know", kind="textarea", full=True, placeholder="Availability, notice period, preferred sectors or day rate."),
    ])
    return form(form_id, segment="recruitment-candidate", subject="Candidate registration from website", return_path=return_path,
                fields_html=fields, submit="Register with us",
                ok="Thank you for registering. We will be in touch when there is a role that matches your experience.",
                note="Please do not attach files here; we will ask for your CV when there is a matching role.")


def contact_points(email=EMAIL_SOLUTIONS, extra_email=None):
    rows = [
        (f"tel:{PHONE}", "phone", "Call", PHONE_DISPLAY, ""),
        (WHATSAPP, "whatsapp", "WhatsApp", "Message us on WhatsApp", ' target="_blank" rel="noopener noreferrer"'),
        (f"mailto:{email}", "mail", "Email", email, ""),
    ]
    if extra_email:
        rows.append((f"mailto:{extra_email[1]}", "mail", extra_email[0], extra_email[1], ""))
    lis = "".join(
        f'<li><a href="{h}"{a}><span class="card-icon">{icon(i, 18)}</span><span><small>{e(s)}</small><b>{e(t)}</b></span></a></li>'
        for h, i, s, t, a in rows
    )
    return f'<ul class="contact-points">{lis}</ul>'


def faq_html(faqs):
    return '<div class="faq">' + "".join(
        f'<details><summary>{e(q)}</summary><div class="answer"><p>{e(a)}</p></div></details>' for q, a in faqs
    ) + "</div>"


def breadcrumb_ld(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}/{p}"} for i, (n, p) in enumerate(items)
        ],
    }


def breadcrumb_html(items):
    lis = "".join(
        f'<li><a href="/{p}">{e(n)}</a></li>' if i < len(items) - 1 else f'<li aria-current="page">{e(n)}</li>'
        for i, (n, p) in enumerate(items)
    )
    return f'<ol class="breadcrumb">{lis}</ol>'


# ---------------------------------------------------------------- lastmod
# lastmod only moves when a page's own title, description or main content changes, so
# search engines can trust it. State is kept in scripts/lastmod.json.
LASTMOD_FILE = os.path.join(ROOT, "scripts", "lastmod.json")


def _load_lastmod():
    if os.path.exists(LASTMOD_FILE):
        with open(LASTMOD_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def content_hash(content):
    parts = re.findall(r"<title>.*?</title>|<meta name=\"description\"[^>]*>|<main.*?</main>", content, re.S)
    text = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", " ".join(parts), flags=re.S)
    text = re.sub(r"</?(?!meta)[a-z][^>]*>", " ", text)  # ignore markup and layout changes
    return hashlib.sha256(" ".join(text.split()).encode()).hexdigest()[:16]


def stamp(path, content):
    """Record the page's lastmod and use it for dateModified in the JSON-LD."""
    key = path[: -len("index.html")] if path.endswith("index.html") else path
    state = _load_lastmod()
    digest = content_hash(content)
    if state.get(key, {}).get("hash") != digest:
        state[key] = {"hash": digest, "date": TODAY}
        with open(LASTMOD_FILE, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(state.items())), f, indent=1)
            f.write("\n")
    return re.sub(r'"dateModified": "[^"]*"', f'"dateModified": "{state[key]["date"]}"', content)


def urlset(paths):
    state = _load_lastmod()
    rows = "".join(f"  <url>\n    <loc>{SITE}/{p}</loc>\n    <lastmod>{state[p]['date']}</lastmod>\n  </url>\n" for p in paths)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n'


def newest(paths):
    state = _load_lastmod()
    return max(state[p]["date"] for p in paths)


def write(path, content):
    if path.endswith(".html"):
        content = stamp(path, content)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
