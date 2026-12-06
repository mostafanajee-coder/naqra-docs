# Synchronisation status

The guide documents the approved NAQRA release:

- theme commit `5b9559a3807144421bfcf5a41933ec07acfffed0`
- tree `6ad510dfbaef2bf11554412f432829ea939d9948`

The previous docs baseline was `d71573b`. Between the two, `twilight.json` and the locale files are
unchanged. The source changes cover:

- the header and bottom-bar cart counter;
- the desktop top-bar links;
- the footer: social icon colours, payment and trust band wrapping, phone layout;
- blog presentation, on the homepage component, the listing and the article;
- the instant-search quick-add, now hidden in the overlay;
- the special-product layout when there is a single companion product;
- the side-by-side edition and delivery panels;
- the hero text scrim.

Status values:

- `final-release`: published, with a surface identical to the approved release.
- `deferred`: not published until genuine data and a capture without private details exist.

## Published screenshots

| File (`assets/screenshots/`) | Used in | Source | Status |
| --- | --- | --- | --- |
| `header-desktop-{ar,en}.webp` | identity, header | captured at `d71573b`; surface unchanged (no top bar, empty cart) | final-release |
| `home-main-links-{ar,en}.webp` | homepage › Quick Links | captured at `d71573b`; component unchanged | final-release |
| `home-featured-products-{ar,en}.webp` | homepage › Featured products | captured at `d71573b`; tabs-only layout unchanged | final-release |
| `home-slider-products-with-header-{ar,en}.webp` | homepage › Animated products with a background | captured at `d71573b`; component unchanged | final-release |
| `home-enhanced-square-banners-{ar,en}.webp` | homepage › Enhanced square images | captured at `d71573b`; component unchanged | final-release |
| `category-desktop-{ar,en}.webp` | products | captured at `d71573b`; surface unchanged | final-release |
| `product-desktop-{ar,en}.webp` | products | captured at `d71573b`; no smart panels, surface unchanged | final-release |
| `mobile-home-dark-{ar,en}.webp` | identity, mobile | captured at `d71573b`; empty cart, no hero in view | final-release |
| `mobile-drawer-{ar,en}.webp` | mobile | captured at `d71573b`; surface unchanged | final-release |
| `mobile-drawer-dark-{ar,en}.webp` | identity, mobile | captured at `d71573b`; surface unchanged | final-release |
| `mobile-search-{ar,en}.webp` | header, mobile | captured at `d71573b`; empty search state, no results shown | final-release |
| `mobile-product-{ar,en}.webp` | mobile | captured at `d71573b`; empty cart, surface unchanged | final-release |
| `mobile-blog-{ar,en}.webp` | blog | approved acceptance capture at `5b9559a` (blog listing, 390 px) | final-release |

## Withdrawn

| File | Reason |
| --- | --- |
| `home-blog-{ar,en}.webp` | The homepage blog section changed in `5b9559a`: two-line titles and a linked section title. It is replaced by a placeholder until it is recaptured. |

## Deferred

| Subject | Reason |
| --- | --- |
| Homepage blog section | Changed in the approved release. Salla returned HTTP 429 during synchronisation, so no new storefront session was started. |
| Enhanced Animated Images, Animated Images with Text | No final artwork in the demo store yet. |
| Special offer + products | No real discounted product configured for this section. |
| Featured product + products | Available captures used a local test configuration, not the demo store's own homepage. |
| Brands | No genuine brand catalogue in the demo store. |
| Custom testimonials | No genuine customer reviews; invented ones are not allowed. |
| Six smart components | Available captures contain internal test data. |
| Cart, add-to-cart confirmation, thank-you page | These need a real cart or order. |
| Footer, desktop top bar with contacts | The demo store shows its own phone and email. |
| Instant search results | The only capture predates the quick-add change. |

## Re-check after the rate-limit window

Capture these from the demo store without changing `twilight.preview.json`, in AR and EN:

1. The homepage blog section.
2. The instant search with results.
3. Footer and top-bar views with the contact details cropped out or absent.

Then run `python src/build.py`, run the browser check, and push.
