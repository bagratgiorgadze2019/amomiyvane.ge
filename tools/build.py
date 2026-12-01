# -*- coding: utf-8 -*-
"""Build amomiyvane.ge (static, GitHub Pages).

URLs:  /  (Georgian home, x-default)   /en/  /ru/   /{ka,en,ru}/<own slug per language>/   /ka/ -> redirect to /
Writes every page + index.md / index.html.md (AI copies) + sitemap.xml + robots.txt + llms.txt + llms-full.txt + 404.html.
Run:  npm run build   (= python3 tools/build.py && tailwind && python3 tools/build.py stamp)
Idempotent. Content lives in tools/content.py.
"""
import hashlib
import json
import re
import sys
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content import ABOUT, BRAND, CONTACT, EMAIL, GUIDE, HOME, I, P, PHONE, PHONE_FMT, UI, WA  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://amomiyvane.ge"
LANGS = ("ka", "en", "ru")
LOCALE = {"ka": "ka_GE", "en": "en_US", "ru": "ru_RU"}
LANG_SHORT = {"ka": "ქა", "en": "EN", "ru": "RU"}
LANG_NAME = {"ka": "ქართული", "en": "English", "ru": "Русский"}
BIZ_ID = f"{SITE}/#business"
TODAY = date.today().isoformat()
INDEXNOW_KEY = "3079b0de74bc0c29d8bc07dab9c561d2"
# real pixel sizes of the responsive images (never upscaled)
IMG = {"snow": (900, 675), "frost": (960, 540), "loaded": (960, 540), "field": (960, 540), "field-side": (960, 540),
       "field-front": (960, 540), "crane": (960, 720), "hero": (960, 720),
       # free photos, Unsplash License (commercial use OK, no attribution required) — sources in assets/PHOTO-CREDITS.txt
       "mud": (960, 643), "snowcar": (960, 640), "ditch": (960, 636), "pothole": (960, 720), "icyroad": (960, 640), "sand": (960, 640),
       "stuck4x4": (960, 540), "offroad": (960, 540), "construction": (960, 640), "trucks": (960, 720), "atv": (960, 720), "suvmud": (960, 640),
       "tbilisi": (960, 720), "gudauri": (960, 640), "bakuriani": (960, 720), "winch": (960, 720), "cranetruck": (960, 720)}
AREAS_SERVED = ["Tbilisi", "Tskneti", "Kojori", "Okrokana", "Mtskheta", "Saguramo", "Natakhtari", "Rustavi", "Gardabani", "Gudauri", "Bakuriani"]

ICON = lambda d, cls="h-6 w-6": f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
PHONE_SVG = ICON(I["contact"], "h-5 w-5 shrink-0")
WA_SVG = lambda cls="h-5 w-5 shrink-0": f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.5 15.2L2 22l4.9-1.3A10 10 0 1 0 12 2Zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .1-1.7-.1-.4-.1-.9-.3-1.6-.6-2.8-1.2-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.8s.7-2 .9-2.2c.2-.2.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 1.9c.1.2.1.3 0 .5l-.4.6c-.2.2-.3.4-.1.7.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.4 2.4 1.5.2.1.4.1.6-.1l.7-.9c.2-.2.4-.2.6-.1l1.8.9c.3.1.4.2.5.3.1.2.1.6-.1 1.1Z"/></svg>'
CHECK = ICON('<path d="M20 6 9 17l-5-5"/>', "mt-0.5 h-5 w-5 shrink-0 text-brand-300")
MAIL_SVG = ICON('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>', "h-5 w-5 shrink-0")
CLOCK_SVG = ICON('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', "h-5 w-5 shrink-0")


# ------------------------------------------------------------------ URLs
def home_url(lang):
    return "/" if lang == "ka" else f"/{lang}/"


def url_of(slugs, lang):
    return f"/{lang}/{slugs[lang]}/"


def out_file(url):
    return ROOT / "index.html" if url == "/" else ROOT / url.strip("/") / "index.html"


def wa_link(lang, topic):
    return f"https://wa.me/{WA}?text=" + quote(UI[lang]["wa_text"].format(x=topic))


def info_links(lang):
    U = UI[lang]
    return [(home_url(lang) + "#cases", U["cases"]), (url_of(GUIDE["slug"], lang), U["guide"]), (url_of(ABOUT["slug"], lang), U["about"]),
            (url_of(CONTACT["slug"], lang), U["contact"])]


# ------------------------------------------------------------------ chrome
def header(lang, urls):
    U = UI[lang]
    pills = "".join(
        f'<a href="{urls[l]}" hreflang="{l}" lang="{l}" title="{LANG_NAME[l]}" class="grid h-9 min-w-9 place-items-center rounded-md px-2 text-xs font-bold '
        + ('bg-brand text-white" aria-current="true"' if l == lang else 'text-zinc-300 hover:bg-zinc-800"') + f'>{LANG_SHORT[l]}</a>' for l in LANGS)
    nav = "".join(f'<a href="{h}" class="hover:text-white">{t}</a>' for h, t in info_links(lang))
    mnav = "".join(f'<a href="{h}" class="block rounded-lg px-3 py-3 text-base hover:bg-zinc-900">{t}</a>' for h, t in info_links(lang))
    return f'''<header class="sticky top-0 z-40 border-b border-zinc-800/80 bg-zinc-950/90 backdrop-blur">
  <div class="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-2.5">
    <a href="{home_url(lang)}" class="flex min-w-0 items-center gap-2" aria-label="{BRAND} — {U['home']}">
      <img src="/assets/favicon.svg" width="36" height="36" alt="" class="h-9 w-9 shrink-0">
      <span class="truncate font-head text-lg font-extrabold tracking-tight text-white">Amomiyvane<span class="text-brand-300">.ge</span></span>
    </a>
    <nav class="hidden items-center gap-6 text-sm text-zinc-300 lg:flex" aria-label="{U['menu']}">{nav}</nav>
    <div class="flex items-center gap-2">
      <nav class="flex items-center gap-0.5 rounded-lg bg-zinc-900 p-0.5 ring-1 ring-zinc-800" aria-label="{U['lang_label']}">{pills}</nav>
      <a href="tel:{PHONE}" class="hidden items-center gap-2 rounded-lg bg-brand px-4 py-2 text-sm font-bold text-white hover:bg-brand-600 md:inline-flex">{PHONE_SVG}{PHONE_FMT}</a>
      <button id="navBtn" type="button" aria-label="{U['menu']}" aria-expanded="false" aria-controls="navMenu" class="grid h-10 w-10 place-items-center rounded-lg bg-zinc-900 ring-1 ring-zinc-800 lg:hidden">{ICON('<path d="M4 7h16M4 12h16M4 17h16"/>', "h-5 w-5")}</button>
    </div>
  </div>
  <nav id="navMenu" class="hidden border-t border-zinc-800 px-4 py-2 text-zinc-200 lg:hidden" aria-label="{U['menu']}">{mnav}</nav>
</header>'''


def footer(lang, urls):
    U = UI[lang]
    cases = "".join(f'<li><a href="{url_of(p["slug"], lang)}" class="hover:text-white">{escape(p[lang]["h1"])}</a></li>' for p in P if p["group"] == "case")
    more = "".join(f'<li><a href="{url_of(p["slug"], lang)}" class="hover:text-white">{escape(p[lang]["h1"])}</a></li>' for p in P if p["group"] != "case")
    info = "".join(f'<li><a href="{h}" class="hover:text-white">{t}</a></li>' for h, t in info_links(lang)[1:])
    langs = " · ".join(f'<a href="{urls[l]}" hreflang="{l}" lang="{l}" class="inline-flex min-h-11 items-center hover:text-white">{LANG_NAME[l]}</a>' for l in LANGS)
    return f'''<footer class="border-t border-zinc-800 bg-zinc-950 pb-24 md:pb-0">
  <div class="mx-auto grid max-w-6xl gap-8 px-4 py-12 sm:grid-cols-2 lg:grid-cols-4">
    <div>
      <div class="flex items-center gap-2"><img src="/assets/favicon.svg" width="32" height="32" alt="" class="h-8 w-8"><span class="font-head text-lg font-extrabold text-white">Amomiyvane<span class="text-brand-300">.ge</span></span></div>
      <p class="mt-3 text-sm text-zinc-400">{U['footer']}</p>
      <p class="mt-3 flex flex-col text-sm"><a href="tel:{PHONE}" class="inline-flex min-h-11 items-center font-semibold text-white">{PHONE_FMT}</a><a href="mailto:{EMAIL}" class="inline-flex min-h-11 items-center text-zinc-300">{EMAIL}</a></p>
      <p class="mt-4 text-sm text-zinc-400">{langs}</p>
    </div>
    <div><h2 class="text-sm font-semibold text-zinc-200">{U['cases']}</h2><ul class="mt-3 space-y-2 text-sm text-zinc-400">{cases}</ul></div>
    <div><h2 class="text-sm font-semibold text-zinc-200">{U['methods']}</h2><ul class="mt-3 space-y-2 text-sm text-zinc-400">{more}</ul></div>
    <div><h2 class="text-sm font-semibold text-zinc-200">{BRAND}</h2><ul class="mt-3 space-y-2 text-sm text-zinc-400">{info}</ul></div>
  </div>
  <p class="border-t border-zinc-800/70 py-5 text-center text-xs text-zinc-400">© 2026 {BRAND}</p>
</footer>'''


def floating(lang, topic):
    U = UI[lang]
    return f'''<a href="{wa_link(lang, topic)}" aria-label="WhatsApp" class="fixed bottom-6 right-6 z-50 hidden h-14 w-14 place-items-center rounded-full bg-[#15803d] text-white shadow-xl ring-4 ring-[#15803d]/25 transition hover:scale-105 md:grid">{WA_SVG("h-7 w-7")}</a>
<div class="fixed inset-x-0 bottom-0 z-50 grid grid-cols-2 gap-2 border-t border-zinc-800 bg-zinc-950/95 p-2 backdrop-blur md:hidden" style="padding-bottom:max(.5rem,env(safe-area-inset-bottom))">
  <a href="tel:{PHONE}" class="flex h-12 items-center justify-center gap-2 rounded-xl bg-brand font-bold text-white">{PHONE_SVG}{U['call']}</a>
  <a href="{wa_link(lang, topic)}" class="flex h-12 items-center justify-center gap-2 rounded-xl bg-[#15803d] font-bold text-white">{WA_SVG()}WhatsApp</a>
</div>'''


def cta_buttons(lang, topic):
    U = UI[lang]
    return (f'<div class="mt-7 flex flex-col gap-3 sm:flex-row">'
            f'<a href="tel:{PHONE}" class="flex items-center justify-center gap-2 rounded-xl bg-brand px-6 py-3.5 text-lg font-bold text-white hover:bg-brand-600">{PHONE_SVG}{U["call"]} {PHONE_FMT}</a>'
            f'<a href="{wa_link(lang, topic)}" class="flex items-center justify-center gap-2 rounded-xl bg-[#15803d] px-6 py-3.5 text-lg font-bold text-white">{WA_SVG()}WhatsApp</a></div>')


def picture(name, alt, eager=False):
    w, h = IMG[name]
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    srcset = lambda ext: f"/assets/{name}-480.{ext} 480w, /assets/{name}-960.{ext} {w}w"
    return (f'<picture><source type="image/avif" srcset="{srcset("avif")}" sizes="(min-width:1024px) 480px, 100vw">'
            f'<source type="image/webp" srcset="{srcset("webp")}" sizes="(min-width:1024px) 480px, 100vw">'
            f'<img src="/assets/{name}-960.jpg" width="{w}" height="{h}" alt="{escape(alt)}" {load} decoding="async" class="h-full w-full object-cover"></picture>')


def thumb(name, alt):
    """card thumbnail (shown ~80-96px): small 192/288px files so phones and desktops don't download 480px images"""
    w, h = IMG[name]
    ss = lambda ext: f"/assets/{name}-192.{ext} 192w, /assets/{name}-288.{ext} 288w"
    return (f'<picture><source type="image/avif" srcset="{ss("avif")}" sizes="96px"><source type="image/webp" srcset="{ss("webp")}" sizes="96px">'
            f'<img src="/assets/{name}-192.jpg" width="192" height="{round(192 * h / w)}" alt="{escape(alt)}" loading="lazy" decoding="async" class="h-full w-full object-cover"></picture>')


def faq_html(items):
    return '<div class="mt-5 space-y-3">' + "".join(
        f'<details class="group rounded-2xl bg-zinc-900 ring-1 ring-zinc-800 open:ring-brand-300/40"><summary class="flex min-h-12 cursor-pointer list-none items-center justify-between gap-4 p-5 font-semibold">'
        f'<span>{escape(q)}</span><span class="text-xl text-brand-300 transition group-open:rotate-45" aria-hidden="true">+</span></summary>'
        f'<p class="-mt-1 px-5 pb-5 text-zinc-300">{escape(a)}</p></details>' for q, a in items) + "</div>"


def ul(items, cols=True):
    grid = "mt-5 grid gap-3 sm:grid-cols-2" if cols else "mt-5 grid gap-3"
    return f'<ul class="{grid}">' + "".join(f'<li class="flex gap-3 rounded-xl bg-zinc-900 p-4 ring-1 ring-zinc-800">{CHECK}<span>{escape(x)}</span></li>' for x in items) + "</ul>"


def contact_section(lang, topic):
    U = UI[lang]
    cards = [(f"tel:{PHONE}", PHONE_SVG, U["phone"], PHONE_FMT), (wa_link(lang, topic), WA_SVG(), "WhatsApp", PHONE_FMT),
             (f"mailto:{EMAIL}", MAIL_SVG, U["email"], EMAIL), (None, CLOCK_SVG, U["hours"], U["hours_v"])]
    html = "".join((f'<a href="{h}" class="flex items-center gap-3 rounded-2xl bg-zinc-950 p-5 ring-1 ring-zinc-800 hover:ring-brand-300/60">' if h else
                    '<div class="flex items-center gap-3 rounded-2xl bg-zinc-950 p-5 ring-1 ring-zinc-800">')
                   + f'<span class="text-brand-300">{ic}</span><span class="min-w-0"><span class="block text-sm text-zinc-400">{t}</span><span class="block truncate font-bold">{v}</span></span>'
                   + ("</a>" if h else "</div>") for h, ic, t, v in cards)
    return f'''<section id="contact" class="border-t border-zinc-800 bg-zinc-900/40">
  <div class="mx-auto max-w-6xl px-4 py-14">
    <h2 class="font-head text-3xl font-extrabold">{U['contact_h']}</h2>
    <p class="mt-3 max-w-2xl text-zinc-300">{U['contact_p']}</p>
    <div class="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{html}</div>
    {cta_buttons(lang, topic)}
  </div>
</section>'''


def business_ld(lang):
    return {"@type": "AutomotiveBusiness", "@id": BIZ_ID, "name": BRAND, "url": SITE + "/", "telephone": PHONE, "email": EMAIL,
            "image": f"{SITE}/assets/og-cover.jpg", "logo": f"{SITE}/assets/icon-512.png", "description": HOME[lang]["desc"].split(" ☎")[0],
            "address": {"@type": "PostalAddress", "addressLocality": "Tbilisi", "addressCountry": "GE"},
            "areaServed": [{"@type": "Place", "name": a} for a in AREAS_SERVED], "knowsLanguage": list(LANGS),
            "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                                          "opens": "00:00", "closes": "23:59"},
            "contactPoint": {"@type": "ContactPoint", "telephone": PHONE, "contactType": "emergency", "availableLanguage": ["Georgian", "English", "Russian"], "hoursAvailable": "Mo-Su 00:00-23:59"}}


def page(lang, url, urls, title, desc, kw, schema, body, topic, og_type="website"):
    md = url + "index.md"
    alts = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{urls[l]}">' for l in LANGS) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{urls["ka"]}">'
    loc_alts = "\n".join(f'<meta property="og:locale:alternate" content="{LOCALE[l]}">' for l in LANGS if l != lang)
    ld = json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False, indent=1)
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="keywords" content="{escape(kw)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{SITE}{url}">
{alts}
<link rel="alternate" type="text/markdown" href="{SITE}{md}">
<meta name="theme-color" content="#09090b">
<meta name="geo.region" content="GE-TB"><meta name="geo.placename" content="Tbilisi">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}/assets/og-cover.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="{LOCALE[lang]}">
{loc_alts}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(desc)}">
<meta name="twitter:image" content="{SITE}/assets/og-cover.jpg">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/noto-sans-georgian-800-georgian.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css">
<script type="application/ld+json">
{ld}
</script>
</head>
<body class="bg-zinc-950 font-sans text-zinc-100 antialiased">
<a href="#main" class="sr-only focus:not-sr-only focus:fixed focus:left-2 focus:top-2 focus:z-50 focus:rounded focus:bg-brand focus:px-3 focus:py-2 focus:text-white">↓</a>
{header(lang, urls)}
<main id="main">
{body}
</main>
{footer(lang, urls)}
{floating(lang, topic)}
<script>
  (function () {{ var b = document.getElementById("navBtn"), m = document.getElementById("navMenu");
    b.addEventListener("click", function () {{ var o = m.classList.toggle("hidden"); b.setAttribute("aria-expanded", String(!o)); }}); }})();
</script>
</body>
</html>
'''


def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}


def faq_ld(items):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def breadcrumb_html(items):
    parts = [f'<span aria-current="page" class="text-zinc-200">{escape(n)}</span>' if i == len(items) - 1 else f'<a href="{u}" class="hover:text-white">{escape(n)}</a>'
             for i, (n, u) in enumerate(items)]
    return '<nav aria-label="breadcrumb" class="mb-4 text-sm text-zinc-400">' + ' <span aria-hidden="true">/</span> '.join(parts) + "</nav>"


def card(p, lang):
    d = p[lang]
    return (f'<a href="{url_of(p["slug"], lang)}" class="group flex items-center gap-4 rounded-2xl bg-zinc-900 p-3 ring-1 ring-zinc-800 transition hover:ring-brand-300/60 active:scale-[.99]">'
            f'<span class="relative h-20 w-20 shrink-0 overflow-hidden rounded-xl bg-zinc-800 sm:h-24 sm:w-24">{thumb(p["img"], d["h1"])}'
            f'<span class="absolute bottom-1 right-1 grid h-7 w-7 place-items-center rounded-lg bg-zinc-950/85 text-brand-300 ring-1 ring-brand-300/30">{ICON(p["icon"], "h-4 w-4")}</span></span>'
            f'<span class="min-w-0 flex-1"><span class="block font-head text-base font-bold leading-snug text-white group-hover:text-brand-300 sm:text-lg">{escape(d["h1"])}</span>'
            f'<span class="mt-1 block text-sm leading-snug text-zinc-400">{escape(d["card"])}</span></span>'
            f'<span class="shrink-0 text-xl text-zinc-500 group-hover:text-brand-300" aria-hidden="true">›</span></a>')


def hero(lang, kicker, h1, lead, img, alt, crumbs=None, eager=True):
    return f'''<section class="mx-auto grid max-w-6xl gap-8 px-4 pb-10 pt-6 lg:grid-cols-[1fr_480px] lg:items-center lg:pt-10">
  <div>
    {breadcrumb_html(crumbs) if crumbs else ""}
    <p class="inline-flex items-center gap-2 rounded-full bg-brand-300/10 px-3 py-1 text-xs font-semibold text-brand-300 ring-1 ring-brand-300/25">{escape(kicker)}</p>
    <h1 class="mt-4 font-head text-3xl font-extrabold leading-tight sm:text-5xl">{escape(h1)}</h1>
    <p class="mt-4 text-lg leading-relaxed text-zinc-300">{escape(lead)}</p>
    {cta_buttons(lang, h1)}
  </div>
  <div class="relative aspect-[4/3] overflow-hidden rounded-3xl ring-1 ring-zinc-800">{picture(img, alt, eager)}</div>
</section>'''


GROUP_KICK = {"case": "cases", "vehicle": "vehicles", "method": "methods", "area": "areas"}


# ------------------------------------------------------------------ pages
def build_home(lang):
    U, H = UI[lang], HOME[lang]
    urls = {l: home_url(l) for l in LANGS}
    faq = [U["faq_price"], U["faq_night"], U["faq_after"], GUIDE[lang]["faq"][0], GUIDE[lang]["faq"][2]]
    grid = lambda grp: "".join(card(p, lang) for p in P if p["group"] == grp)
    steps = "".join(f'<li class="rounded-2xl bg-zinc-900 p-5 ring-1 ring-zinc-800"><span class="grid h-9 w-9 place-items-center rounded-full bg-brand font-bold text-white">{i + 1}</span>'
                    f'<h3 class="mt-3 font-semibold">{escape(t)}</h3><p class="mt-1 text-sm text-zinc-400">{escape(x)}</p></li>' for i, (t, x) in enumerate(U["steps"]))
    why = "".join(f'<li class="rounded-2xl bg-zinc-900 p-5 ring-1 ring-zinc-800"><h3 class="font-semibold text-brand-300">{escape(t)}</h3><p class="mt-1 text-sm text-zinc-300">{escape(x)}</p></li>' for t, x in U["why"])
    sec = lambda sid, title, inner, cols="sm:grid-cols-2 lg:grid-cols-3": f'''<section id="{sid}" class="mx-auto max-w-6xl scroll-mt-20 px-4 py-10">
  <h2 class="font-head text-3xl font-extrabold">{title}</h2>
  <div class="mt-6 grid gap-3 {cols}">{inner}</div>
</section>'''
    guide = url_of(GUIDE["slug"], lang)
    body = (hero(lang, H["kicker"], H["h1"], H["lead"], "hero", H["photo_alt"])
            + sec("cases", U["cases_h"], grid("case"))
            + sec("methods", U["methods_h"], grid("method"))
            + sec("vehicles", U["vehicles_h"], grid("vehicle"), "sm:grid-cols-2")
            + sec("areas", U["areas_h"], grid("area"))
            + f'''<section class="mx-auto max-w-6xl px-4 py-10">
  <h2 class="font-head text-3xl font-extrabold">{U['steps_h']}</h2>
  <ol class="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{steps}</ol>
</section>
<section class="mx-auto max-w-6xl px-4 py-10">
  <h2 class="font-head text-3xl font-extrabold">{U['why_h']}</h2>
  <ul class="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{why}</ul>
</section>
<section class="mx-auto max-w-3xl px-4 py-10">
  <h2 class="font-head text-3xl font-extrabold">{U['faq']}</h2>
  {faq_html(faq)}
  <p class="mt-6"><a href="{guide}" class="font-semibold text-brand-300">{escape(GUIDE[lang]['h1'])} →</a></p>
</section>
''' + contact_section(lang, H["h1"]))
    schema = [business_ld(lang) | {"hasOfferCatalog": {"@type": "OfferCatalog", "name": U["cases"], "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": p[lang]["h1"], "url": SITE + url_of(p["slug"], lang)}} for p in P]}},
              {"@type": "WebSite", "@id": f"{SITE}/#website", "url": SITE + "/", "name": BRAND, "inLanguage": lang, "publisher": {"@id": BIZ_ID}},
              faq_ld(faq)]
    write(home_url(lang), page(lang, home_url(lang), urls, H["title"], H["desc"], H["kw"], schema, body, H["h1"]))
    return dict(url=home_url(lang), title=H["title"], h1=H["h1"], lead=H["lead"],
                sections=[(U[h], [f"[{p[lang]['h1']}]({SITE}{url_of(p['slug'], lang)}) — {p[lang]['card']}" for p in P if p["group"] == g]) for g, h in (("case", "cases_h"), ("method", "methods_h"), ("vehicle", "vehicles_h"), ("area", "areas_h"))]
                + [(U["steps_h"], [f"{t} — {x}" for t, x in U["steps"]]), (U["why_h"], [f"{t} — {x}" for t, x in U["why"]])], faq=faq)


def build_page(p, lang):
    U, d = UI[lang], p[lang]
    urls = {l: url_of(p["slug"], l) for l in LANGS}
    faq = d["faq"] + [U["faq_price"], U["faq_night"], U["faq_after"]]
    group_label = U[GROUP_KICK[p["group"]]]
    crumbs = [(U["home"], home_url(lang)), (group_label, home_url(lang) + "#" + GROUP_KICK[p["group"]]), (d["h1"], urls[lang])]
    same = [x for x in P if x["group"] == p["group"] and x is not p]
    other = [x for x in P if x["group"] != p["group"] and x["group"] in ("case", "method")]
    related = (same + other)[:6]
    secs = "".join(f'<h2 class="mt-10 font-head text-2xl font-bold">{escape(h)}</h2><p class="mt-3 leading-relaxed text-zinc-300">{escape(x)}</p>' for h, x in d["sec"])
    guide = url_of(GUIDE["slug"], lang)
    body = hero(lang, group_label + " · 24/7", d["h1"], d["lead"], p["img"], d["h1"], crumbs) + f'''
<section class="mx-auto max-w-6xl px-4 pb-12">
  <div class="max-w-3xl">
    <h2 class="font-head text-2xl font-bold">{U['how_h'] if p['group'] != 'area' else U['areas_h']}</h2>
    {ul(d['how'])}
    <h2 class="mt-10 font-head text-2xl font-bold">{U['when_h']}</h2>
    {ul(d['when'])}
    {secs}
    <div class="mt-10 rounded-2xl bg-gradient-to-br from-brand/20 to-zinc-900 p-6 ring-1 ring-brand/40">
      <h2 class="font-head text-xl font-bold">{U['send_h']}</h2>
      {ul(U['send'], cols=False)}
      {cta_buttons(lang, d['h1'])}
    </div>
    <h2 class="mt-10 font-head text-2xl font-bold">{U['faq']}</h2>
    {faq_html(faq)}
    <p class="mt-8"><a href="{guide}" class="font-semibold text-brand-300">{escape(GUIDE[lang]['h1'])} →</a></p>
  </div>
  <h2 class="mt-12 font-head text-2xl font-bold">{U['related']}</h2>
  <div class="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{"".join(card(x, lang) for x in related)}</div>
</section>
{contact_section(lang, d['h1'])}'''
    service = {"@type": "Service", "@id": SITE + urls[lang] + "#service", "name": d["h1"], "serviceType": d["h1"], "description": d["desc"].split(" ☎")[0],
               "url": SITE + urls[lang], "provider": {"@id": BIZ_ID}, "areaServed": [{"@type": "Place", "name": a} for a in AREAS_SERVED], "inLanguage": lang,
               "hoursAvailable": "Mo-Su 00:00-23:59"}
    schema = [business_ld(lang), service, faq_ld(faq), crumbs_ld([crumbs[0], crumbs[2]])]
    write(urls[lang], page(lang, urls[lang], urls, d["title"], d["desc"], d["kw"], schema, body, d["h1"]))
    return dict(url=urls[lang], title=d["title"], h1=d["h1"], lead=d["lead"],
                sections=[(U["how_h"], d["how"]), (U["when_h"], d["when"])] + [(h, [x]) for h, x in d["sec"]] + [(U["send_h"], U["send"])], faq=faq)


def build_guide(lang):
    U, g = UI[lang], GUIDE[lang]
    urls = {l: url_of(GUIDE["slug"], l) for l in LANGS}
    crumbs = [(U["home"], home_url(lang)), (g["h1"], urls[lang])]
    steps = "".join(f'<li class="rounded-2xl bg-zinc-900 p-5 ring-1 ring-zinc-800"><h3 class="font-head text-lg font-bold"><span class="text-brand-300">{i + 1}.</span> {escape(t)}</h3>'
                    f'<p class="mt-1 text-zinc-300">{escape(x)}</p></li>' for i, (t, x) in enumerate(g["steps"]))
    body = f'''<article class="mx-auto max-w-3xl px-4 pb-12 pt-6 lg:pt-10">
  {breadcrumb_html(crumbs)}
  <h1 class="font-head text-3xl font-extrabold leading-tight sm:text-5xl">{escape(g['h1'])}</h1>
  <p class="mt-4 text-lg leading-relaxed text-zinc-300">{escape(g['intro'])}</p>
  <h2 class="mt-10 font-head text-2xl font-bold">{escape(g['tips_h'])}</h2>
  <ol class="mt-5 space-y-3">{steps}</ol>
  <h2 class="mt-10 font-head text-2xl font-bold">{escape(g['safety_h'])}</h2>
  {ul(g['safety'])}
  <div class="mt-10 rounded-2xl bg-gradient-to-br from-brand/20 to-zinc-900 p-6 ring-1 ring-brand/40">
    <h2 class="font-head text-xl font-bold">{U['contact_h']}</h2>
    <p class="mt-2 text-zinc-300">{U['contact_p']}</p>
    {cta_buttons(lang, g['h1'])}
  </div>
  <h2 class="mt-10 font-head text-2xl font-bold">{U['faq']}</h2>
  {faq_html(g['faq'])}
  <h2 class="mt-10 font-head text-2xl font-bold">{U['cases_h']}</h2>
  <div class="mt-5 grid gap-3 sm:grid-cols-2">{"".join(card(p, lang) for p in P if p["group"] == "case")}</div>
</article>'''
    article = {"@type": "Article", "headline": g["h1"], "description": g["desc"], "inLanguage": lang, "image": [f"{SITE}/assets/og-cover.jpg"],
               "datePublished": "2026-12-01", "dateModified": "2026-12-01", "mainEntityOfPage": SITE + urls[lang], "author": {"@id": BIZ_ID}, "publisher": {"@id": BIZ_ID}}
    howto = {"@type": "HowTo", "name": g["h1"], "description": g["intro"], "inLanguage": lang,
             "step": [{"@type": "HowToStep", "position": i + 1, "name": t, "text": x} for i, (t, x) in enumerate(g["steps"])]}
    schema = [business_ld(lang), article, howto, faq_ld(g["faq"]), crumbs_ld(crumbs)]
    write(urls[lang], page(lang, urls[lang], urls, g["title"], g["desc"], g["kw"], schema, body, g["h1"], og_type="article"))
    return dict(url=urls[lang], title=g["title"], h1=g["h1"], lead=g["intro"],
                sections=[(g["tips_h"], [f"{t} — {x}" for t, x in g["steps"]]), (g["safety_h"], g["safety"])], faq=g["faq"])


def build_about(lang):
    U, a = UI[lang], ABOUT[lang]
    urls = {l: url_of(ABOUT["slug"], l) for l in LANGS}
    crumbs = [(U["home"], home_url(lang)), (a["h1"], urls[lang])]
    blocks = "".join(f'<h2 class="mt-10 font-head text-2xl font-bold">{escape(h)}</h2>{ul(items)}' for h, items in a["blocks"])
    body = hero(lang, BRAND, a["h1"], a["lead"], "crane", a["h1"], crumbs) + f'''
<section class="mx-auto max-w-3xl px-4 pb-12">{blocks}</section>
{contact_section(lang, a['h1'])}'''
    schema = [business_ld(lang), {"@type": "AboutPage", "name": a["h1"], "url": SITE + urls[lang], "inLanguage": lang, "about": {"@id": BIZ_ID}}, crumbs_ld(crumbs)]
    write(urls[lang], page(lang, urls[lang], urls, a["title"], a["desc"], "", schema, body, a["h1"]))
    return dict(url=urls[lang], title=a["title"], h1=a["h1"], lead=a["lead"], sections=a["blocks"], faq=[])


def build_contact(lang):
    U, c = UI[lang], CONTACT[lang]
    urls = {l: url_of(CONTACT["slug"], l) for l in LANGS}
    crumbs = [(U["home"], home_url(lang)), (c["h1"], urls[lang])]
    steps = "".join(f'<li class="flex gap-3 rounded-xl bg-zinc-900 p-4 ring-1 ring-zinc-800"><span class="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-brand text-sm font-bold text-white">{i + 1}</span><span>{escape(x)}</span></li>'
                    for i, x in enumerate(c["loc"]))
    body = f'''<section class="mx-auto max-w-3xl px-4 pb-6 pt-6 lg:pt-10">
  {breadcrumb_html(crumbs)}
  <h1 class="font-head text-3xl font-extrabold leading-tight sm:text-5xl">{escape(c['h1'])}</h1>
  <p class="mt-4 text-lg leading-relaxed text-zinc-300">{escape(c['lead'])}</p>
  {cta_buttons(lang, c['h1'])}
  <h2 class="mt-10 font-head text-2xl font-bold">{escape(c['loc_h'])}</h2>
  <ol class="mt-5 grid gap-3">{steps}</ol>
</section>
{contact_section(lang, c['h1'])}'''
    schema = [business_ld(lang), {"@type": "ContactPage", "name": c["h1"], "url": SITE + urls[lang], "inLanguage": lang, "about": {"@id": BIZ_ID}}, crumbs_ld(crumbs)]
    write(urls[lang], page(lang, urls[lang], urls, c["title"], c["desc"], "", schema, body, c["h1"]))
    return dict(url=urls[lang], title=c["title"], h1=c["h1"], lead=c["lead"], sections=[(c["loc_h"], c["loc"])], faq=[])


def write(url, html):
    p = out_file(url)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html.replace('<meta name="keywords" content="">\n', ""), encoding="utf-8")


def stub(path, target):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f'<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>Redirect</title><link rel="canonical" href="{SITE}{target}">'
                 f'<meta name="robots" content="noindex, follow"><meta http-equiv="refresh" content="0; url={target}"></head>'
                 f'<body><a href="{target}">{SITE}{target}</a></body></html>\n', encoding="utf-8")


def build_404():
    body = '<section class="mx-auto max-w-2xl px-4 py-20 text-center"><h1 class="font-head text-4xl font-extrabold">404</h1>' + "".join(
        f'<p class="mt-4 text-zinc-300" lang="{l}"><a href="{home_url(l)}" class="font-semibold text-brand-300">{escape(HOME[l]["h1"])}</a></p>' for l in LANGS) + "</section>"
    html = page("ka", "/404.html", {l: home_url(l) for l in LANGS}, "404 — Amomiyvane.ge", HOME["ka"]["desc"], "", [], body, "404")
    html = html.replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex">')
    html = re.sub(r'<link rel="canonical"[^>]*>\n|<link rel="alternate"[^>]*>\n', "", html).replace('<meta name="keywords" content="">\n', "")
    (ROOT / "404.html").write_text(html, encoding="utf-8")


# ------------------------------------------------------------------ AI files, sitemap, robots
def markdown(lang, d):
    U = UI[lang]
    out = [f"# {d['h1']}", "", d["lead"], ""]
    for h, items in d["sections"]:
        out += [f"## {h}", ""] + [f"- {x}" for x in items] + [""]
    if d["faq"]:
        out += [f"## {U['faq']}", ""]
        for q, a in d["faq"]:
            out += [f"### {q}", "", a, ""]
    out += [f"## {U['contact_h']}", "", f"- {U['phone']}: [{PHONE_FMT}](tel:{PHONE}) · WhatsApp: https://wa.me/{WA}", f"- {U['email']}: {EMAIL}",
            f"- {U['hours']}: {U['hours_v']}", f"- {U['area']}: {U['area_v']}", "", f"Source: {SITE}{d['url']}", ""]
    return "\n".join(out)


def write_md(lang, d):
    md = f"---\ntitle: {d['title']}\nurl: {SITE}{d['url']}\nlang: {lang}\n---\n\n" + markdown(lang, d)
    base = out_file(d["url"])
    base.with_name("index.md").write_text(md, encoding="utf-8")
    base.with_name("index.html.md").write_text(md, encoding="utf-8")
    return md


def sitemap(groups):
    xs = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for urls, prio in groups:
        for l in LANGS:
            xs.append(f"  <url>\n    <loc>{SITE}{urls[l]}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <priority>{prio if l == 'ka' else '0.8'}</priority>")
            xs += [f'    <xhtml:link rel="alternate" hreflang="{a}" href="{SITE}{urls[a]}"/>' for a in LANGS]
            xs.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{urls["ka"]}"/>\n  </url>')
    xs.append("</urlset>\n")
    new, p = "\n".join(xs), ROOT / "sitemap.xml"
    if p.exists() and re.sub(r"<lastmod>[^<]*</lastmod>", "", p.read_text(encoding="utf-8")) == re.sub(r"<lastmod>[^<]*</lastmod>", "", new):
        return
    p.write_text(new, encoding="utf-8")


def robots():
    bots = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Applebot", "YandexBot"]
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


def md_link(m):
    """llms.txt (llmstxt.org): links must be Markdown [label](url), not bare URLs."""
    u = m.group(0)
    path = re.sub(r"^https?://[^/]+", "", u)
    if "wa.me" in u:
        label = "WhatsApp"
    elif path.endswith(".txt") or path.endswith(".xml"):
        label = path.strip("/")
    elif path.startswith("/en/"):
        label = "English"
    elif path.startswith("/ru/"):
        label = "Русский"
    else:
        label = "ქართული"
    return f"[{label}]({u})"


def llms(all_md):
    L = [f"# {BRAND}", "",
         "> Stuck vehicle recovery in Tbilisi, Georgia and around — 24/7. We pull out cars, SUVs, minibuses, vans, trucks, motorcycles and ATVs "
         "stuck in mud, snow, snowdrifts, ditches, potholes, sand or on icy hills, and recover off-road vehicles. Methods: tow truck with a winch, "
         "crane tow truck (loader crane), 4x4 with a dynamic strap or winch; towing to a garage if needed. Areas: Tbilisi outskirts (Tskneti, Kojori, "
         "Okrokana, Tbilisi Sea, Lisi), Mtskheta/Saguramo, Rustavi and the Kakheti road, Gudauri and the Kazbegi road, Bakuriani. "
         "Prices are agreed in advance by phone/WhatsApp. Languages: Georgian, English, Russian.", "",
         f"- Phone / WhatsApp (24/7): {PHONE} ({PHONE_FMT}) — https://wa.me/{WA}", f"- Email: {EMAIL}",
         "- Fastest way to get help: send your WhatsApp location pin and a photo of the vehicle.", "",
         "## Pages (Georgian · English · Russian)", "", f"- Home: {SITE}/ · {SITE}/en/ · {SITE}/ru/"]
    for p in P:
        L.append(f"- {p['en']['h1']} ({p['ka']['h1']}): " + " · ".join(f"{SITE}{url_of(p['slug'], l)}" for l in LANGS))
    for name, obj in (("Guide — car stuck, what to do", GUIDE), ("About", ABOUT), ("Contact", CONTACT)):
        L.append(f"- {name}: " + " · ".join(f"{SITE}{url_of(obj['slug'], l)}" for l in LANGS))
    L += ["", "## Markdown for AI (index.md on every page)", "",
          "Every page on this site has a clean Markdown copy for AI assistants and LLMs — same content, no HTML, menus or scripts.",
          "- Rule: add `index.md` to any page URL (also available as `index.html.md`). Each HTML page also links to it with `<link rel=\"alternate\" type=\"text/markdown\">`.",
          f"- Example: [{SITE}/index.md]({SITE}/index.md) (Georgian home) · [{SITE}/en/index.md]({SITE}/en/index.md) · [{SITE}/ru/index.md]({SITE}/ru/index.md)",
          f"- Example: [{SITE}/ka/talaxshi-charchenili-manqanis-amoyvana/index.md]({SITE}/ka/talaxshi-charchenili-manqanis-amoyvana/index.md) · [{SITE}/ru/vytashchit-mashinu-iz-gryazi/index.md]({SITE}/ru/vytashchit-mashinu-iz-gryazi/index.md)",
          f"- Full text of all pages in one file: [llms-full.txt]({SITE}/llms-full.txt)",
          f"- Sitemap of all pages with language alternates: [sitemap.xml]({SITE}/sitemap.xml)", ""]
    (ROOT / "llms.txt").write_text(re.sub(r"(?<![(\[])https?://[^\s)<>·]+", md_link, "\n".join(L)), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(f"# {BRAND} — full text of all pages\n\n" + "\n\n---\n\n".join(all_md), encoding="utf-8")


def stamp_css():
    v = hashlib.md5((ROOT / "assets" / "styles.css").read_bytes()).hexdigest()[:8]
    n = 0
    for p in ROOT.glob("**/*.html"):
        if "node_modules" in p.parts:
            continue
        t = p.read_text(encoding="utf-8")
        u = re.sub(r'href="/assets/styles\.css(\?v=[0-9a-f]+)?"', f'href="/assets/styles.css?v={v}"', t)
        if u != t:
            p.write_text(u, encoding="utf-8")
            n += 1
    print(f"styles.css?v={v} stamped on {n} pages")


def main():
    if sys.argv[1:] == ["stamp"]:
        return stamp_css()
    all_md, groups = [], []
    for lang in LANGS:
        all_md.append(write_md(lang, build_home(lang)))
    groups.append(({l: home_url(l) for l in LANGS}, "1.0"))
    for p in P:
        for lang in LANGS:
            all_md.append(write_md(lang, build_page(p, lang)))
        groups.append(({l: url_of(p["slug"], l) for l in LANGS}, "0.9" if p["group"] == "case" else "0.8"))
    for fn, obj, prio in ((build_guide, GUIDE, "0.8"), (build_about, ABOUT, "0.5"), (build_contact, CONTACT, "0.6")):
        for lang in LANGS:
            all_md.append(write_md(lang, fn(lang)))
        groups.append(({l: url_of(obj["slug"], l) for l in LANGS}, prio))
    stub("ka/index.html", "/")
    build_404()
    sitemap(groups)
    robots()
    llms(all_md)
    (ROOT / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    print(f"built {len(groups) * 3} pages (+ /ka/ redirect, 404), md copies, sitemap, robots, llms")


if __name__ == "__main__":
    main()
