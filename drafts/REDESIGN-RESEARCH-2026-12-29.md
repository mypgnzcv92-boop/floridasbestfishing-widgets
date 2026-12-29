# Redesign research — findings and recommendation
**2026-12-29.** Deep research: 104 agents, 22 sources fetched, 99 claims extracted, 25 adversarially verified, **4 refuted**. Paired with the measured front-end audit in `FRONTEND-AUDIT-2026-12-29.md`.

---

## Recommendation: harvest the design system, don't replatform

**Do not migrate hosting or frameworks.** Not because migration is wrong in principle — because the research produced **zero verified evidence** on the three questions that would justify it. See "What came back empty" below. You don't replatform a revenue site on an unresearched risk.

**Do not swap the WordPress theme yet either.** The single most decision-relevant finding is a *refutation*: the claim that moving to a block theme keeps Rank Math, ThirstyAffiliates and the REST publishing pipeline intact was **refuted 0–3**. That isn't "it breaks" — it's "nobody has shown it works," which on our stack is the same thing until tested on staging.

**Do take the design system.** The modern feel of the best candidate is three portable mechanisms, not an aesthetic — and all three drop into `fbf-2026/style.css` with no new platform, no build step, and no migration risk.

---

## The five verified repos

All six URLs independently confirmed HTTP 200 and public on 2026-12-29. Star/license figures are the research's snapshot that date — GitHub's API rate-limited my own re-check, so treat the numbers as dated, not re-verified.

| Repo | License | Stars | Stack | Verdict for us |
|---|---|---|---|---|
| [jktrn/astro-erudite](https://github.com/jktrn/astro-erudite) | MIT | 890 | Astro, no framework | **Harvest this.** The design system we want |
| [satnaing/astro-paper](https://github.com/satnaing/astro-paper) | MIT | 5,272 | Astro | Best static *infrastructure* — Pagefind search, Satori OG images |
| [OllieWP/ollie](https://github.com/OllieWP/ollie) | GPL-3.0 | 455 | WP block theme | The credible WP option *if* we ever swap |
| [radishzzz/astro-theme-retypeset](https://github.com/radishzzz/astro-theme-retypeset) | MIT | 718 | Astro | Skip — typography work is CJK-specific; bundles non-MIT fonts |
| [TryGhost/Casper](https://github.com/TryGhost/Casper) | MIT | 2,584 | Ghost/Handlebars | Reference only — no PHP, can't install |
| ~~flexdinesh/blogster~~ | MIT | 652 | Astro | **Excluded.** Last commit literally titled "Deprecation notice", 2023 |

### The honest caveat on all of them
**None is a production outdoors, travel or regional-guide site whose front end happens to be open.** They are personal-blog and documentation templates. "Pull and copy" means lifting a design system, not cloning a site — and **not one of the five ships the editorial layout we actually need**: hero imagery, card grids, a 75-post archive.

I searched independently to close that gap and confirmed it: the magazine-style Astro themes on astro.build are overwhelmingly **paid, with no public repo**. There is no free, open, modern magazine template sitting there waiting.

---

## What's actually worth taking — verified in the source myself

I fetched astro-erudite's stylesheets directly rather than trusting the summary. All three claims check out verbatim.

**1. Utopia fluid type scale** — `src/styles/typography.css` line 2 carries the literal generator URL, followed by five clamp() steps:
```
--step-0: clamp(1rem, 0.9538rem + 0.2255vw, 1.125rem);
--step-1: clamp(1.125rem, 1.0418rem + 0.4059vw, 1.35rem);
```
**Five steps replace our 35 ad-hoc font sizes.** This is the direct fix for the worst finding in the audit.

**2. Matching space scale** — `layout.css` has `--space-3xs` through `--space-3xl` from the same calculator, plus one-up pair steps. Spacing and type derived from one ratio is why these layouts lock up and ours doesn't.

**3. Semantic token layer** — `color.css` defines a 12-step ramp wrapped in `light-dark()`, with `--background`, `--foreground`, `--primary`, `--muted`, `--border`, `--ring` mapped on top. **This is the mechanism that modernizes our identity instead of replacing it:** author a 12-step navy and brass ramp, and #0B2A3C / #F4EFE6 / #C9A24B propagate everywhere without touching markup.

Zero dependencies — no Tailwind, no PostCSS, no shadcn. Browser-baseline CSS only (`clamp`, `color-mix`, `light-dark`, native nesting). It ports into a WordPress stylesheet as plain CSS.

**Bonus:** `light-dark()` makes the dark-mode toggle — deferred back in August — close to free.

**Porting caveats, carried forward honestly:** Radix values are inlined as hex, so our ramps must be hand-authored (no import shortcut). `--measure` is static 40rem, not fluid. And the cascade keys off custom-element tag names that WordPress doesn't emit, so the *selectors* need rewriting even though the *tokens* lift cleanly.

---

## WordPress: the GeneratePress question is settled

**GeneratePress is not FSE-native and is not becoming one.** In an official [May 2026 position paper](https://generatepress.com/generatepress-and-the-future-of-full-site-editing-our-approach) the vendor states it has not adopted the block-theme model and explicitly rejects shipping one, positioning GP + GenerateBlocks as an FSE-equivalent path instead. This is a vendor making a limiting admission about its own product — the most reliable kind of vendor source. Independently corroborated by [DreamHost](https://www.dreamhost.com/blog/wordpress-block-themes/): "not a true block theme per se."

So **"modernize in place" and "go block-native" are two different projects.** Staying on GP is a legitimate choice, not a failure to keep up — but it is a choice, and it should be made knowingly.

One caution on the counter-position: GP's claim that it *already* delivers everything FSE promises is self-assessment, its headline CSS capability is still forthcoming rather than shipped, and one verifier dissented (2–1). Also time-sensitive — GP Premium 3.0.0 and GenerateBlocks 2.6.0 are in alpha and could change this calculus within months.

**On the theme roundups:** nearly every "best WordPress theme 2026" article I found is affiliate-monetized for the themes it recommends — AffMaven's top pick runs on Kadence and sells a Kadence coupon. You of all people know what that's worth. I'm not sourcing a theme decision from them.

---

## If we ever do go static: the redirect question is answered

Cloudflare Pages' `_redirects` file **can** reproduce our cloaked `/go/` links. External absolute destinations are explicitly documented and supported for 301/302 (the "no external proxying" restriction applies only to 200-code proxying). Our realistic need is ~150–300 rules against a 2,000-static cap — an order of magnitude of headroom.

**But it reproduces the redirect, not the product.** A static build loses: per-link click counting and reporting, analytics click events, per-link rel/nofollow handling, and the ability to change a destination without a rebuild. With **61 charter CTAs across 51 items**, that's a revenue-measurement regression, not a cosmetic one.

Two traps to test before any cutover: `_redirects` is not applied to requests served by Pages Functions, and ordering matters — one community report describes rules silently failing past ~120 when an early splat demoted later rules into the smaller dynamic budget.

---

## What came back empty — and why it decides this

Three of five research angles produced **no verified claims at all**:

1. **Replatform SEO and traffic outcomes.** No case studies, no failure modes, no recovery timelines. The largest unresearched risk, and it gates the entire static path.
2. **Hosting cost and performance.** Nothing measured across GoDaddy Managed WP, Cloudflare Pages, Kinsta, Rocket.net.
3. **Real Core Web Vitals** for any candidate theme or stack.

Headless WordPress was never evaluated. Neither was Kadence vs Blocksy vs Twenty Twenty-Five.

These sections are **unresearched, not researched-and-reassuring** — an important distinction. Combined with my own PageSpeed run coming back rate-limited, we currently have *no performance baseline at all*. Any migration argument has to start there.

---

## Proposed order of work

1. **Featured images on the 35 posts that lack them.** Biggest visual win available, zero technical risk, and it has to come first — every modern theme leans harder on imagery, so a redesign makes this gap worse until it's closed.
2. **Port the Utopia type + space scales** into `fbf-2026/style.css`. Collapses 35 font sizes to 5 steps and should take most of the 34 `!important`s with it.
3. **Author navy/bone/brass 12-step ramps** behind semantic aliases. Dark mode comes nearly free.
4. **Add a sans for UI chrome**; demote Cinzel from nav, buttons, pills and dates to occasional accent.
5. **Fix the hero** (half the viewport is empty) and the ~3:1 card crop that decapitates fish photos.
6. **Pull Core Web Vitals from Search Console** — the baseline we don't have.
7. *Only then*, if a theme change still appeals: clone to staging and test Rank Math schema, ThirstyAffiliates rel handling, and the REST pipeline against a block theme. That refuted claim is the test plan.

Steps 1–5 are all inside the current theme. No migration, no new host, no risk to 74 published posts.

---

## Sources
- [jktrn/astro-erudite](https://github.com/jktrn/astro-erudite) · [satnaing/astro-paper](https://github.com/satnaing/astro-paper) · [OllieWP/ollie](https://github.com/OllieWP/ollie) · [radishzzz/astro-theme-retypeset](https://github.com/radishzzz/astro-theme-retypeset) · [TryGhost/Casper](https://github.com/TryGhost/Casper) · [flexdinesh/blogster](https://github.com/flexdinesh/blogster)
- [GeneratePress on full site editing](https://generatepress.com/generatepress-and-the-future-of-full-site-editing-our-approach) · [DreamHost block themes](https://www.dreamhost.com/blog/wordpress-block-themes/)
- [Cloudflare Pages redirects](https://developers.cloudflare.com/pages/configuration/redirects/) · [Pages limits](https://developers.cloudflare.com/pages/platform/limits/) · [Workers static-asset redirects](https://developers.cloudflare.com/workers/static-assets/redirects/)
- [Astro themes directory](https://astro.build/themes/details/self-esteem/) · [NN/g on tables of contents](https://www.nngroup.com/articles/table-of-contents/)
