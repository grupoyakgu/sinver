#!/usr/bin/env python3
"""Static site generator for sinver.es (es default, en, it).

    python3 build.py          # regenerates ./public from ./src

No third-party dependencies. The generated ./public is committed so Vercel can
serve it without a build step (see vercel.json).
"""
import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "public"
sys.path.insert(0, str(SRC))

import content_es, content_en, content_it, posts_i18n  # noqa: E402

LANGS = {"es": content_es.L, "en": content_en.L, "it": content_it.L}
DEFAULT = "es"
BASE_URL = "https://sinver.es"
PHONE_DISPLAY = "954 221 700"
PHONE_TEL = "+34954221700"
EMAIL = "info@sinver.es"
FACEBOOK = "https://www.facebook.com/SinverConsultores/"
GRANTS_URL = "https://orbalia.activehosted.com/f/7?COLABORADOR=SINVER%20CONSULTORIA%20PROFESIONAL%20SLP"
WHISTLE_URL = "https://sinver.trusty.report/"
MAP_SRC = ("https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d792.4944710232955!2d-5.99943747952216!3d37.390355290060654"
           "!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0xd126c11f9a5f40f%3A0x5141026fd75fdbef"
           "!2sCalle+Cristo+del+Calvario%2C+3%2C+41001+Sevilla!5e0!3m2!1ses!2ses!4v1553181735542")
DRIVE_EMBED = "https://drive.google.com/embeddedfolderview?id=1mEWdeOcCFFC_K1s6P-pnuPR4KtXiCQXw#grid"
ASSET_V = "3"

esc = html.escape

# ---------------------------------------------------------------- images
IMG = {
    "advisory_hero": "asesoria.webp", "integrated_hero": "gestion.webp", "other_hero": "otros-servicios.webp",
    "projects_hero": "nuevos-proyectos-notebook.webp", "projects_team": "nuevos-proyectos-team.webp",
    "home_hero": "slider.webp",
    "advisory": ["asesoramiento-fiscal.webp", "asesoramiento-economico.webp", "revision-contable.webp",
                 "aesoramiento-laboral.webp", "asesoramiento-juridico.webp"],
    "integrated": ["gestion-contable.webp", "gestion-laboral.webp", "gestion-tributaria.webp", "gestion-documental.webp"],
    "other": ["sucesoria.webp", "prevencion-riegos-laborales.webp", "subvenciones.webp", "seguros-impago.webp",
              "analisis-procesos-productivos.webp", "datos.webp", "reflote-sociedades.webp",
              "gestion-administrativa.webp", "gestion-aseguradora.webp"],
    "cards": {"advisory": "asesoramiento-economico.webp", "integrated": "gestion-tributaria.webp",
              "projects": "nuevos-proyectos-team.webp", "other": "otros-servicios.webp"},
}

ICONS = {
    "handshake": '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="17" cy="15" r="6"/><path d="M5 40c0-7 5-12 12-12s12 5 12 12"/><circle cx="34" cy="17" r="5"/><path d="M31 28c7-1 12 3 12 11"/></svg>',
    "lock": '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="21" width="30" height="21" rx="4"/><path d="M15 21v-6a9 9 0 0118 0v6"/><circle cx="24" cy="31" r="3"/><path d="M24 34v3"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5A7 7 0 005 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2.3H7.9v3h2.6V21z"/></svg>',
}

# ---------------------------------------------------------------- helpers

def lang_prefix(lang):
    return "" if lang == DEFAULT else f"/{lang}"


def page_path(lang, key, slug_override=None):
    slugs = LANGS[lang]["slugs"]
    slug = slug_override if slug_override is not None else slugs.get(key, "")
    base = lang_prefix(lang)
    if key == "home":
        return (base or "") + "/"
    return f"{base}/{slug}/"


def post_path(lang, pid):
    p = posts_i18n.POSTS[pid]
    if lang == "es":
        y, m, d = p["date"].split("-")
        return f"/{y}/{m}/{d}/{pid}/"
    return f"/{lang}/{LANGS[lang]['slugs']['blog']}/{p[lang + '_slug']}/"


def fmt_date(lang, iso):
    y, m, d = (int(x) for x in iso.split("-"))
    months = {
        "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
        "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
    }[lang]
    if lang == "en":
        return f"{months[m - 1]} {d}, {y}"
    if lang == "es":
        return f"{d} de {months[m - 1]} de {y}"
    return f"{d} {months[m - 1]} {y}"


def img(name, alt="", cls="", loading="lazy", w=None, h=None):
    size = f' width="{w}" height="{h}"' if w and h else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img src="/images/{name}" alt="{esc(alt)}"{c} loading="{loading}" decoding="async"{size}>'


def highlight_tail(text, n=2):
    words = text.split(" ")
    if len(words) <= n:
        return esc(text)
    return esc(" ".join(words[:-n])) + ' <span class="hl">' + esc(" ".join(words[-n:])) + "</span>"


def render_blocks(blocks):
    out = []
    for kind, content in blocks:
        if kind == "p":
            out.append(f"<p>{esc(content)}</p>")
        elif kind == "ul":
            out.append('<ul class="ticks">' + "".join(f"<li>{esc(li)}</li>" for li in content) + "</ul>")
    return "\n".join(out)


def logo(variant):
    """variant: 'light' (for dark backgrounds) or 'dark'. Uses the shared brand SVG files."""
    return f'<img src="/brand/logo-{variant}.svg" alt="Sinver" class="logo-img" width="140" height="40">'


# ---------------------------------------------------------------- layout

def alt_links(lang, key, slug_for=None):
    """hreflang + language switcher targets for a page key."""
    res = {}
    for lg in LANGS:
        res[lg] = slug_for(lg) if slug_for else page_path(lg, key)
    return res


def layout(lang, key, title, description, body, alts, hero_dark=True, og_image=None, noindex=False, extra_head="", scripts=""):
    L = LANGS[lang]
    nav = L["nav"]
    ui = L["ui"]
    url_self = BASE_URL + alts[lang]
    hreflang = "".join(f'<link rel="alternate" hreflang="{lg}" href="{BASE_URL}{p}">' for lg, p in alts.items())
    hreflang += f'<link rel="alternate" hreflang="x-default" href="{BASE_URL}{alts[DEFAULT]}">'
    og = og_image or "/images/og-default.jpg"

    def lp(k):
        return page_path(lang, k)

    switch = "".join(
        f'<a href="{p}" hreflang="{lg}" lang="{lg}"{" aria-current=\"true\" class=\"is-current\"" if lg == lang else ""}>{lg.upper()}</a>'
        for lg, p in alts.items()
    )
    services = (
        f'<a href="{lp("advisory")}">{esc(nav["advisory"])}</a>'
        f'<a href="{lp("integrated")}">{esc(nav["integrated"])}</a>'
        f'<a href="{lp("projects")}">{esc(nav["projects"])}</a>'
        f'<a href="{lp("other")}">{esc(nav["other"])}</a>'
    )

    def cur(k):
        return ' aria-current="page"' if k == key else ""

    header = f"""
<a class="skip" href="#main">{esc(ui["skip"])}</a>
<header class="site-header{' on-dark' if hero_dark else ''}" id="top">
  <div class="wrap header-in">
    <a class="brand" href="{lp('home')}" aria-label="Sinver">{logo('light')}</a>
    <nav class="main-nav" id="main-nav" aria-label="{esc(nav['menu'])}">
      <div class="has-sub">
        <button type="button" class="sub-toggle" aria-expanded="false" aria-controls="sub-services">{esc(nav['services'])}
          <svg viewBox="0 0 12 12" width="10" height="10" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
        <div class="sub" id="sub-services">{services}</div>
      </div>
      <a href="{GRANTS_URL}" target="_blank" rel="noopener">{esc(nav['grants'])}</a>
      <a href="{lp('blog')}"{cur('blog')}>{esc(nav['blog'])}</a>
      <a href="{WHISTLE_URL}" target="_blank" rel="noopener">{esc(nav['whistle'])}</a>
      <a href="{lp('contact')}"{cur('contact')}>{esc(nav['contact'])}</a>
      <a class="nav-login" href="{lp('client')}">{esc(nav['login'])}</a>
      <div class="lang-switch" role="group" aria-label="{esc(nav['lang'])}">{switch}</div>
    </nav>
    <button type="button" class="burger" aria-label="{esc(nav['menu'])}" aria-expanded="false" aria-controls="main-nav"><span></span><span></span><span></span></button>
  </div>
</header>"""

    footer = f"""
<footer class="site-footer">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      <a href="{lp('home')}" aria-label="Sinver">{logo('light')}</a>
      <p>{esc(L['home']['sub'])}</p>
      <a class="social" href="{FACEBOOK}" target="_blank" rel="noopener" aria-label="Facebook">{ICONS['facebook']}</a>
    </div>
    <div>
      <h2>{esc(ui['services_footer'])}</h2>
      <ul>
        <li><a href="{lp('advisory')}">{esc(nav['advisory'])}</a></li>
        <li><a href="{lp('integrated')}">{esc(nav['integrated'])}</a></li>
        <li><a href="{lp('projects')}">{esc(nav['projects'])}</a></li>
        <li><a href="{lp('other')}">{esc(nav['other'])}</a></li>
        <li><a href="{GRANTS_URL}" target="_blank" rel="noopener">{esc(nav['grants'])}</a></li>
      </ul>
    </div>
    <div>
      <h2>{esc(ui['company_footer'])}</h2>
      <ul>
        <li><a href="{lp('blog')}">{esc(nav['blog'])}</a></li>
        <li><a href="{lp('contact')}">{esc(nav['contact'])}</a></li>
        <li><a href="{lp('client')}">{esc(nav['login'])}</a></li>
        <li><a href="{WHISTLE_URL}" target="_blank" rel="noopener">{esc(nav['whistle'])}</a></li>
        <li><a href="{lp('legal')}">{esc(L['legal']['h1'])}</a></li>
      </ul>
    </div>
    <div>
      <h2>{esc(nav['contact'])}</h2>
      <ul class="contact-list">
        <li>{ICONS['pin']}<span>{esc(L['contact']['address'])}</span></li>
        <li>{ICONS['phone']}<a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li>
        <li>{ICONS['mail']}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap foot-bottom">
    <span>© {date.today().year} {esc(L['company'])}. {esc(ui['rights'])}</span>
    <a href="{lp('legal')}">{esc(ui['legal_links'])}</a>
  </div>
</footer>
<div class="cookie" id="cookie" hidden role="dialog" aria-live="polite">
  <p>{esc(ui['cookies_text'])}</p>
  <button type="button" class="btn btn-mint" id="cookie-ok">{esc(ui['cookies_ok'])}</button>
</div>"""

    ld = {
        "@context": "https://schema.org", "@type": "AccountingService", "name": "Sinver Consultoría Profesional",
        "url": BASE_URL, "telephone": PHONE_TEL, "email": EMAIL,
        "address": {"@type": "PostalAddress", "streetAddress": "Calle Cristo del Calvario, 3 – 4 B", "postalCode": "41001",
                    "addressLocality": "Sevilla", "addressCountry": "ES"},
    }
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-v="b">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{robots}
<link rel="canonical" href="{url_self}">
{hreflang}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sinver">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url_self}">
<meta property="og:locale" content="{L['locale']}">
<meta property="og:image" content="{BASE_URL}{og}">
<meta name="theme-color" content="#00282d">
<link rel="icon" href="/brand/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/source-serif-4-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css?v={ASSET_V}">
{extra_head}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body class="lang-{lang} page-{key}">
{header}
<main id="main">
{body}
</main>
{footer}
<script src="/js/site.js?v={ASSET_V}" defer></script>
{scripts}
</body>
</html>
"""


# ---------------------------------------------------------------- sections

def page_hero(lang, h1, lead, eyebrow=None, image=None, crumb=None):
    ey = f'<p class="eyebrow">{esc(eyebrow)}</p>' if eyebrow else ""
    return f"""
<section class="hero hero-sub">
  <div class="hex-bg" aria-hidden="true"></div>
  <div class="wrap hero-in">
    {ey}
    <h1>{highlight_tail(h1, 1)}</h1>
    <p class="lead">{esc(lead)}</p>
  </div>
  <svg class="hero-vee" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0L688 110Q720 124 752 110L1440 0V121H0Z" fill="var(--paper)"/></svg>
</section>"""


def cta_band(lang):
    h = LANGS[lang]["home"]
    return f"""
<section class="band">
  <div class="hex-bg" aria-hidden="true"></div>
  <div class="wrap band-in">
    <h2>{highlight_tail(h['band_h'], 3)}</h2>
    <p>{esc(h['band_p'])}</p>
    <a class="btn btn-orange" href="{page_path(lang, 'contact')}">{esc(h['band_cta'])}</a>
  </div>
</section>"""


def item_rows(lang, items, images, intro_key=None):
    rows = []
    for i, it in enumerate(items):
        pic = img(images[i], it["title"], "row-img")
        rows.append(f"""
<article class="row{' flip' if i % 2 else ''}" id="s{i + 1}">
  <div class="row-media">{pic}<span class="row-n" aria-hidden="true">{i + 1:02d}</span></div>
  <div class="row-body">
    <h2>{esc(it['title'])}</h2>
    {render_blocks(it['blocks'])}
  </div>
</article>""")
    return "\n".join(rows)


def build_home(lang, variant=None):
    L = LANGS[lang]
    h = L["home"]
    ui = L["ui"]
    chips = "".join(f"<li>{esc(p)}</li>" for p in h["profiles"])
    cards = ""
    for i, c in enumerate(h["cards"]):
        cards += f"""
<a class="card" href="{page_path(lang, c['key'])}">
  <div class="card-img">{img(IMG['cards'][c['key']], c['title'])}</div>
  <div class="card-body">
    <span class="card-n">{i + 1:02d}</span>
    <h3>{esc(c['title'])}</h3>
    <p>{esc(c['text'])}</p>
    <span class="more">{esc(ui['more'])} {ICONS['arrow']}</span>
  </div>
</a>"""
    feats = "".join(f'<li><span class="ico">{ICONS[f["icon"]]}</span><span>{esc(f["title"])}</span></li>' for f in h["features"])
    news = ""
    for pid in posts_i18n.POSTS:
        t, ex, image = post_meta(lang, pid)
        news += f"""
<a class="post-card" href="{post_path(lang, pid)}">
  <div class="post-img">{img(image, t)}</div>
  <div class="post-body"><time datetime="{posts_i18n.POSTS[pid]['date']}">{esc(fmt_date(lang, posts_i18n.POSTS[pid]['date']))}</time>
  <h3>{esc(t)}</h3><p>{esc(ex)}</p><span class="more">{esc(ui['read_more'])} {ICONS['arrow']}</span></div>
</a>"""
    cta_row = f"""<div class="hero-cta">
        <a class="btn btn-orange" href="{page_path(lang, 'contact')}">{esc(h['cta1'])}</a>
        <a class="btn btn-ghost" href="#servicios">{esc(h['cta2'])}</a>
      </div>"""
    if variant:
        hero_html = f"""<section class="hero hero-home hero-photo hero-{variant}">
  <picture class="hero-bg" aria-hidden="true">
    <source media="(max-width: 700px)" srcset="/images/{variant}-m.webp">
    <img src="/images/{variant}.webp" alt="" fetchpriority="high" decoding="async">
  </picture>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="eyebrow">{esc(h['eyebrow'])}</p>
      <h1>{highlight_tail(h['h1'], 2)}</h1>
      <p class="lead">{esc(h['sub'])}</p>
      {cta_row}
    </div>
    <ul class="hero-badges" aria-label="{esc(h['intro_h'])}">
      <li><strong>{esc(h['stat_value'])}</strong><span>{esc(h['stat_label'])}</span></li>
    </ul>
  </div>
</section>"""
    else:
        hero_html = f"""<section class="hero hero-home">
  <div class="hex-bg" aria-hidden="true"></div>
  <div class="wrap hero-in hero-grid">
    <div>
      <p class="eyebrow">{esc(h['eyebrow'])}</p>
      <h1>{highlight_tail(h['h1'], 2)}</h1>
      <p class="lead">{esc(h['sub'])}</p>
      {cta_row}
    </div>
    <aside class="hero-card" aria-label="{esc(h['intro_h'])}">
      <div class="stat"><strong>{esc(h['stat_value'])}</strong><span>{esc(h['stat_label'])}</span></div>
      <ul class="chips">{chips}</ul>
    </aside>
  </div>
  <svg class="hero-vee" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0L688 110Q720 124 752 110L1440 0V121H0Z" fill="var(--paper)"/></svg>
</section>"""
    body = f"""
{hero_html}

<section class="intro wrap">
  <div class="intro-l">
    <h2>{esc(h['intro_h'])}</h2>
    <p>{esc(h['intro_p1'])}</p>
  </div>
  <div class="intro-r">
    <p>{esc(h['intro_p2'])}</p>
    <ul class="features">{feats}</ul>
    <a class="btn btn-orange" href="{page_path(lang, 'contact')}">{esc(ui['contact_us'])}</a>
  </div>
</section>

<section class="services" id="servicios">
  <div class="wrap">
    <p class="eyebrow dark">{esc(ui['key_services'])}</p>
    <h2 class="sec-title">{esc(h['services_h'])}</h2>
    <div class="cards">{cards}</div>
  </div>
</section>

{cta_band(lang)}

<section class="news">
  <div class="wrap">
    <div class="news-head"><h2 class="sec-title">{esc(ui['latest'])}</h2><a class="more" href="{page_path(lang, 'blog')}">{esc(ui['all_posts'])} {ICONS['arrow']}</a></div>
    <div class="post-grid">{news}</div>
  </div>
</section>"""
    if variant:
        return layout(lang, "home", h["title"], h["description"], body, alt_pages("home"), noindex=True)
    return layout(lang, "home", h["title"], h["description"], body, alt_pages("home"))


def alt_pages(key):
    return {lg: page_path(lg, key) for lg in LANGS}


def build_service(lang, key):
    L = LANGS[lang]
    c = L[key]
    hero = page_hero(lang, c["h1"], c["lead"], eyebrow=L["nav"]["services"])
    if key == "projects":
        steps = "".join(
            f'<li><span class="step-n">{i + 1}</span><div><h3>{esc(s["title"])}</h3><p>{esc(s["text"])}</p></div></li>'
            for i, s in enumerate(c["steps"]))
        main = f"""
<section class="projects wrap">
  <div class="projects-media">{img(IMG['projects_team'], c['h1'])}</div>
  <ol class="steps">{steps}</ol>
</section>"""
    else:
        main = f'<section class="rows wrap">{item_rows(lang, c["items"], IMG[key])}</section>'
    body = hero + main + cta_band(lang)
    return layout(lang, key, c["title"], c["description"], body, alt_pages(key))


# --- blog

def clean(text):
    return html.unescape(re.sub(r"<[^>]+>", "", text)).strip()


def extract_blocks(h):
    h = re.sub(r"<(script|style).*?</\1>", "", h, flags=re.S)
    h = re.sub(r"<br\s*/?>", "\n", h)
    blocks = []
    for t, c in re.findall(r"<(h[1-6]|p|ul|ol)[^>]*>(.*?)</\1>", h, re.S):
        if t in ("ul", "ol"):
            blocks.append(("ul", [clean(li) for li in re.findall(r"<li[^>]*>(.*?)</li>", c, re.S)]))
        else:
            txt = "\n".join(s.strip() for s in clean(c).split("\n") if s.strip())
            if txt:
                blocks.append(("h" if t.startswith("h") else "p", txt))
    return blocks


WP_POSTS = {p["slug"]: p for p in json.loads((ROOT / "data" / "posts_wp.json").read_text("utf-8"))}


def post_blocks(lang, pid):
    meta = posts_i18n.POSTS[pid]
    if lang == "es":
        return extract_blocks(WP_POSTS[pid]["content"]["rendered"])
    heads = set(meta["headings"])
    out = []
    for i, item in enumerate(meta[lang]):
        if isinstance(item, list):
            out.append(("ul", item))
        elif i in heads:
            out.append(("h", item))
        else:
            out.append(("p", item))
    return out


def post_meta(lang, pid):
    meta = posts_i18n.POSTS[pid]
    title = meta["es_title"] if lang == "es" else meta[lang + "_title"]
    blocks = post_blocks(lang, pid)
    first = next(c for k, c in blocks if k == "p")
    excerpt = first if len(first) < 180 else first[:177].rsplit(" ", 1)[0] + "…"
    return title, excerpt, meta["image"]


def render_post_blocks(blocks, lang):
    out = []
    for kind, c in blocks:
        if kind == "h":
            out.append(f"<h2>{esc(c)}</h2>")
        elif kind == "ul":
            out.append('<ul class="ticks">' + "".join(f"<li>{esc(li)}</li>" for li in c) + "</ul>")
        else:
            out.append("<p>" + esc(c).replace("\n", "<br>") + "</p>")
            if re.search(r"siguiente imagen|following image|immagine seguente", c):
                out.append('<figure class="post-fig">' + img("captura.webp", "AEAT", loading="lazy") + "</figure>")
    return "\n".join(out)


def build_blog_index(lang):
    L = LANGS[lang]
    c = L["blog"]
    ui = L["ui"]
    cards = ""
    for pid in posts_i18n.POSTS:
        t, ex, image = post_meta(lang, pid)
        cards += f"""
<a class="post-card" href="{post_path(lang, pid)}">
  <div class="post-img">{img(image, t)}</div>
  <div class="post-body"><time datetime="{posts_i18n.POSTS[pid]['date']}">{esc(fmt_date(lang, posts_i18n.POSTS[pid]['date']))}</time>
  <h3>{esc(t)}</h3><p>{esc(ex)}</p><span class="more">{esc(ui['read_more'])} {ICONS['arrow']}</span></div>
</a>"""
    body = page_hero(lang, c["h1"], c["lead"]) + f'<section class="wrap blog-list"><div class="post-grid">{cards}</div></section>' + cta_band(lang)
    return layout(lang, "blog", c["title"], c["description"], body, alt_pages("blog"))


def build_post(lang, pid):
    L = LANGS[lang]
    ui = L["ui"]
    meta = posts_i18n.POSTS[pid]
    title, ex, image = post_meta(lang, pid)
    blocks = post_blocks(lang, pid)
    alts = {lg: post_path(lg, pid) for lg in LANGS}
    body = f"""
<section class="hero hero-sub hero-post">
  <div class="hex-bg" aria-hidden="true"></div>
  <div class="wrap hero-in">
    <p class="eyebrow">{esc(L['nav']['blog'])} · {esc(fmt_date(lang, meta['date']))}</p>
    <h1>{esc(title)}</h1>
  </div>
  <svg class="hero-vee" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0L688 110Q720 124 752 110L1440 0V121H0Z" fill="var(--paper)"/></svg>
</section>
<article class="wrap post">
  <figure class="post-cover">{img(image, title, loading='eager')}</figure>
  <div class="prose">
    {render_post_blocks(blocks, lang)}
    <p class="post-cta"><a class="btn btn-orange" href="{page_path(lang, 'contact')}">{esc(ui['contact_us'])}</a>
    <a class="more" href="{page_path(lang, 'blog')}">{ICONS['arrow']} {esc(ui['back_blog'])}</a></p>
  </div>
</article>"""
    return layout(lang, "blog", f"{title} | Sinver", ex, body, alts, og_image=f"/images/{image}")


# --- contact, client, legal

def build_contact(lang):
    L = LANGS[lang]
    c = L["contact"]
    f = c["form"]
    ui = L["ui"]
    cfg = json.dumps({"ok_title": f["ok_title"], "ok_text": f["ok_text"], "ok_again": f["ok_again"], "err_title": f["err_title"],
                      "err_text": f["err_text"], "required": f["required"], "sending": f["sending"], "send": f["send"], "lang": lang},
                     ensure_ascii=False)
    body = page_hero(lang, c["h1"], c["lead"]) + f"""
<section class="wrap contact-grid">
  <aside class="contact-card">
    <h2>{esc(L['company'])}</h2>
    <ul class="contact-list">
      <li>{ICONS['pin']}<span>{esc(c['address'])}</span></li>
      <li>{ICONS['phone']}<a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li>
      <li>{ICONS['mail']}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
    </ul>
    <a class="social" href="{FACEBOOK}" target="_blank" rel="noopener" aria-label="Facebook">{ICONS['facebook']}</a>
  </aside>
  <div class="form-wrap" id="form-wrap">
    <form id="contact-form" method="post" action="/api/contact" novalidate data-i18n='{esc(cfg, quote=True)}'>
      <input type="hidden" name="lang" value="{lang}">
      <p class="hp" aria-hidden="true"><label>Website <input type="text" name="website" tabindex="-1" autocomplete="off"></label></p>
      <label class="fld"><span class="sr">{esc(f['name'])}</span><input type="text" name="nombre" placeholder="{esc(f['name'])}" required maxlength="200" autocomplete="name"></label>
      <div class="two">
        <label class="fld"><span class="sr">{esc(f['phone'])}</span><input type="tel" name="telefono" placeholder="{esc(f['phone'])}" required maxlength="40" autocomplete="tel"></label>
        <label class="fld"><span class="sr">{esc(f['email'])}</span><input type="email" name="email" placeholder="{esc(f['email'])}" required maxlength="200" autocomplete="email"></label>
      </div>
      <label class="fld"><span class="sr">{esc(f['subject'])}</span><input type="text" name="asunto" placeholder="{esc(f['subject'])}" required maxlength="200"></label>
      <label class="fld"><span class="sr">{esc(f['message'])}</span><textarea name="mensaje" rows="6" placeholder="{esc(f['message'])}" required maxlength="2000"></textarea></label>
      <label class="check"><input type="checkbox" name="acepto" value="1" required> <span>{esc(f['consent'])} <a href="{page_path(lang, 'legal')}" target="_blank">{esc(f['privacy'])}</a></span></label>
      <p class="form-error" role="alert" hidden></p>
      <button type="submit" class="btn btn-orange">{esc(f['send'])}</button>
    </form>
  </div>
</section>
<section class="wrap map">
  <iframe src="{MAP_SRC}" title="{esc(c['map_title'])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
</section>"""
    return layout(lang, "contact", c["title"], c["description"], body, alt_pages("contact"), scripts='<script src="/js/contact.js?v=%s" defer></script>' % ASSET_V)


def build_client(lang):
    L = LANGS[lang]
    c = L["client"]
    body = page_hero(lang, c["h1"], c["lead"]) + f"""
<section class="wrap client">
  <iframe src="{DRIVE_EMBED}" title="{esc(c['h1'])}" loading="lazy"></iframe>
</section>"""
    return layout(lang, "client", c["title"], c["description"], body, alt_pages("client"))


def sanitize(h):
    h = re.sub(r"<(script|style|iframe).*?</\1>", "", h, flags=re.S)
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    allowed = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "ul", "ol", "li", "strong", "b", "em", "i", "br", "table", "tbody", "thead", "tr", "td", "th", "a"}

    def tag(m):
        closing, name, attrs = m.group(1), m.group(2).lower(), m.group(3)
        if name not in allowed:
            return ""
        if closing:
            return f"</{name}>"
        if name == "a":
            href = re.search(r'href=["\']([^"\']+)["\']', attrs)
            return f'<a href="{href.group(1)}" rel="noopener">' if href else "<a>"
        return f"<{name}>"

    h = re.sub(r"<(/?)([a-zA-Z0-9]+)([^>]*)>", tag, h)
    h = re.sub(r"(&nbsp;|\s)+", " ", h)
    for _ in range(6):  # drop empty containers left behind by the page builder (repeat: nesting)
        h = re.sub(r"<(a|em|strong|li|ul|ol|p)(?: [^>]*)?>\s*</\1>", "", h)
    return h.strip()


WP_PAGES = {p["slug"]: p for p in json.loads((ROOT / "data" / "pages_wp.json").read_text("utf-8"))}


def build_legal(lang):
    L = LANGS[lang]
    c = L["legal"]
    legal_html = sanitize(WP_PAGES["aviso-legal"]["content"]["rendered"])
    note = f'<p class="notice">{esc(c["note"])}</p>' if c["note"] else ""
    body = page_hero(lang, c["h1"], "") + f'<section class="wrap legal"><div class="prose" lang="es">{note}{legal_html}</div></section>'
    return layout(lang, "legal", c["title"], c["description"], body, alt_pages("legal"))


def build_404(lang):
    L = LANGS[lang]
    c = L["notfound"]
    body = f"""
<section class="hero hero-sub hero-404">
  <div class="hex-bg" aria-hidden="true"></div>
  <div class="wrap hero-in"><p class="eyebrow">404</p><h1>{esc(c['h1'])}</h1><p class="lead">{esc(c['text'])}</p>
  <p><a class="btn btn-orange" href="{page_path(lang, 'home')}">{esc(c['cta'])}</a></p></div>
</section>"""
    return layout(lang, "home", c["title"], c["h1"], body, alt_pages("home"), noindex=True)


# ---------------------------------------------------------------- output

def write(path, content):
    p = OUT / path.lstrip("/")
    if path.endswith("/"):
        p = p / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def copy_assets():
    for name in ("css", "js", "fonts", "brand", "logos"):
        src = SRC / "assets" / name
        if src.exists():
            shutil.copytree(src, OUT / name, dirs_exist_ok=True)
    (OUT / "images").mkdir(exist_ok=True)
    for f in (SRC / "assets" / "img" / "original").iterdir():
        shutil.copy2(f, OUT / "images" / f.name)
    extra = SRC / "assets" / "img"
    for f in extra.iterdir():
        if f.is_file():
            shutil.copy2(f, OUT / "images" / f.name)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    urls = []
    for lang in LANGS:
        write(page_path(lang, "home"), build_home(lang))
        for key in ("advisory", "integrated", "projects", "other"):
            write(page_path(lang, key), build_service(lang, key))
        write(page_path(lang, "blog"), build_blog_index(lang))
        for pid in posts_i18n.POSTS:
            write(post_path(lang, pid), build_post(lang, pid))
        write(page_path(lang, "contact"), build_contact(lang))
        write(page_path(lang, "client"), build_client(lang))
        write(page_path(lang, "legal"), build_legal(lang))
    # private design preview pages (noindex, not in sitemap)
    for v in ("hero1", "hero2"):
        write(f"/{v}/", build_home("es", v))
    # 404 (es)
    (OUT / "404.html").write_text(build_404("es"), encoding="utf-8")
    copy_assets()
    # sitemap + robots
    for p in sorted(OUT.rglob("index.html")):
        rel = "/" + str(p.parent.relative_to(OUT)).replace("\\", "/") + "/"
        rel = "/" if rel == "/./" else rel
        if not rel.startswith(("/logos/", "/hero")):
            urls.append(rel)
    sm = "".join(f"<url><loc>{BASE_URL}{u}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"built {len(urls)} pages")


if __name__ == "__main__":
    main()
