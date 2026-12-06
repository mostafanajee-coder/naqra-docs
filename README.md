# NAQRA theme documentation

Official merchant documentation for **NAQRA (نقرة)**, a Salla storefront theme for digital commerce, in Arabic (RTL) and English (LTR).

Live site: https://mostafanajee-coder.github.io/naqra-docs/

## Contents

15 sections in each language: introduction, getting started, installation and configuration, store identity, header and navigation, homepage configuration (11 components), product and category pages, digital-product configuration (6 smart components), cart and purchasing, footer and trust information, blog, mobile experience, FAQ, troubleshooting and support.

## Structure

```text
index.html                 language gateway (remembers the reader's choice)
ar/*.html, en/*.html       generated pages, one per section
assets/css/docs.css        single stylesheet, logical properties for RTL/LTR
assets/js/docs.js          theme toggle, drawer, table of contents, local search
assets/js/search-*.js      generated search index per language
assets/brand/              NAQRA documentation mark
assets/screenshots/        genuine storefront screenshots (WebP)
src/content/{ar,en}/       page sources (HTML fragments)
src/build.py               site builder and link checker
SYNC.md                    screenshot and content synchronisation status
```

## Build

Requires Python 3.7+ and Pillow.

```bash
python src/build.py
```

The build regenerates `ar/`, `en/`, the search indexes, `index.html` and `404.html`, and fails on a missing image, a broken internal link or anchor, or a duplicate id. Headings `h2`/`h3` must carry an `id`; ids are shared between languages so the language switch keeps the reader on the same section.

## Content rules

- Document only behaviour the theme actually provides.
- Smart components are rule-based; never describe them as artificial intelligence.
- Screenshots must be genuine storefront captures without private store data, contact details or invented content. Where none exists, use the `[[pending:…]]` placeholder.

© NAQRA theme publisher. All rights reserved.
