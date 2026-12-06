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

- `final-release`: captured from the demo store running the approved release (`5b9559a`).
- `historical-d71573b`: captured from the earlier build `d71573b`. Each one is labelled on the page
  as an earlier build. It stays until it can be recaptured from the approved release with genuine
  store data.
- `deferred`: not published until genuine data and a capture without private details exist.

## Final-release screenshots

Captured on the approved release preview, in Arabic and English, with reduced motion. The capture
showed no developer overlays, no top-bar contact details and no test labels.

| File (`assets/screenshots/`) | Used in |
| --- | --- |
| `header-desktop-{ar,en}.webp` | identity, header |
| `search-desktop-{ar,en}.webp` | header › Instant search results |
| `mobile-search-{ar,en}.webp` | header, mobile |
| `mobile-search-results-{ar,en}.webp` | header, mobile |
| `footer-meta-{ar,en}.webp` | footer (payment methods band and copyright only) |
| `home-enhanced-slider-{ar,en}.webp` | homepage › Enhanced Animated Images |
| `home-photos-slider-with-text-{ar,en}.webp` | homepage › Animated Images with Text |
| `home-featured-products-{ar,en}.webp` | homepage › Featured products |
| `home-special-offer-{ar,en}.webp` | homepage › Special offer + products |
| `home-special-product-{ar,en}.webp` | homepage › Featured product + products (products column) |
| `home-slider-products-with-header-{ar,en}.webp` | homepage › Animated products with a background |
| `home-enhanced-square-banners-{ar,en}.webp` | homepage › Enhanced square images |
| `home-blog-{ar,en}.webp` | homepage › Blog, blog |
| `category-desktop-{ar,en}.webp` | products |
| `mobile-home-{ar,en}.webp` | mobile › Bottom navigation bar |
| `mobile-drawer-{ar,en}.webp` | mobile › Menu drawer |
| `mobile-blog-{ar,en}.webp` | blog (approved acceptance capture at `5b9559a`) |

`header-desktop` and `mobile-search` were recaptured; the new files are byte-identical to the ones
already published.

## Earlier-build screenshots (labelled)

| File | Used in | Why it was not recaptured |
| --- | --- | --- |
| `home-main-links-{ar,en}.webp` | homepage › Quick Links | The demo store's quick links currently carry test labels. |
| `product-desktop-{ar,en}.webp` | products | Every product page in the demo store currently shows test data in the smart panels. |
| `mobile-product-{ar,en}.webp` | mobile | Same as above. |
| `mobile-home-dark-{ar,en}.webp` | identity, mobile | The dark top bar is off in the demo store; turning it on would change its settings. |
| `mobile-drawer-dark-{ar,en}.webp` | identity, mobile | Same as above. |

## Deferred

| Subject | Reason |
| --- | --- |
| Brands | The demo store has only placeholder brands. |
| Custom testimonials | No genuine customer reviews; invented ones are not allowed. |
| Six smart components | The demo store holds test data for them. |
| Cart, add-to-cart confirmation, thank-you page | These need a real cart or order. |
| Full footer, desktop top bar | The demo store shows its own phone, email and Telegram. |

## Rate limits

The final capture made 31 storefront page loads, paced 9 seconds apart, and received no HTTP 429
and no `Retry-After`. It sent no settings changes and no cart actions.

## Next refresh

When the demo store has genuine data, capture from the approved release without changing its
settings, in Arabic and English:

1. Quick Links, the product page (desktop and phone) and the smart components.
2. Brands and testimonials.
3. The dark top bar views, from a store where it is turned on.

Then run `python src/build.py`, run the browser check, and push.
