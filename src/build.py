"""Builds the NAQRA documentation site from src/content/{ar,en}/*.html.

Each content file is an HTML fragment. The first <p class="lead"> becomes the page lead
(unless the page opens with a hero). Headings h2/h3 must carry an id; they feed the
table of contents and the local search index. Ids are shared between languages so the
language switch keeps the reader on the same section.

Macros:
  [[shot:NAME|Caption]]   genuine screenshot assets/screenshots/NAME-<lang>.webp
  [[shot@REV:NAME|Caption]] same, captured from theme build REV; labelled with that revision
                           (a revision in EQUIVALENT_REVS is labelled runtime-equivalent, others earlier build)
  [[shots]] ... [[/shots]] puts several shots side by side
  [[pending:Reason]]      honest placeholder where no verified screenshot exists yet

The build fails on a missing image, a broken internal link or a duplicate id.

usage: python src/build.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "src" / "content"
SHOTS = ROOT / "assets" / "screenshots"

PAGES = [
    ("index", "مقدمة", "Introduction"),
    ("getting-started", "البدء السريع", "Getting started"),
    ("installation", "التثبيت والإعداد", "Installation and configuration"),
    ("identity", "هوية المتجر والألوان والشعارات", "Store identity, colours and logos"),
    ("header", "رأس الصفحة والتنقل", "Header and navigation"),
    ("homepage", "إعداد الصفحة الرئيسية", "Homepage configuration"),
    ("products", "صفحات المنتجات والتصنيفات", "Product and category pages"),
    ("digital-products", "إعداد المنتجات الرقمية", "Digital-product configuration"),
    ("cart", "السلة والشراء", "Cart and purchasing"),
    ("footer", "التذييل وطرق الدفع وشارات الثقة", "Footer, payment methods and trust badges"),
    ("blog", "المدونة", "Blog"),
    ("mobile", "تجربة الجوال", "Mobile experience"),
    ("faq", "الأسئلة الشائعة", "FAQ"),
    ("troubleshooting", "حل المشكلات", "Troubleshooting"),
    ("support", "الدعم", "Support"),
]

UI = {
    "ar": {
        "dir": "rtl",
        "site": "توثيق ثيم نقرة",
        "brand": "نقرة",
        "brand_sub": "التوثيق",
        "skip": "تخطي إلى المحتوى",
        "menu": "فتح قائمة الأقسام",
        "close": "إغلاق القائمة",
        "nav": "أقسام التوثيق",
        "sections": "الأقسام",
        "search": "ابحث في التوثيق",
        "search_label": "البحث في التوثيق",
        "search_placeholder": "ابحث عن إعداد أو مكوّن أو مشكلة…",
        "search_close": "إغلاق",
        "search_keys": ["<kbd>↑</kbd> <kbd>↓</kbd> للتنقل", "<kbd>Enter</kbd> للفتح", "<kbd>Esc</kbd> للإغلاق"],
        "toc": "في هذه الصفحة",
        "prev": "السابق",
        "next": "التالي",
        "section": "القسم",
        "home": "التوثيق",
        "other": "en",
        "other_short": "EN",
        "other_long": "English",
        "anchor": "رابط مباشر لهذا الجزء",
        "theme": "تبديل الوضع الفاتح والداكن",
        "pending": "لقطة الشاشة غير متاحة بعد",
        "open_full": "فتح الصورة بالحجم الكامل",
        "hist_tag": "من إصدار سابق ({rev})",
        "hist_title": "التُقطت من إصدار سابق من الثيم ({rev})، وليس من الإصدار المعتمد",
        "eq_tag": "إصدار مكافئ ({rev})",
        "eq_title": "التُقطت من الإصدار السابق مباشرة للإصدار النهائي ({rev})، ولا يختلف عنه إلا في ملف اختبار آلي",
        "note": "<strong>عن هذا الدليل:</strong> يوثّق الإصدار المعتمد من نقرة. وحيث لا تتوفر لقطة حقيقية لمكوّن، يوضّح الدليل السبب بدل عرض مثال مُختلَق.",
        "foot_left": "توثيق ثيم نقرة لمتاجر سلة",
        "foot_support": "الدعم الرسمي",
        "lang_name": "العربية",
    },
    "en": {
        "dir": "ltr",
        "site": "NAQRA theme documentation",
        "brand": "NAQRA",
        "brand_sub": "Docs",
        "skip": "Skip to content",
        "menu": "Open the section menu",
        "close": "Close the menu",
        "nav": "Documentation sections",
        "sections": "Sections",
        "search": "Search the docs",
        "search_label": "Search the documentation",
        "search_placeholder": "Search a setting, component or problem…",
        "search_close": "Close",
        "search_keys": ["<kbd>↑</kbd> <kbd>↓</kbd> to move", "<kbd>Enter</kbd> to open", "<kbd>Esc</kbd> to close"],
        "toc": "On this page",
        "prev": "Previous",
        "next": "Next",
        "section": "Section",
        "home": "Docs",
        "other": "ar",
        "other_short": "ع",
        "other_long": "العربية",
        "anchor": "Direct link to this part",
        "theme": "Toggle light and dark mode",
        "pending": "Screenshot not available yet",
        "open_full": "Open the full-size image",
        "hist_tag": "Earlier build ({rev})",
        "hist_title": "Captured from an earlier theme build ({rev}), not from the approved release",
        "eq_tag": "Equivalent build ({rev})",
        "eq_title": "Captured on the build just before the final release ({rev}); the two differ only in an automated test file",
        "note": "<strong>About this guide:</strong> it documents the approved NAQRA release. Where no genuine screenshot of a component exists, the guide says why instead of showing an invented example.",
        "foot_left": "NAQRA theme documentation for Salla stores",
        "foot_support": "Official support",
        "lang_name": "English",
    },
}

SUPPORT_URL = "https://actechsit.com/#support"
TELEGRAM_URL = "https://t.me/Codester2"
RESERVED_IDS = {"content", "sidebar", "site-search", "site-search-results"}

ICON_MENU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
ICON_CLOSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
ICON_SEARCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'
ICON_GLOBE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>'
ICON_MOON = '<svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
ICON_SUN = '<svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
ICON_IMAGE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/></svg>'

THEME_BOOT = (
    "<script>(function(){var d=document.documentElement;try{var t=localStorage.getItem('naqra-docs-theme');"
    "if(t!=='dark'&&t!=='light'){t=window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}"
    "d.setAttribute('data-theme',t)}catch(e){d.setAttribute('data-theme','light')}})();</script>"
)

errors: list[str] = []


def strip_tags(s: str) -> str:
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


# Captures from the immediate parent of the final release; only a test file changed after it.
EQUIVALENT_REVS = {"a8baae4"}


def shot(lang: str, name: str, caption: str, rev: str = "") -> str:
    rel = f"{name}-{lang}.webp"
    path = SHOTS / rel
    if not path.exists():
        errors.append(f"[{lang}] missing screenshot {rel}")
        return ""
    w, h = Image.open(path).size
    u = UI[lang]
    phone = " phone" if name.startswith("mobile-") else ""
    kind = "eq" if rev in EQUIVALENT_REVS else "hist"
    tag = (
        f'<span class="sync-tag sync-tag--{kind}" title="{u[kind + "_title"].format(rev=rev)}">{u[kind + "_tag"].format(rev=rev)}</span>'
        if rev else ""
    )
    return (
        f'<figure class="shot{phone}" data-sync="{("runtime-equivalent-" if kind == "eq" else "historical-") + rev if rev else "final-release"}">'
        f'<a href="../assets/screenshots/{rel}" title="{u["open_full"]}">'
        f'<img src="../assets/screenshots/{rel}" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{html.escape(caption)}"></a>'
        f'<figcaption><span>{caption}</span>{tag}</figcaption></figure>'
    )


def pending(lang: str, reason: str) -> str:
    return (
        f'<div class="shot-pending" role="note">{ICON_IMAGE}<div><strong>{UI[lang]["pending"]}</strong>{reason}</div></div>'
    )


def expand(lang: str, body: str) -> str:
    body = re.sub(
        r"\[\[shot(?:@([0-9a-f]{7,40}))?:([a-z0-9-]+)\|(.*?)\]\]",
        lambda m: shot(lang, m.group(2), m.group(3), m.group(1) or ""),
        body,
        flags=re.S,
    )
    body = re.sub(r"\[\[pending:(.*?)\]\]", lambda m: pending(lang, m.group(1)), body, flags=re.S)
    body = body.replace("[[shots]]", '<div class="shots-row">').replace("[[/shots]]", "</div>")
    # every table scrolls on its own on small screens
    body = re.sub(
        r"<table>",
        lambda m: f'<div class="table-wrap" role="region" tabindex="0" aria-label="{"جدول" if lang == "ar" else "Table"}"><table>',
        body,
    )
    body = body.replace("</table>", "</table></div>")
    # anchor links on headings
    def anchor(m: re.Match) -> str:
        lvl, hid, inner = m.group(1), m.group(2), m.group(3)
        return f'<h{lvl} id="{hid}">{inner}<a class="anchor" href="#{hid}" aria-label="{UI[lang]["anchor"]}">#</a></h{lvl}>'

    body = re.sub(r'<h([23]) id="([^"]+)">(.*?)</h\1>', anchor, body, flags=re.S)
    return body


def headings(body: str) -> list[tuple[int, str, str]]:
    out = []
    for m in re.finditer(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', body, flags=re.S):
        text = strip_tags(re.sub(r'<a class="anchor".*?</a>', "", m.group(3)))
        out.append((int(m.group(1)), m.group(2), text))
    return out


def search_entries(lang: str, slug: str, title: str, lead: str, body: str) -> list[dict]:
    url = f"{slug}.html"
    entries = [{"u": url, "t": title, "p": UI[lang]["site"], "x": lead, "l": 0}]
    marks = list(re.finditer(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', body, flags=re.S))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        chunk = body[m.end():end]
        chunk = re.sub(r'<div class="shot-pending".*?</div></div>', " ", chunk, flags=re.S)
        text = strip_tags(chunk)
        head = strip_tags(re.sub(r'<a class="anchor".*?</a>', "", m.group(3)))
        entries.append({"u": f"{url}#{m.group(2)}", "t": head, "p": title, "x": text[:900], "l": int(m.group(1)) - 1})
    return entries


def nav(lang: str, current: str) -> str:
    items = []
    for i, (slug, ar, en) in enumerate(PAGES, 1):
        label = ar if lang == "ar" else en
        cur = ' aria-current="page"' if slug == current else ""
        items.append(f'<li><a href="{slug}.html"{cur}><span class="nav-num">{i:02d}</span><span>{label}</span></a></li>')
    return "\n".join(items)


def toc_list(heads: list[tuple[int, str, str]]) -> str:
    return "\n".join(f'<li class="l{lvl}"><a href="#{hid}">{html.escape(text)}</a></li>' for lvl, hid, text in heads)


def page(lang: str, idx: int, slug: str) -> tuple[str, list[dict], str]:
    u = UI[lang]
    src = CONTENT / lang / f"{slug}.html"
    raw = src.read_text(encoding="utf-8")
    title = PAGES[idx][1] if lang == "ar" else PAGES[idx][2]
    hero = '<section class="hero"' in raw
    lead = ""
    m = re.search(r'<p class="lead">(.*?)</p>', raw, flags=re.S)
    if m:
        lead = strip_tags(m.group(1))
        if not hero:
            raw = raw[: m.start()] + raw[m.end():]
    body = expand(lang, raw)
    heads = headings(body)
    ids = re.findall(r'\sid="([^"]+)"', body)
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        errors.append(f"[{lang}/{slug}] duplicate ids {sorted(dup)}")
    clash = RESERVED_IDS.intersection(ids)
    if clash:
        errors.append(f"[{lang}/{slug}] ids reserved by the layout {sorted(clash)}")

    other = u["other"]
    num = f"{idx + 1:02d}"
    if hero:
        head_html = ""
    else:
        head_html = (
            f'<header class="doc-head"><p class="eyebrow">{u["section"]} {num}</p>'
            f'<h1>{html.escape(title)}</h1><p class="lead">{m.group(1) if m else ""}</p></header>'
        )
    crumbs = (
        f'<nav class="crumbs" aria-label="{"مسار التنقل" if lang == "ar" else "Breadcrumb"}">'
        f'<a href="index.html">{u["home"]}</a><span aria-hidden="true">/</span><span>{html.escape(title)}</span></nav>'
        if slug != "index" else ""
    )
    toc_items = toc_list(heads)
    inline_toc = (
        f'<details class="toc-inline"><summary>{u["toc"]}</summary><ul>{toc_items}</ul></details>' if heads else ""
    )
    prev_html = next_html = ""
    if idx > 0:
        ps, pa, pe = PAGES[idx - 1]
        prev_html = f'<a class="prev" href="{ps}.html" rel="prev"><small>{u["prev"]}</small><span>{pa if lang == "ar" else pe}</span></a>'
    if idx + 1 < len(PAGES):
        ns, na, ne = PAGES[idx + 1]
        next_html = f'<a class="next" href="{ns}.html" rel="next"><small>{u["next"]}</small><span>{na if lang == "ar" else ne}</span></a>'
    page_title = u["site"] if slug == "index" else f'{title} — {u["site"]}'
    keys = " ".join(f"<span>{k}</span>" for k in u["search_keys"])

    doc = f"""<!doctype html>
<html lang="{lang}" dir="{u['dir']}" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page_title)}</title>
<meta name="description" content="{html.escape(lead[:180])}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#0B0D10">
<link rel="icon" href="../assets/brand/naqra-mark.svg" type="image/svg+xml">
<link rel="alternate" hreflang="{lang}" href="../{lang}/{slug}.html">
<link rel="alternate" hreflang="{other}" href="../{other}/{slug}.html">
{THEME_BOOT}
<link rel="stylesheet" href="../assets/css/docs.css">
<script defer src="../assets/js/search-{lang}.js"></script>
<script defer src="../assets/js/docs.js"></script>
</head>
<body>
<a class="skip" href="#content">{u['skip']}</a>
<header class="topbar">
  <button class="icon-btn menu-btn" type="button" data-menu-open aria-controls="sidebar" aria-expanded="false" aria-label="{u['menu']}">{ICON_MENU}</button>
  <a class="brand" href="index.html"><img src="../assets/brand/naqra-mark.svg" alt="" width="34" height="34"><span class="brand-name">{u['brand']}</span><span class="brand-sub">{u['brand_sub']}</span></a>
  <button class="search-trigger" type="button" data-search-open aria-label="{u['search_label']}">{ICON_SEARCH}<span>{u['search']}</span><kbd>/</kbd></button>
  <div class="top-actions">
    <a class="lang-switch" data-lang-switch href="../{other}/{slug}.html" hreflang="{other}" lang="{other}">{ICON_GLOBE}<span class="lang-long">{u['other_long']}</span><span class="lang-short">{u["other_short"]}</span></a>
    <button class="icon-btn theme-btn" type="button" data-theme-toggle aria-label="{u['theme']}" aria-pressed="false">{ICON_MOON}{ICON_SUN}</button>
  </div>
</header>
<div class="layout">
  <nav id="sidebar" class="sidebar" aria-label="{u['nav']}">
    <div class="sidebar-head"><span class="brand"><img src="../assets/brand/naqra-mark.svg" alt="" width="30" height="30"><span class="brand-name">{u['brand']}</span></span>
      <button class="icon-btn" type="button" data-menu-close aria-label="{u['close']}">{ICON_CLOSE}</button></div>
    <p class="sidebar-title">{u['sections']}</p>
    <ol class="nav-list">
{nav(lang, slug)}
    </ol>
    <p class="sidebar-note">{u['note']}</p>
  </nav>
  <div class="scrim" hidden></div>
  <main id="content" class="main" tabindex="-1">
    <article class="doc">
      {crumbs}
      {head_html}
      {inline_toc}
{body}
      <nav class="pager" aria-label="{u['prev']} / {u['next']}">{prev_html}{next_html}</nav>
    </article>
    <footer class="site-foot">
      <span>{u['foot_left']}</span>
      <span><a href="support.html">{u['foot_support']}</a> · <a href="{SUPPORT_URL}" rel="noopener">actechsit.com</a> · <a href="{TELEGRAM_URL}" rel="noopener" dir="ltr">Telegram @Codester2</a></span>
    </footer>
  </main>
  <aside class="toc" aria-label="{u['toc']}">
    <p class="toc-title">{u['toc']}</p>
    <ul>{toc_items}</ul>
  </aside>
</div>
<dialog id="site-search" class="search-dialog" aria-label="{u['search_label']}">
  <div class="search-head">{ICON_SEARCH}
    <input type="search" placeholder="{u['search_placeholder']}" aria-label="{u['search_label']}" aria-controls="site-search-results" autocomplete="off" spellcheck="false">
    <button class="search-close" type="button" data-search-close>{u['search_close']}</button>
  </div>
  <p class="search-status" role="status" aria-live="polite"></p>
  <ul id="site-search-results" class="search-results" role="listbox" aria-label="{u['search_label']}"></ul>
  <div class="search-foot">{keys}</div>
</dialog>
</body>
</html>
"""
    return doc, search_entries(lang, slug, title, lead, body), body


GATEWAY = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>توثيق ثيم نقرة · NAQRA theme documentation</title>
<meta name="description" content="الدليل الرسمي لإعداد ثيم نقرة لمتاجر سلة بالعربية والإنجليزية. Official bilingual guide for setting up the NAQRA theme on Salla stores.">
<meta name="theme-color" content="#0B0D10">
<link rel="icon" href="assets/brand/naqra-mark.svg" type="image/svg+xml">
<link rel="alternate" hreflang="ar" href="ar/index.html">
<link rel="alternate" hreflang="en" href="en/index.html">
<script>
(function () {
  if (/[?&]choose=1/.test(location.search)) return;
  try {
    var l = localStorage.getItem('naqra-docs-lang');
    if (l === 'ar' || l === 'en') location.replace(l + '/index.html' + location.hash);
  } catch (e) {}
})();
</script>
<style>
  *{box-sizing:border-box}
  html,body{margin:0;min-height:100%}
  body{min-height:100vh;min-height:100dvh;display:grid;place-items:center;padding:24px;color:#E5E7EB;
    font-family:"Segoe UI","Noto Sans Arabic",Tahoma,system-ui,-apple-system,Roboto,Arial,sans-serif;
    background:radial-gradient(700px 320px at 50% -10%,rgba(29,78,216,.5),transparent 70%),
      radial-gradient(500px 260px at 50% 115%,rgba(52,211,153,.18),transparent 70%),#0B0D10}
  main{width:min(560px,100%);text-align:center;padding:40px 28px;border:1px solid #262A33;border-radius:24px;
    background:rgba(22,24,29,.82);box-shadow:0 30px 80px rgba(0,0,0,.45)}
  img{width:72px;height:72px}
  h1{font-size:1.7rem;margin:18px 0 6px;color:#fff;line-height:1.35}
  h1 span{display:block;font-size:1.05rem;font-weight:500;color:#9CA3AF;margin-top:4px}
  p{color:#9CA3AF;margin:0 0 28px;line-height:1.8}
  .choices{display:grid;grid-template-columns:1fr 1fr;gap:12px}
  a.choice{display:grid;gap:2px;padding:18px 14px;border-radius:16px;border:1px solid #353A45;background:#16181D;
    color:#fff;text-decoration:none;font-weight:700;font-size:1.1rem;transition:border-color .15s,background .15s}
  a.choice small{font-weight:500;font-size:.82rem;color:#9CA3AF}
  a.choice:hover{border-color:#60A5FA;background:#1C1F26}
  a.choice.primary{background:#1D4ED8;border-color:#1D4ED8}
  a.choice.primary small{color:#DBEAFE}
  a.choice.primary:hover{background:#1E40AF}
  a:focus-visible{outline:none;box-shadow:0 0 0 3px rgba(96,165,250,.6)}
  footer{margin-top:26px;font-size:.8rem;color:#6B7280}
  footer a{color:#9CA3AF}
  .dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#34D399;margin-inline-end:8px}
  @media (max-width:420px){.choices{grid-template-columns:1fr}}
</style>
</head>
<body>
<main>
  <img src="assets/brand/naqra-mark.svg" alt="NAQRA" width="72" height="72">
  <h1>توثيق ثيم نقرة<span lang="en" dir="ltr">NAQRA theme documentation</span></h1>
  <p><span class="dot" aria-hidden="true"></span>اختر لغة الدليل · <span lang="en">Choose your language</span></p>
  <div class="choices">
    <a class="choice primary" href="ar/index.html" hreflang="ar" onclick="try{localStorage.setItem('naqra-docs-lang','ar')}catch(e){}">العربية<small>الدليل باللغة العربية</small></a>
    <a class="choice" href="en/index.html" hreflang="en" lang="en" dir="ltr" onclick="try{localStorage.setItem('naqra-docs-lang','en')}catch(e){}">English<small>Guide in English</small></a>
  </div>
  <footer>دليل إعداد ثيم نقرة لمتاجر سلة · <a href="ar/support.html">الدعم</a> · <a href="en/support.html" lang="en">Support</a></footer>
</main>
</body>
</html>
"""

NOT_FOUND = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>الصفحة غير موجودة · Page not found — NAQRA</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/naqra-docs/assets/brand/naqra-mark.svg" type="image/svg+xml">
<style>
  body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;background:#0B0D10;color:#E5E7EB;
    font-family:"Segoe UI","Noto Sans Arabic",Tahoma,system-ui,sans-serif;text-align:center}
  h1{color:#fff;font-size:1.5rem;margin:0 0 8px}
  p{color:#9CA3AF;margin:0 0 24px}
  a{display:inline-block;margin:4px;padding:12px 18px;border-radius:12px;border:1px solid #353A45;color:#fff;text-decoration:none;background:#16181D}
  a:hover{border-color:#60A5FA}
  a:focus-visible{outline:none;box-shadow:0 0 0 3px rgba(96,165,250,.6)}
</style>
</head>
<body>
<main>
  <h1>الصفحة غير موجودة <span lang="en" dir="ltr">· Page not found</span></h1>
  <p>ربما تغيّر عنوان الصفحة. <span lang="en" dir="ltr">The page may have moved.</span></p>
  <a href="/naqra-docs/ar/index.html">الدليل بالعربية</a>
  <a href="/naqra-docs/en/index.html" lang="en" dir="ltr">English guide</a>
</main>
</body>
</html>
"""


def check_links(lang: str, bodies: dict[str, str]) -> None:
    ids = {slug: set(re.findall(r'\sid="([^"]+)"', body)) for slug, body in bodies.items()}
    for slug, body in bodies.items():
        for href in re.findall(r'href="([^"]+)"', body):
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            if href.startswith("../assets/"):
                if not (ROOT / href[3:]).exists():
                    errors.append(f"[{lang}/{slug}] missing asset {href}")
                continue
            page_part, _, frag = href.partition("#")
            target = slug if page_part == "" else (page_part[:-5] if page_part.endswith(".html") else page_part)
            if target not in ids:
                errors.append(f"[{lang}/{slug}] broken page link {href}")
            elif frag and frag not in ids[target]:
                errors.append(f"[{lang}/{slug}] broken anchor {href}")


def main() -> int:
    for lang in ("ar", "en"):
        out_dir = ROOT / lang
        out_dir.mkdir(exist_ok=True)
        index: list[dict] = []
        bodies: dict[str, str] = {}
        for i, (slug, _, _) in enumerate(PAGES):
            doc, entries, body = page(lang, i, slug)
            (out_dir / f"{slug}.html").write_bytes(doc.encode("utf-8"))
            index.extend(entries)
            bodies[slug] = body
        check_links(lang, bodies)
        js = "window.NAQRA_SEARCH=" + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n"
        (ROOT / "assets" / "js" / f"search-{lang}.js").write_bytes(js.encode("utf-8"))
        print(f"{lang}: {len(PAGES)} pages, {len(index)} search entries")
    (ROOT / "index.html").write_bytes(GATEWAY.encode("utf-8"))
    (ROOT / "404.html").write_bytes(NOT_FOUND.encode("utf-8"))
    (ROOT / ".nojekyll").write_bytes(b"")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
