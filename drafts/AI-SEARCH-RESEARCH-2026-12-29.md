# AI search and FBF's 2027 strategy
**2026-12-29.** Deep research: 107 agents, 25 sources fetched, 115 claims extracted, 25 adversarially verified — **12 refuted, 13 survived**. A ~50% kill rate on an SEO topic is itself the headline.

---

## What survived

**1. AI Overviews causally cut clicks ~40%.** Not correlation — a pre-registered randomized trial (AEARCTR-0017393, 1,065 users, 68,089 searches, Jan–Feb 2026) using a Chrome extension that stripped AIOs in real time. When an AIO appears: **organic clicks to third-party sites −39.8%, no-click searches +34.5%.** Independently replicated by a second pre-registered RCT with a different team and sample (arXiv:2608.18352, N=1,100, March 2026).

Caveats that travel with the number: it's conditional on an AIO *appearing* (~41% of queries), so the blended effect is smaller; compliance in the hide-AIO arm was ~51%, so it's a scaled treated effect; and both papers are unrefereed working papers whose headline moved 38% → 39.8% between versions.

**2. The damage concentrates exactly on our query class.** Pew tracked 68,879 searches by 900 US adults. AIO trigger rate rises from **8% on 1–2 word queries to 53% at 10+ words and 60% on question-word queries** (who/what/when/why). Replicated by Ahrefs across 146M SERPs (9.5% → 46.4%) and WebFX across 2.37M keywords.

"When does snook season open in Tampa Bay" is a 10-word question-word query. That is the bullseye.

**3. Being cited in an AI Overview delivers almost nothing.** AIO citation links generated **~8% of all clicks** in the experimental data; the second RCT independently measured ~7.1%. The authors' conclusion is blunt: a publisher is unlikely to receive traffic whether it opts in or out. **"AI visibility" optimization is not a traffic-recovery strategy.**

**4. AI assistants are not replacing the lost traffic.** ChatGPT referrals grew >200% YoY and still all chatbots together are **under 1% of publisher pageviews**. Chartbeat's Sept 2026 playbook: Google Search referrals −40.2% YoY while AI referrals sit at 0.01% and actually *declined* during 2026. A sub-1% channel tripling cannot offset a 40% fall in the dominant one — the arithmetic carries that, not the rhetoric.

**5. llms.txt is a zero-evidence tactic.** Three independent lines converge:
- Ahrefs, 137,210 domains, May 2026 server logs: ~38,000 served a valid llms.txt and **97% received zero requests for it all month.** Paths that 404'd drew zero AI-bot requests — nothing is even probing for it.
- SE Ranking, ~300,000 domains: no measurable link to AI citation frequency; their model predicted citations *better with the variable removed*.
- Google's own docs: you "do not need machine readable files, AI text files, markup, or Markdown," and maintaining them "will neither harm nor help" because Search ignores them — explicitly including AI Overviews and AI Mode.

Both vendor studies run **against** their own commercial interest (they sell llms.txt implementation), which strengthens them. Keeping a file is harmless; counting it as an AI-visibility measure is not.

**6. Google's "higher quality traffic" claim is contradicted by measurement.** Bounce-back, 10-second exits and time-on-site were statistically indistinguishable between the AIO and no-AIO arms.

**7. Publishers are retreating from exactly our formats.** Reuters Institute surveyed 280 senior leaders across 51 countries. Net more-vs-less emphasis: original on-the-ground reporting **+91** (highest of all), contextual analysis +82, live events +75 — versus service journalism **−42**, evergreen content **−32** (their own examples: "travel guides, product reviews"), Q&A articles **−30**.

Treat as directional, not gospel: self-reported *intentions* from a self-selected sample of *news* organisations. And real counter-evidence exists — Expert Reviews reports affiliate revenue **+83% YoY**, Forbes and Apartment Therapy report commerce revenue rising while traffic falls.

---

## What did NOT survive — actively distrust these

A striking number of the most-quoted figures in SEO writing were refuted:

| Refuted claim | Vote |
|---|---|
| Ahrefs' "58% lower position-1 CTR with an AIO" | 0–3 |
| Pew's "8% vs 15% click rate / ~47% CTR reduction" | 0–3 |
| All four Seer figures incl. "citation = +120% clicks" and the 3.35/2.07/0.94% CTR ladder | 0–3 |
| "Search traffic to small publishers fell 60%" | 0–3 |
| "HouseFresh lost 95% of its Google traffic" | 0–3 |
| "0/15 AI tools fetched llms.txt in 45 trials" | 0–3 |
| "ChatGPT 0.02% vs Google 7.3% — 500x" | 1–2 |
| "AIOs appear on only ~10% of US results" | 0–3 |

Mostly vendor-produced, correlational, or resting on GSC data the vendor concedes doesn't separate AIO clicks. **The "small publishers fell 60%" figure in particular should not be used as our baseline** — it was going to be the most quotable number in this report and it didn't hold.

---

## What came back empty

Two of five angles produced **zero** surviving claims:

- **Angle 2** — what independent outdoors/fishing/gear sites that survived or grew have in common. Nothing. The one site-level data point attempted was refuted.
- **Angle 4** — what monetization actually works when informational traffic falls. **Nothing.** No Amazon Associates trend, no booking-commission figure, no email RPM. Any 2027 revenue plan built on this report is built on a hole, and I'd rather say so than dress up an inference.

Also: every source here samples **news publishers**. A 75-post regional fishing affiliate site is outside every sample. All percentages are directional, never benchmarks.

And **Google AI Mode — the format most likely to dominate 2027 — is effectively unmeasured** in every source. Both RCTs either exclude it or call their AI Mode arm exploratory.

---

## The strategic problem this exposes

Our stated edge is **verified, current regulation data**. That is a factual-answer format — precisely what an AI Overview summarizes best and most completely.

**Our strongest differentiator may also be our most exposed asset.** A regulation lookup is the ideal AIO query: short factual answer, authoritative source available, zero reason to click through once the number is on screen. Every hour we spend making the regulation data more accurate and more current may be making it more summarizable.

I want to be careful here: **no source in this research separates regulation queries from species-guide queries.** This is a hypothesis the research raised, not a finding it established. But it's the question that decides 2027, and it inverts the obvious content strategy if true.

The second hypothesis, same status: the query-length gradient implies **charter-booking queries are far less AIO-exposed** than species guides — commercial and local intent, shorter queries, a transaction Google can't complete inline. If true, that argues for reweighting toward FishingBooker commissions. No verified figure in this report supports or refutes it.

---

## What I'd do about it

**Both hypotheses are testable against our own data, for free.** We have GSC through the Site Kit reader. We can segment our actual impressions and CTR by query class — regulation lookups vs species guides vs charter intent — and see which are bleeding. That answers the two questions this research couldn't, using the one dataset that is actually about *us* rather than about news publishers.

That's where I'd start, before writing a single word of 2027 content strategy.

Beyond that, what the evidence supports:
1. **Stop treating AI visibility as a traffic plan.** Citation delivers ~8% of clicks on AIO queries. Justify any such effort as brand value or not at all.
2. **Don't build on llms.txt.** Keep the file if we have one; count it as nothing.
3. **Reduce dependence on informational search clicks** — email, direct/brand demand, and conversion per visit — rather than trying to win back the click.
4. **Build the non-summarizable material we lack.** Original photography, named-author field testing, real trip detail. The industry's collective judgment (+91 on original on-the-ground reporting) points straight at our known weakness. This is also the honest answer to the 47% missing-featured-image gap: original photos are both a design fix and a moat.

What I would *not* do is write a 2027 revenue plan off this report. Angle 4 returned nothing, and inventing confidence there would be worse than admitting the gap.

---

## Sources
- [ProMarket — Agarwal & Sen summary](https://www.promarket.org/2026/08/17/how-to-preserve-the-online-information-ecosystem-in-the-presence-of-google-ai-overviews/) · [second RCT, arXiv:2608.18352](https://arxiv.org/abs/2608.18352) · [PPC Land writeup](https://ppc.land/researchers-find-google-ai-overviews-cut-publisher-clicks-39-8/)
- [Pew Research — AI summaries and clicks](https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/) · [Ahrefs AI Overviews study](https://ahrefs.com/blog/ai-overviews-study/)
- [Chartbeat — pageviews and AI impact](https://www.chartbeat.com/resources/articles/pageviews-down-ai-impact/) · [Nieman Lab](https://www.niemanlab.org/2026/03/ai-sources-like-chatgpt-account-for-less-than-1-of-publishers-pageviews-chartbeat-says/) · [Axios](https://www.axios.com/2026/03/17/chartbeat-search-traffic-ai-chatbots)
- [Ahrefs llms.txt study](https://ahrefs.com/blog/llmstxt-study/) · [SE Ranking llms.txt](https://visible.seranking.com/blog/llms-txt/) · [Google AI features docs](https://developers.google.com/search/docs/appearance/ai-features)
- [Reuters Institute Trends & Predictions 2026](https://reutersinstitute.politics.ox.ac.uk/journalism-media-and-technology-trends-and-predictions-2026)
