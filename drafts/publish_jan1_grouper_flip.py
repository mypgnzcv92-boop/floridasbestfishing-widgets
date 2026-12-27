#!/usr/bin/env python3
"""The January 1, 2027 grouper flip — 2026-12-27.

  python3 drafts/publish_jan1_grouper_flip.py            # dry run
  python3 drafts/publish_jan1_grouper_flip.py --publish  # apply

On January 1 the Atlantic loses red AND black grouper (Jan 1 - Apr 30, including all
Monroe County state waters on BOTH sides of the Keys), Gulf scamp and yellowmouth close
by executive order (Jan 1 - Jun 30, 2027), and Gulf black grouper closes in federal
waters (Jan 1 - Jun 30). Nothing on the site covered any of it.

All figures FWC-verified 2026-12-27 from /fishing/saltwater/recreational/groupers/.

311  the grouper species guide — regs block replaced wholesale. It carried THREE wrong
     figures: Gulf gag "Sept 1-14 state / Sept 1-Oct 1 federal" (never true after FWC's
     August EO), Atlantic gag "May 1-Aug 2" (FWC prints Aug 1), and a federal red grouper
     "Feb-March closure" that FWC's current page does not state at all.
345  the "what's still open" table + the stale October lines
829  the lede and the year-round claim, scoped properly to state waters
273  stale anchor text on the offshore hub
"""
import os, re, sys, json, base64, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLISH = '--publish' in sys.argv
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36')
ENV = {}
for line in open(os.path.join(ROOT, '.env'), encoding='utf-8'):
    line = line.strip()
    if '=' in line and not line.startswith('#'):
        k, _, v = line.partition('='); ENV[k.strip()] = v.strip().strip('"\'')
BASE = ENV['WP_URL'].rstrip('/')
AUTH = 'Basic ' + base64.b64encode(
    f"{ENV['WP_USERNAME']}:{ENV['WP_APP_PASSWORD'].replace(' ', '')}".encode()).decode()

def api(path, method='GET', data=None):
    r = urllib.request.Request(BASE + path,
                               data=json.dumps(data).encode() if data is not None else None,
                               method=method)
    r.add_header('User-Agent', UA); r.add_header('Authorization', AUTH)
    if data is not None: r.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(r, timeout=180) as resp:
            t = resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code} on {method} {path}\n{e.read().decode("utf-8","replace")[:800]}')
    return json.loads(t) if t.strip().startswith(('{', '[')) else t

def raw(pid, kind='posts'):
    return api(f'/wp-json/wp/v2/{kind}/{pid}?context=edit&_fields=content')['content']['raw']

EDITS = []
def edit(label, pid, old, new, kind='posts'):
    EDITS.append((label, pid, old, new, kind))
META = []
def meta(label, pid, **kw): META.append((label, pid, kw))

# ───────────────────────── 311 — the species guide's regs block
OLD_311 = """<h2>2026 grouper seasons &amp; limits (verify before you go)</h2>
<p>Grouper rules are layered (state vs. federal, Gulf vs. Atlantic) and change often, so treat this as a starting point and <strong>confirm the current dates and limits on the <a href="https://myfwc.com/fishing/saltwater/recreational/groupers/" target="_blank" rel="noopener">FWC groupers page</a> before every trip:</strong></p>
<ul>
  <li><strong>Gag (Gulf):</strong> short fall season — state waters open <strong>Sept. 1–14, 2026</strong>; federal waters Sept. 1–Oct. 1. Minimum 24&Prime; TL.</li>
  <li><strong>Gag (Atlantic):</strong> federal season set at 93 days, <strong>May 1–Aug. 2, 2026</strong>.</li>
  <li><strong>Red grouper (Gulf):</strong> open year-round in state waters (federal has a Feb–March closure). 20&Prime; TL.</li>
  <li><strong>Bag limits:</strong> Gulf is a <strong>4-fish aggregate</strong> across grouper species, with red grouper now capped at <strong>2</strong> within that total; the Atlantic uses a <strong>3-fish grouper/tilefish aggregate</strong> with only <strong>1 gag or black</strong> allowed.</li>
</ul>"""

NEW_311 = """<h2>Grouper Seasons &amp; Limits (verify before you go)</h2>

<p>Grouper is the most layered rule set in Florida saltwater &mdash; state against federal, Gulf against Atlantic, plus area closures and executive orders that move dates mid-year. Here is where everything stands, and <strong>the January 1 changes are the ones to read twice.</strong></p>

<div style="background:#F4EFE6;border-left:4px solid #0B2A3C;padding:14px 18px;margin:18px 0;border-radius:4px;">
<strong>&#9888;&#65039; What changes on January 1, 2027:</strong> Atlantic <strong>red and black grouper close</strong> until April 30. Gulf <strong>scamp and yellowmouth close</strong> until June 30 by executive order. Gulf <strong>black grouper closes in federal waters</strong> until June 30 &mdash; state waters stay open. And the Gulf red grouper area called <strong>&ldquo;The Edges&rdquo; closes</strong> until April 30.
</div>

<h3>Gulf of Mexico</h3>
<p>Gulf state waters run from shore to <strong>nine miles</strong>, and these rules exclude all state waters of Monroe County, which follow the Atlantic rules instead.</p>
<table>
<thead><tr><th>Species</th><th>Season</th><th>Size</th><th>Daily bag</th></tr></thead>
<tbody>
<tr><td><strong>Gag</strong></td><td>FWC prints it as <strong>&ldquo;closed until September 1, 2027&rdquo;</strong></td><td>24&Prime; TL</td><td>2 within the aggregate</td></tr>
<tr><td><strong>Red</strong></td><td>Open year-round. <strong>&ldquo;The Edges&rdquo; closes Jan 1 &ndash; Apr 30</strong>; Madison Swanson and Steamboat Lump are closed year-round</td><td>20&Prime; TL</td><td>2 within the aggregate</td></tr>
<tr><td><strong>Black</strong></td><td><strong>State:</strong> open year-round. <strong>Federal: closed Jan 1 &ndash; Jun 30</strong></td><td>24&Prime; TL</td><td>4 within the aggregate</td></tr>
<tr><td><strong>Scamp &amp; yellowmouth</strong></td><td><strong>Closed Jan 1 &ndash; Jun 30, 2027</strong> by FWC executive order, matching the new federal season</td><td>16&Prime; TL</td><td>Within the aggregate</td></tr>
</tbody>
</table>
<p><strong>Gulf aggregate:</strong> no more than <strong>4 grouper per person per day</strong> across all species combined. Charter captain and crew get a zero bag limit in state waters.</p>

<h3>Atlantic &mdash; and all of Monroe County</h3>
<p>This is the trap. FWC's Atlantic grouper rules cover Atlantic state and federal waters <em>and</em> <strong>all state waters off Monroe County, on both the Atlantic and the Gulf sides of the Keys.</strong> If you fish the back side of the Keys you are under Atlantic grouper rules, not Gulf ones.</p>
<table>
<thead><tr><th>Species</th><th>Season</th><th>Size</th><th>Daily bag</th></tr></thead>
<tbody>
<tr><td><strong>Gag</strong></td><td>Open <strong>May 1 &ndash; August 1</strong></td><td>24&Prime; TL</td><td>1 gag <em>or</em> black within the 3-fish aggregate</td></tr>
<tr><td><strong>Black</strong></td><td>Open <strong>May 1 &ndash; December 31</strong> &rarr; <strong>closed Jan 1 &ndash; Apr 30</strong></td><td>24&Prime; TL</td><td>1 gag <em>or</em> black within the 3-fish aggregate</td></tr>
<tr><td><strong>Red</strong></td><td>Open <strong>May 1 &ndash; December 31</strong> &rarr; <strong>closed Jan 1 &ndash; Apr 30</strong></td><td>20&Prime; TL</td><td>Up to 3 within the 3-fish aggregate</td></tr>
</tbody>
</table>
<p><strong>Atlantic aggregate:</strong> no more than <strong>3 grouper or tilefish per person per day</strong> combined. Since October 28 there is also a <strong>combined two-fish vessel limit on gag and black grouper</strong>, and <strong>for-hire captain and crew may not retain</strong> a bag limit.</p>

<p>FWC's January closure covers red, black, yellowfin, yellowmouth, scamp, rock hind, red hind, coney and graysby. One practical allowance inside it: if you harvest grouper legally in <strong>open federal Gulf waters</strong> you may return to port in Monroe County through closed Atlantic state waters, as long as the vessel runs directly to port without stopping to fish.</p>

<p><em>All of the above verified against <a href="https://myfwc.com/fishing/saltwater/recreational/groupers/" target="_blank" rel="noopener">FWC's groupers page</a> on <strong>December 27, 2026</strong>. Grouper dates move by executive order more than any other Florida fishery &mdash; confirm before every trip, and see our <a href="/florida-fishing-seasons-calendar/">Florida saltwater season calendar</a> for the rest of the year.</em></p>"""

edit('311 — regs block rewritten (3 wrong figures removed)', 311, OLD_311, NEW_311)

edit('311 — stale "2026 seasons" in the intro', 311,
     'Here\u2019s how to catch <strong>gag, red, and black grouper in Florida</strong> \u2014 tackle, baits, depths, and the 2026 seasons.',
     'Here\u2019s how to catch <strong>gag, red, and black grouper in Florida</strong> \u2014 tackle, baits, depths, and the current seasons on both coasts.')

meta('311', 311,
     excerpt=('Grouper live in the rocks and try to drag you back into them. How to win that fight '
              '\u2014 tackle, baits, depths, and where every Gulf and Atlantic season stands now.'),
     seo_title='How to Catch Grouper in Florida: Gag, Red & Black',
     focus_kw='how to catch grouper in florida',
     seo_desc=('Gag, red and black grouper in Florida: the tackle that stops them, the baits and '
               'depths, and current Gulf and Atlantic seasons including the January closures.'))

# ───────────────────────── 345 — the gag season post
edit('345 — "what\'s still open" table, now Jan 1 aware', 345,
     """<tr><td><strong>Red grouper</strong></td><td>Open year-round</td><td>20&Prime; TL, 2 per person inside the 4-grouper aggregate</td></tr>
<tr><td><strong>Black grouper</strong></td><td>Open year-round</td><td>24&Prime; TL, inside the same 4-grouper aggregate</td></tr>
<tr><td><strong>Greater amberjack</strong></td><td>Through <strong>October 13</strong></td><td>34&Prime; fork length, 1 per person</td></tr>
<tr><td><strong>Red snapper</strong></td><td>Fall schedule &mdash; daily to Oct 4, daily again Oct 9&ndash;22, then weekends</td><td>16&Prime; TL, 2 per person</td></tr>""",
     """<tr><td><strong>Red grouper</strong></td><td>Open year-round in Gulf state waters. <strong>&ldquo;The Edges&rdquo; closes Jan 1 &ndash; Apr 30</strong></td><td>20&Prime; TL, 2 per person inside the 4-grouper aggregate</td></tr>
<tr><td><strong>Black grouper</strong></td><td>Gulf <strong>state</strong> waters year-round. <strong>Federal waters close Jan 1 &ndash; Jun 30</strong></td><td>24&Prime; TL, 4 per person inside the same aggregate</td></tr>
<tr><td><strong>Scamp &amp; yellowmouth</strong></td><td><strong>Closed Jan 1 &ndash; Jun 30, 2027</strong> by executive order</td><td>16&Prime; TL, inside the aggregate</td></tr>
<tr><td><strong>Greater amberjack</strong></td><td>Gulf season ran Sep 1 &ndash; Oct 13; <strong>no 2027 dates posted</strong></td><td>34&Prime; fork length, 1 per person</td></tr>
<tr><td><strong>Red snapper</strong></td><td>Daily <strong>Dec 1 &ndash; 31</strong>, then <strong>Jan 1 &ndash; 4, 2027</strong></td><td>16&Prime; TL, 2 per person</td></tr>""")

edit('345 — table verification date', 345,
     '<p><em>All four verified against FWC on September 30, 2026.</em></p>',
     '<p><em>All five verified against FWC on December 27, 2026. The January dates above are the ones to watch \u2014 see our <a href="/florida-fishing-seasons-calendar/">season calendar</a> for every other fishery.</em></p>')

edit('345 — stale "before October 13" urgency line', 345,
     '<p><strong>If you only get one more offshore day this year, make it before October 13</strong> &mdash; that is the last day amberjack and red snapper and both year-round groupers are all legal on the same trip.</p>',
     '<p><strong>If you only get one more offshore day before the new year, take it now</strong> &mdash; Gulf red snapper runs daily to December 31 and then only January 1&ndash;4, and January 1 is also when scamp and yellowmouth shut and black grouper closes in federal water. The first week of January is the thinnest the Gulf bottom box gets all year.</p>')

edit('345 — gag catch-and-release line, now with FWC\'s date', 345,
     'Both coasts are now shut, and gag is catch-and-release statewide until the 2027 seasons are announced.',
     'Both coasts are now shut. FWC prints the Gulf season as <strong>&ldquo;closed until September 1, 2027&rdquo;</strong>, and the Atlantic reopens <strong>May 1</strong> \u2014 so gag is catch-and-release statewide for the whole winter and spring.')

edit('345 — verification date', 345,
     "FWC's grouper page</a> on September 30, 2026.",
     "FWC's grouper page</a> on December 27, 2026.")

edit('345 — bottom line', 345,
     '<p>Meanwhile the structure is still worth running to: <strong>red and black grouper are open year-round, amberjack runs to October 13, and red snapper is on its fall schedule into January.</strong> Gag is simply the one you photograph and send back.</p>',
     '<p>Meanwhile the structure is still worth running to \u2014 with one eye on the calendar. <strong>Red grouper is open year-round in Gulf state waters and black grouper is too, though black shuts in federal water on January 1, scamp and yellowmouth close the same day until June 30, and red snapper has only January 1\u20134 left.</strong> Gag is simply the one you photograph and send back, until September 2027.</p>')

meta('345', 345,
     excerpt=('Gulf gag is closed until September 2027 and the Atlantic until May. The confirmed '
              'dates, the limits, and which Gulf bottom fish you can still keep this winter.'),
     seo_title='Florida Gag Grouper Season: Closed Until 2027',
     focus_kw='florida gag grouper season',
     seo_desc=('Gulf gag grouper is closed until September 1, 2027 and the Atlantic until May 1. '
               'The 2026 dates, the limits, and what is still open on the same structure.'))

# ───────────────────────── 829 — the tackle guide
edit('829 — lede, now Jan 1 aware', 829,
     'Gulf gag closed on October 1, but red grouper, black grouper and amberjack are all still fair game over the same structure',
     'Gulf gag is closed until September 2027, but red grouper and black grouper are still fair game over the same structure \u2014 with January 1 caveats worth knowing')

edit('829 — year-round claim, scoped and dated', 829,
     '<strong>Red grouper (20&Prime; TL) and black grouper (24&Prime; TL) are open year-round</strong> in Gulf state waters, 2 and 4 per person respectively inside the same 4-grouper aggregate, and the <strong>State Reef Fish Angler',
     '<strong>Red grouper (20&Prime; TL) and black grouper (24&Prime; TL) are open year-round in Gulf state waters</strong>, 2 and 4 per person respectively inside the same 4-grouper aggregate. <strong>Two January 1 caveats:</strong> black grouper closes in Gulf <em>federal</em> waters from January 1 to June 30, and scamp and yellowmouth close in Gulf state waters over the same window by executive order. On the Atlantic side &mdash; and in all Monroe County state waters, both sides of the Keys &mdash; red and black grouper close January 1 to April 30. The State Reef Fish Angler')

meta('829', 829,
     excerpt=('A grouper setup is a lifting tool, not a casting tool. What to have rigged for Gulf '
              'bottom fishing \u2014 and the one free permit most people forget.'))

# ───────────────────────── 273 — offshore hub anchor text
edit('273 — stale anchor text', 273,
     'Florida Gag Grouper Season 2026: Gulf Reopens Sept 1 \u2014 Dates, Limits &#038; Rules',
     'Florida Gag Grouper Season: Closed Until 2027 \u2014 Dates, Limits &#038; Rules',
     kind='pages')

def gate(label, t, d):
    ok = True
    print('   %s %s: SEO title %d' % ('\u2713' if len(t) <= 60 else '\u274c', label, len(t)))
    if len(t) > 60: ok = False
    print('   %s %s: meta %d' % ('\u2713' if 120 <= len(d) <= 160 else '\u274c', label, len(d)))
    if not (120 <= len(d) <= 160): ok = False
    return ok

def main():
    print('\n%s\n  January 1 grouper flip \u2014 %s\n%s' %
          ('=' * 74, 'PUBLISH' if PUBLISH else 'DRY RUN', '=' * 74))
    ok = True
    print('\n\u2500\u2500 GATE \u2500\u2500')
    for label, pid, kw in META:
        if 'seo_title' in kw and not gate('post %s' % pid, kw['seo_title'], kw['seo_desc']): ok = False
    print('\n\u2500\u2500 SINGLE-MATCH EDITS \u2500\u2500')
    cache = {}
    for label, pid, old, new, kind in EDITS:
        k = (kind, pid)
        if k not in cache: cache[k] = raw(pid, kind)
        n = cache[k].count(old)
        print('   %s %s%s' % ('\u2713' if n == 1 else '\u274c', label,
                              '' if n == 1 else ' \u2014 expected 1 match, got %d' % n))
        if n != 1: ok = False
        else: cache[k] = cache[k].replace(old, new)
    if not ok: sys.exit('\n\u274c Gate failed \u2014 nothing written.')
    print('\n\u2705 All checks passed. %d edits, %d meta updates.' % (len(EDITS), len(META)))
    if not PUBLISH:
        print('\nDry run only \u2014 re-run with --publish to apply.\n'); return

    print('\n%s\n  APPLYING\n%s' % ('=' * 74, '=' * 74))
    byid = {}
    for label, pid, old, new, kind in EDITS:
        byid.setdefault((kind, pid), []).append((label, old, new))
    for (kind, pid), lst in byid.items():
        body = raw(pid, kind)
        for label, old, new in lst:
            n = body.count(old)
            if n != 1: sys.exit('\u274c %s: expected 1 match, got %d \u2014 aborting' % (label, n))
            body = body.replace(old, new)
            print('   \u2713 %s' % label)
        api('/wp-json/wp/v2/%s/%s' % (kind, pid), 'POST', data={'content': body})
        print('   \u2192 %s %s written (%d edits)' % (kind, pid, len(lst)))
    for label, pid, kw in META:
        if 'excerpt' in kw:
            api('/wp-json/wp/v2/posts/%s' % pid, 'POST', data={'excerpt': kw['excerpt']})
            print('   \u2713 %s excerpt updated' % label)
        if 'seo_title' in kw:
            api('/wp-json/rankmath/v1/updateMeta', 'POST', data=dict(
                objectID=pid, objectType='post', meta={
                    'rank_math_title': kw['seo_title'],
                    'rank_math_description': kw['seo_desc'],
                    'rank_math_focus_keyword': kw['focus_kw'],
                    'rank_math_rich_snippet': '',
                    'rank_math_snippet_article_type': ''}))
            print('   \u2713 %s Rank Math updated' % label)
    api('/wp-json/fbf/v1/flush-cache', 'POST', data={})
    print('\n   \u2713 cache flush queued\n')

main()
