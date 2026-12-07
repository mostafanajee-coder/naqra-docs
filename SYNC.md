# Synchronisation status

The guide documents the final NAQRA release:

- theme commit `39de6c2f86da4ab4210bebad7105bfecf235fc26`
- tree `f601812238fec02735507b9e122b1f4a2e511ce4`

The previous docs baseline was `5b9559a`. Between the two, the theme added or changed:

- the hero (Enhanced Animated Images): a light surface, with text and image in separate zones on
  screens 768 px and wider, and a text panel over the image on phones;
- the purchase guard: purchase buttons wait for Salla's options form on products with required or
  unknown options, and Quick Order is hidden on those products;
- the paired Edition Comparison and Delivery Guide, which now each take the full width;
- six floating-action settings (WhatsApp and back to top) under one static heading;
- the informational page style.

`twilight.json` has 50 settings entries: 40 editable settings and 10 static headings or lines.
The 11 homepage components and the 6 smart components are unchanged in number.

Status values:

- `final-release`: captured from the demo store running the final release (`39de6c2`).
- `runtime-equivalent-a8baae4`: captured on `a8baae4`, the parent of the final release. The only
  change after it is an automated test file. The page labels it as an equivalent build.
- `historical-d71573b`: captured from the earlier build `d71573b`. The page labels it as an earlier
  build.
- `deferred`: not published until genuine data and a capture without private details exist.

## Final-release screenshots (`39de6c2`)

Captured in Arabic and English, desktop at 1440 px and phones at 390 px, with reduced motion. The
capture blocked every request that writes data, did not change the theme settings, and showed no
developer overlays, contact details or test labels.

| File (`assets/screenshots/`) | Used in |
| --- | --- |
| `header-desktop-{ar,en}.webp` | identity, header |
| `search-desktop-{ar,en}.webp`, `mobile-search-{ar,en}.webp`, `mobile-search-results-{ar,en}.webp` | header, mobile |
| `floating-top-desktop-{ar,en}.webp` | header › Floating actions |
| `footer-meta-{ar,en}.webp` | footer (payment methods band and copyright only) |
| `home-enhanced-slider-{ar,en}.webp`, `mobile-hero-{ar,en}.webp` | homepage › Enhanced Animated Images |
| `home-main-links-{ar,en}.webp` | homepage › Quick Links |
| `home-featured-products-{ar,en}.webp` | homepage › Featured products |
| `home-enhanced-square-banners-{ar,en}.webp` | homepage › Enhanced square images |
| `home-special-offer-{ar,en}.webp` | homepage › Special offer + products |
| `home-special-product-{ar,en}.webp` | homepage › Featured product + products |
| `home-slider-products-with-header-{ar,en}.webp` | homepage › Animated products with a background |
| `home-photos-slider-with-text-{ar,en}.webp` | homepage › Animated Images with Text |
| `home-blog-{ar,en}.webp` | homepage › Blog, blog |
| `category-desktop-{ar,en}.webp`, `product-desktop-{ar,en}.webp` | products |
| `product-required-option-{ar,en}.webp` | products › Purchase guard |
| `info-page-desktop-{ar,en}.webp`, `mobile-info-page-{ar,en}.webp` | identity › Informational pages |
| `mobile-home-{ar,en}.webp`, `mobile-drawer-{ar,en}.webp`, `mobile-product-{ar,en}.webp` | mobile |
| `mobile-blog-{ar,en}.webp` | blog |

## Runtime-equivalent screenshot (`a8baae4`)

| File | Used in | Note |
| --- | --- | --- |
| `mobile-floating-whatsapp-{ar,en}.webp` | header › Floating actions | WhatsApp is off in the demo store, so this capture from the closure check is used. The same Arabic-store image is used on both language pages; no contact number is visible. |

## Earlier-build screenshots (`d71573b`, labelled)

| File | Used in | Why it was not recaptured |
| --- | --- | --- |
| `mobile-home-dark-{ar,en}.webp` | identity | The dark top bar is off in the demo store; turning it on would change its settings. |
| `mobile-drawer-dark-{ar,en}.webp` | identity, mobile | Same as above. |

## Deferred

| Subject | Reason |
| --- | --- |
| Brands | The demo store has no real brands; the component is not on its homepage. |
| Custom testimonials | No genuine customer reviews; the component is not on its homepage. |
| Six smart components, including the paired Edition Comparison | The demo store has no verified data for them. |
| Cart, add-to-cart confirmation, thank-you page | These need a real cart or order. |
| Full footer, desktop top bar | The demo store shows its own contact details. |
| Theme editor | Changing a setting and seeing it in the editor preview was not verified; this sync made no saves. |

## Rate limits

The final capture made 21 storefront page loads, paced 9 seconds apart, plus two loads for a
read-only editor check. It received no HTTP 429 and no `Retry-After`.

## Next refresh

When the demo store has genuine data, capture from the final release without changing its settings,
in Arabic and English:

1. The smart components, including Edition Comparison with Delivery Guide.
2. Brands and testimonials.
3. The dark top bar views, from a store where it is turned on.

Then run `python src/build.py`, run the browser check, and push.
