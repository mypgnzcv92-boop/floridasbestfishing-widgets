# floridasbestfishing.com — front-end audit
**Measured 2026-12-29.** Live origin, cache-busted. This is the baseline any redesign has to beat.

## Current stack
| Layer | What's there |
|---|---|
| Theme | GeneratePress 3.6.1 + `fbf-2026` child |
| Child CSS | 33 KB, hand-written, CSS custom properties |
| Fonts | 8 self-hosted woff2 — Bevan 400, Sanchez 400, Cinzel 400/600, Source Serif 4 400/600/700/400i |
| Render-blocking CSS | 3 files (home) / 4 files (post) |
| Inline `<style>` | 8 blocks, 25 KB — on every page |
| Inline `<script>` | 17 blocks, ~24 KB |
| External JS | 12 files incl. jQuery + jQuery Migrate, GTM, AvantLink, TrustedSite, ThirstyAffiliates |
| HTML weight | ~94 KB |
| Hosting | GoDaddy Managed WordPress, DNS on Cloudflare |

## What's already right
- **Self-hosted woff2 with 2 preloads.** No Google Fonts round-trip, no third-party font blocking. Most WP sites get this wrong.
- **Disciplined color system.** 17 unique hex values, 13 of them tokenized as custom properties. Only 4 off-token colors (`#6e828c`, `#8fa3ad`, `#dce5e9`, `#fbf8f2`), all low-usage.
- **One border-radius value** (2px) across the whole sheet. Deliberate and consistent.
- **Semantic heading structure** — exactly one `<h1>` per page, real `<h2>`/`<h3>` hierarchy.
- **Lazy-loading + WebP** via EWWW: 10 of 12 homepage images lazy, 19 WebP references.
- **The solunar widget is the most modern thing on the site.** Clean card, clear hierarchy, good state badges ("BITING NOW" / "NEXT UP"). It's the proof the design language *can* feel current.

## What reads as dated — ranked by impact

**1. 47% of published posts have no featured image — 35 of 74.**
Not a theme problem. The card grid renders a flat navy block where the image should be, and it is the single loudest "this site is thin" signal on the page. Every modern editorial theme leans *harder* on imagery, so **a redesign makes this worse, not better, until it's fixed.** Fix this before touching the theme.

**2. Four typefaces, all serif or slab, zero sans.**
Bevan (heavy slab display) + Sanchez (slab headings) + Cinzel (Trajan-style Roman caps) + Source Serif 4 (body). Cinzel is doing nav, buttons, category pills, dates and meta — all in letterspaced caps. Modern editorial design almost universally pairs one characterful serif for headlines with a clean sans for UI chrome. The all-caps Roman face on every label is the most aging element on the page.

**3. 35 unique font-size values, no modular scale.**
`.64rem .7rem .72rem .74rem .76rem .78em .82rem .84rem .88rem .94rem .95rem .96rem .98rem 1.02rem 1.06rem 1.12rem 1.14rem 1.16rem 1.24rem 1.3rem` plus px and em mixed in. Sizes chosen one at a time rather than from a scale. This is the clearest technical tell of hand-tuned-over-time CSS, and it's why spacing rhythm never quite locks up.

**4. 34 `!important` declarations.**
The child theme is fighting GeneratePress rather than configuring it. Every one is a future override to untangle, and they're the main reason a theme swap is more expensive than it looks.

**5. Hero wastes half the viewport.**
Headline and copy sit in a left column; the right half is empty bone. No image, no card, nothing. Above the fold on desktop is roughly 50% dead space.

**6. Letterboxed card thumbnails.** Roughly 3:1 crop decapitates most fish photos.

**7. Chrome clutter.** TrustedSite badge pinned bottom-right reads as 2012 trust-seal spam. Header is tall — the oval logo lockup pushes content down.

**8. `style.css` is enqueued twice.**
Both `generate-child-css` and `fbf-2026-css` point at the identical URL and `?ver=`. Same URL means the browser serves the second from cache, so the cost is small — but it's a real duplicate enqueue in `functions.php` and should go.

## Not yet measured
PageSpeed Insights returned **429 rate-limited** on both mobile and desktop without an API key, so there are no Lighthouse or CrUX numbers here yet. Any claim about migration improving performance needs this baseline first — retry with a key, or read Core Web Vitals from Search Console.

## The honest read
The design system underneath is better than the site looks. Tokens, self-hosted fonts, one radius, clean semantics. The problems are **content-level (missing images), type-level (four serifs, no scale), and layout-level (hero, crops)** — and all three are fixable inside the current theme.

The case for replatforming has to be made on something other than appearance.
