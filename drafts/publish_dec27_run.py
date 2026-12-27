#!/usr/bin/env python3
"""FBF content run — 2026-12-27. The December stale-season sweep + two new pillars.

  python3 drafts/publish_dec27_run.py            # dry run, writes nothing
  python3 drafts/publish_dec27_run.py --publish  # apply

Re-runnable. Every content edit asserts EXACTLY ONE match before writing, so a second
pass aborts instead of double-applying. The two wholesale rewrites (331, 302) are guarded
by a SHA of the live content, so they refuse to run if anyone edited the post since the
drafts were cut. Post creation and media upload are idempotent on slug.

ITEM 1  snook sweep       331 rewrite + 313, 501, 1629, 346 ride-alongs
ITEM 2  red snapper       302 rewrite + 172 Gulf table / Atlantic h3 / dup disclosure
ITEM 3  flounder          314 — ten edits, December reopen reframe
ITEM 4  NEW               /florida-winter-fishing-guide/
ITEM 5  NEW               /florida-fishing-seasons-calendar/
BONUS   537 — removes an invented first-hand claim (CONTENT-ROUTINE §2 red line)
"""
import os, re, sys, json, base64, hashlib, mimetypes, urllib.request, urllib.error, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLISH = '--publish' in sys.argv
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36')

ENV = {}
for line in open(os.path.join(ROOT, '.env'), encoding='utf-8'):
    line = line.strip()
    if '=' in line and not line.startswith('#'):
        k, _, v = line.partition('=')
        ENV[k.strip()] = v.strip().strip('"\'')
BASE = ENV['WP_URL'].rstrip('/')
AUTH = 'Basic ' + base64.b64encode(
    f"{ENV['WP_USERNAME']}:{ENV['WP_APP_PASSWORD'].replace(' ', '')}".encode()).decode()

def api(path, method='GET', data=None, raw_body=None, ctype=None, extra=None):
    url = path if path.startswith('http') else BASE + path
    body = raw_body if raw_body is not None else (json.dumps(data).encode() if data is not None else None)
    r = urllib.request.Request(url, data=body, method=method)
    r.add_header('User-Agent', UA); r.add_header('Authorization', AUTH)
    if ctype: r.add_header('Content-Type', ctype)
    elif data is not None: r.add_header('Content-Type', 'application/json')
    for k, v in (extra or {}).items(): r.add_header(k, v)
    try:
        with urllib.request.urlopen(r, timeout=180) as resp:
            t = resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code} on {method} {url}\n{e.read().decode("utf-8","replace")[:900]}')
    return json.loads(t) if t.strip().startswith(('{', '[')) else t

def draft(name):
    return open(os.path.join(ROOT, 'drafts', name), encoding='utf-8').read()

def get_raw(pid, kind='posts'):
    return api(f'/wp-json/wp/v2/{kind}/{pid}?context=edit&_fields=content')['content']['raw']

# ───────────────────────────────────────────────────────── edits
EDITS = []      # (label, pid, old, new)
def edit(label, pid, old, new):
    EDITS.append((label, pid, old, new))

REPLACE = []    # (label, pid, guard_sha16, new_content)
def replace(label, pid, guard, new):
    REPLACE.append((label, pid, guard, new))

META = []       # (label, pid, dict)
def meta(label, pid, **kw):
    META.append((label, pid, kw))

# ═══════════════════════════ ITEM 1 — the snook sweep ═══════════════════════════
replace('331 snook pillar — full winter-closure rewrite', 331,
        '8c0994e7b47a41c2', draft('snook-331-winter-closure.html'))

meta('331', 331,
     title='Florida Snook Season: Closed Statewide — Here\u2019s When Each Region Reopens',
     excerpt=('The Gulf shut on December 1 and the Atlantic on December 15, so the whole state is '
              'release-only. Here is exactly when your region comes back, and how to fish it meanwhile.'),
     seo_title='Florida Snook Season 2027: When Each Region Reopens',
     focus_kw='florida snook season',
     seo_desc=('Snook harvest is closed in all nine Florida regions. The Atlantic reopens February 1, '
               'the Gulf March 1. Slots, permit rules and the winter release game.'))

# --- 313 night snook
edit('313 h2 — season is open', 313,
     '<h2>What you can keep now that the season is open</h2>',
     '<h2>What you can keep \u2014 and right now that is nothing</h2>')

edit('313 table row — Charlotte Harbor open since Oct 1', 313,
     '<td><strong>Open</strong> — since <strong>Oct 1</strong></td>',
     '<td><strong>Closed</strong> — reopens <strong>Mar 1</strong></td>')

edit('313 table row — Gulf regions open', 313,
     '<tr><td>Panhandle, Big Bend, Tampa Bay, Sarasota Bay</td><td><strong>Open</strong></td><td>28–33&Prime;</td></tr>',
     '<tr><td>Panhandle, Big Bend, Tampa Bay, Sarasota Bay</td><td><strong>Closed</strong> — reopens <strong>Mar 1</strong></td><td>28–33&Prime;</td></tr>')

edit('313 table row — Atlantic regions open', 313,
     '<tr><td>Southeast, Indian River Lagoon, Northeast</td><td><strong>Open</strong></td><td>28–32&Prime;</td></tr>',
     '<tr><td>Southeast, Indian River Lagoon, Northeast</td><td><strong>Closed</strong> — reopens <strong>Feb 1</strong></td><td>28–32&Prime;</td></tr>')

edit('313 lede — reopens September 1', 313,
     'For three months you could look but not touch. That ends tonight. <strong>Snook harvest reopens September 1</strong> across most of Florida — and <strong>night snook fishing</strong> is where the season really pays off: a dock light, a moving tide, and the biggest linesiders of the year feeding hard in the dark. Here\'s where to find them, what you can legally put on ice, and the one cast that catches them.',
     '<strong>Snook harvest is closed statewide right now</strong> \u2014 the Gulf since December 1, the Atlantic since December 15 \u2014 but <strong>night snook fishing</strong> does not stop, and winter is when the dock lights earn their keep. A light, a moving tide, and the biggest linesiders of the year feeding in the dark. Here\'s where to find them, what the rules are until each coast reopens, and the one cast that catches them.')

edit('313 verified date', 313,
     'FWC\'s snook page</a> on <strong>September 30, 2026</strong>.',
     'FWC\'s snook page</a> on <strong>December 27, 2026</strong>.')

edit('313 prose — whole state is now open', 313,
     'Charlotte Harbor and the Southwest — Boca Grande, Pine Island Sound, Naples, Marco and the Ten Thousand Islands — came in on October 1, so the whole state is now open. The Gulf regions close again on <strong>December 1</strong>, the Atlantic on <strong>December 15</strong>.',
     'Every region is shut: the six Gulf regions closed on <strong>December 1</strong> and reopen <strong>March 1</strong>, while the three Atlantic regions closed on <strong>December 15</strong> and reopen <strong>February 1</strong>. Until then every snook goes back, whatever size it is.')

edit('313 bottom line', 313,
     '<strong>Bottom line:</strong> snook is open for harvest in every region of Florida right now, and the best of it happens after dark. Find a lit dock, bridge or pier on a moving tide, cast past the light, swim your lure back through the shadow line at current speed, and hang on. Bring the permit and bring a tape measure — the slot is tight, and the season shuts again on December 1 (Gulf) and December 15 (Atlantic).',
     '<strong>Bottom line:</strong> snook is closed to harvest everywhere in Florida right now, but the night bite is still the best of the year \u2014 and a release fishery after dark is still a fishery. Find a lit dock, bridge or pier on a moving tide, cast past the light, swim your lure back through the shadow line at current speed, and hang on. Keep every fish in the water, keep the fights short in cold water, and mark your calendar: the Atlantic reopens February 1, the Gulf March 1.')

meta('313', 313,
     excerpt=('Snook harvest is closed statewide \u2014 but the best snook fishing of the winter still '
              'happens after dark. Dock lights, bridges, piers, and the rules until each coast reopens.'))

# --- 501 mullet run
edit('501 table cell — harvest now open', 501,
     '<td>Builds hard. Snook harvest now open in most regions. Schools thicken and predators commit.</td>',
     '<td>Builds hard. Snook harvest was open in most regions through this stretch. Schools thicken and predators commit.</td>')

edit('501 bullet — harvest open as run peaks', 501,
     'Big linesiders line the troughs and inlets to ambush mullet, and harvest is open in most regions right as the run peaks. New to them? Start with the <a href="/how-to-catch-snook-florida/">complete snook guide</a>.',
     'Big linesiders line the troughs and inlets to ambush mullet, and through the autumn run harvest is open in most regions. <strong>Snook is closed statewide from December</strong> \u2014 the Atlantic reopens February 1, the Gulf March 1 \u2014 so a winter fish goes back. New to them? Start with the <a href="/how-to-catch-snook-florida/">complete snook guide</a>.')

edit('501 bottom line — open in every region now', 501,
     'Snook harvest is open in every region of Florida now, through December 1 on the Gulf and December 15 on the Atlantic. There is no better month all year to catch the fish of your life from dry sand.',
     'Snook harvest runs alongside the autumn run \u2014 to December 1 on the Gulf and December 15 on the Atlantic, after which the whole state is release-only until February. There is no better month all year to catch the fish of your life from dry sand.')

# --- 1629 jetty
edit('1629 — snook open in all nine regions', 1629,
     '<strong>Snook harvest is open in all nine management regions</strong> — the Gulf from Sarasota north and the whole Atlantic opened Sept 1, and <strong>Charlotte Harbor and Southwest came in on Oct 1</strong>. The slot is 28&ndash;33&Prime; total length on the Gulf and 28&ndash;32&Prime; on the Atlantic; one fish per person per day; a snook permit is required on top of your saltwater licence. The Gulf closes again Dec 1, the Atlantic Dec 15. (FWC, verified 2026-09-30.)',
     '<strong>Snook harvest is closed in all nine management regions</strong> \u2014 the Gulf closed Dec 1 and reopens <strong>Mar 1</strong>, the Atlantic closed Dec 15 and reopens <strong>Feb 1</strong>. The slot for opening morning is 28&ndash;33&Prime; total length on the Gulf and 28&ndash;32&Prime; on the Atlantic; one fish per person per day; a snook permit is required on top of your saltwater licence. (FWC, verified 2026-12-27.)')

# --- 346 amberjack
edit('346 lede — Gulf open through Oct 13', 346,
     "And with the Gulf season open through October 13, now's the time to get ready.",
     'The Gulf season is closed for the year, but the <strong>Atlantic stays open right through the winter</strong> \u2014 so one coast still has a keeper on the table.')

edit('346 — both coasts open right now', 346,
     '<p>Both coasts are open right now &mdash; the Gulf through <strong>October 13</strong>, the Atlantic through December. Outside those windows Gulf AJ is <strong>catch-and-release</strong>, which is still a blast and good practice for the next opener.</p>',
     '<p>The two coasts are on completely different calendars. The <strong>Gulf season ran September 1 to October 13, 2026</strong> and FWC has not posted 2027 dates \u2014 Gulf amberjack is set by executive order each year, so watch FWC rather than assuming last year\u2019s window repeats. The <strong>Atlantic is open January through March and May through December</strong>, closed only in April. Outside an open window AJ is <strong>catch-and-release</strong>, which is still a blast and good practice for the next opener.</p>')

edit('346 bottom line — keep on both coasts right now', 346,
     'available to keep on both coasts right now &mdash; the Gulf through October 13.',
     'available to keep on the Atlantic right through the winter, with the Gulf closed until FWC sets a new season.')

meta('346', 346,
     excerpt=('Meet the \u201creef donkey\u201d \u2014 the hardest, most honest pull in Florida\u2019s offshore '
              'game. Where to find them, the gear that survives one, and which coast you can keep one on.'),
     seo_title='How to Catch Amberjack in Florida: Regs & Rigs',
     focus_kw='how to catch amberjack in florida',
     seo_desc=('Greater amberjack are the hardest pull in Florida\u2019s offshore game. The Atlantic '
               'season is open, the Gulf is closed \u2014 plus the tackle that survives one.'))

# ═══════════════════════════ ITEM 2 — red snapper ═══════════════════════════
replace('302 Atlantic red snapper — full December rewrite', 302,
        '45f873889c92e915', draft('atlantic-red-snapper-302-december.html'))

meta('302', 302,
     title='Atlantic Red Snapper Season Extended: December 1\u201331, 2026',
     excerpt=('Thirty-one more days, one fish, no minimum size \u2014 and still no keeping one unless you '
              'declare the trip first. Florida\u2019s December extension, in full.'),
     seo_title='Atlantic Red Snapper Season: Dec 1-31 Extension',
     focus_kw='atlantic red snapper season',
     seo_desc=('FWC extended Florida\u2019s Atlantic red snapper season to December 1-31: one fish, '
               'no size limit, and you must declare every trip before leaving the dock.'))

# --- 172 Gulf
edit('172 — duplicate top-of-post disclosure (house rule: bottom only)', 172,
     '<p><em>Affiliate disclosure: We earn commissions on qualifying Amazon purchases at no extra cost to you.</em></p>\n\n',
     '')

edit('172 Gulf fall table — superseded weekend blocks', 172,
     '<tr><td>Fall Continued</td><td>Oct 9&ndash;22 (daily); Oct 23&ndash;25 and Oct 30&ndash;Nov 1 (Fri&ndash;Sun); Nov 7&ndash;8, 14&ndash;15, 21&ndash;22; Dec 5&ndash;6, 12&ndash;13, 19&ndash;20 (Sat&ndash;Sun)</td></tr>\n<tr><td>Holiday Windows</td><td>Nov 26–29 (Thanksgiving); Dec 25–27 (Christmas); Jan 1–4, 2027 (daily)</td></tr>',
     '<tr><td>Fall Continued</td><td>Oct 9&ndash;22 (daily); Oct 23&ndash;25 and Oct 30&ndash;Nov 1 (Fri&ndash;Sun); Nov 7&ndash;8, 14&ndash;15, 21&ndash;22 (Sat&ndash;Sun); Nov 26&ndash;29 (Thanksgiving)</td></tr>\n<tr><td><strong>December</strong></td><td><strong>Dec 1 &ndash; 31 (daily)</strong></td></tr>\n<tr><td><strong>January</strong></td><td><strong>Jan 1 &ndash; 4, 2027 (daily)</strong> &mdash; the last days of the season</td></tr>')

edit('172 Atlantic h3 — October-only framing', 172,
     '<strong>Atlantic red snapper is open October 9&ndash;22, 2026</strong> in state and federal waters: <strong>one fish per person, no minimum size</strong>, and you must declare the trip before you leave the dock. Outside that window, harvest is closed &mdash; FWC closed Atlantic state waters on September 22 ahead of the opener.',
     'The 2026 Atlantic season ran in <strong>two blocks: October 9&ndash;22 and December 1&ndash;31</strong>, state and federal waters \u2014 <strong>one fish per person, no minimum size</strong>, and you must declare the trip before you leave the dock. FWC added the December block on November 24 after reviewing October\u2019s harvest. Outside those blocks, harvest is closed.')

edit('172 — Gulf fall season open now', 172,
     'The Atlantic summer window is closed, but the Gulf-side fall season is open now.',
     'The Gulf-side season runs daily through December 31 and again January 1\u20134, 2027.')

edit('172 bottom line — happening right now', 172,
     "<p>The 2026 Gulf red snapper season is a genuine gift to Florida anglers, and it's happening right now. If you haven't been offshore yet this summer, July 31 is your deadline for the summer window. The bite is consistent, the reefs are loaded, and two snappers per person makes for an excellent table-fare haul. Don't sit on this one.</p>",
     '<p>The 2026 Gulf red snapper season has been a genuine gift to Florida anglers \u2014 a summer window, a long autumn, and a daily December that runs to <strong>January 4, 2027</strong> before it shuts. The reefs are loaded and two snappers per person makes for an excellent table-fare haul. Check the date table above before you go, because this season has gaps in it.</p>')

# ═══════════════════════════ ITEM 3 — flounder 314 ═══════════════════════════
edit('314 — duplicate top-of-post disclosure (house rule: bottom only)', 314,
     "<p><em>Heads up: a few links below are affiliate links. Buy through them and we may earn a small commission at no cost to you — it helps keep the lights on. We only recommend gear we'd actually fish.</em></p>\n\n",
     '')

edit('314 lede callout — October 15 deadline', 314,
     '<p><strong>One date to circle: October 15.</strong> Flounder harvest closes statewide that morning and stays shut through November 30. The weeks before it are when the fall push toward the inlets begins — so if you want flounder this year, the window is now. <a href="#fall-run">Jump to the fall-run plan ↓</a></p>',
     '<p><strong>Harvest reopened December 1.</strong> Flounder were closed statewide from October 15 through November 30 while the pre-spawn aggregations formed, and the season is open again now \u2014 14 inches, five per person. The fish coming back into range are the ones returning from the offshore spawn. <a href="#winter-bite">Jump to the winter plan \u2193</a></p>')

edit('314 fall-run h2', 314,
     '<h2 id="fall-run">The fall run: you have until October 14</h2>',
     '<h2 id="winter-bite">The winter bite: harvest is open again</h2>')

edit('314 — closure explainer', 314,
     '<p>The logic for you as an angler follows from that. The route from the backwater to deep water runs through the passes and inlets, so from late September into mid-October the <strong>inlet and pass edges</strong> in the list above matter more every week. The open window is the early part of the migration; the heaviest bunching-up happens after the gate shuts.</p>',
     '<p>The logic for you as an angler follows from that. Harvest is open on either side of the closure, but the fish are in different places. In the autumn window the route from the backwater to deep water runs through the passes, so the <strong>inlet and pass edges</strong> carry the fish. In the winter window \u2014 now \u2014 you are fishing the back end of the same migration: fish trickling back inshore from the spawning grounds, spread thin across deeper holes and channel edges rather than stacked in the passes. Fewer fish in any one spot, a bigger average size, and almost nobody fishing for them.</p>')

edit('314 — move toward the mouth bullet', 314,
     '<li><strong>Move toward the mouth.</strong> Trade the back-bay docks for the sandy drop-offs, jetty sand pockets and bridge pilings nearest the inlet. Our <a href="/florida-jetty-fishing/">jetty fishing guide</a> covers the rock, and the <a href="/florida-pier-fishing-guide/">pier fishing guide</a> covers the structures that span the passes.</li>',
     '<li><strong>Fish deeper than you would in October.</strong> Channel edges, deep dock holes, the scoured sand beside bridge fenders and the jetty sand pockets \u2014 anywhere holding a couple of extra feet of water and a steadier temperature. Our <a href="/florida-jetty-fishing/">jetty fishing guide</a> covers the rock, and the <a href="/florida-pier-fishing-guide/">pier fishing guide</a> covers the structures that span the passes.</li>')

edit('314 — after the 14th bullet', 314,
     '<li><strong>After the 14th, every flounder goes back</strong>, including the one that grabs a redfish bait. Release it quickly and keep it in the water. The season checker near the top of this page flips to closed on its own on October 15.</li>',
     '<li><strong>Go slower still.</strong> Cold water makes an ambush predator even less willing to move. A bait that was crawling in October should be barely creeping in January \u2014 and leave it sitting in the strike zone longer than feels reasonable. The season checker near the top of this page always shows the current status.</li>')

edit('314 — plan-around-it box', 314,
     '<strong>📅 Plan around it:</strong> Open now → <strong>closed October 15 – November 30</strong> → reopens <strong>December 1</strong>. While flounder are off the table, the <a href="/florida-bull-redfish-fall-run/">bull redfish fall run</a> and <a href="/how-to-catch-spotted-seatrout-florida/">seatrout</a> share the same passes and flats.',
     '<strong>\U0001F4C5 The annual pattern:</strong> open <strong>December 1 through October 14</strong> \u2192 <strong>closed October 15 through November 30</strong>, every year, statewide, in state and federal waters. The passes and flats that hold flounder also hold <a href="/how-to-catch-sheepshead-florida/">sheepshead</a> and <a href="/how-to-catch-spotted-seatrout-florida/">seatrout</a> through the winter \u2014 see the <a href="/florida-fishing-seasons-calendar/">season calendar</a> for everything else that is open.')

edit('314 verified date', 314,
     "FWC's flounder page</a> on September 16, 2026.",
     "FWC's flounder page</a> on December 27, 2026.")

edit('314 bottom-line box', 314,
     "They're hiding closer than you think — just get it done before October 15, because after that every one goes back until December.",
     'Harvest is open again \u2014 14 inches, five per person \u2014 and between December and the autumn closure you have ten months to use it.')

edit('314 FishingBooker CTA', 314,
     '<strong>Want a guided flounder trip before the October 15 closure? Compare Jacksonville inshore charters and check open dates →</strong>',
     '<strong>Want someone who knows the winter holes? Compare Jacksonville inshore charters and check open dates \u2192</strong>')

meta('314', 314,
     excerpt=('They don\u2019t chase and they fight like a wet towel, but a doormat flounder is the best '
              'eating fish in the bay. Harvest reopened December 1 \u2014 here is how to catch them.'),
     seo_title='How to Catch Flounder in Florida (2027 Guide)',
     focus_kw='how to catch flounder in florida',
     seo_desc=('Flounder harvest reopened December 1. Where the fish sit in winter, the bait and rig '
               'that hook them, and the current FWC size and bag limits.'))

# ═══════════════════════════ BONUS — §2 red line fix ═══════════════════════════
edit('537 — invented first-hand claim (CONTENT-ROUTINE §2)', 537,
     'On the Treasure Coast in winter I have had the whole bite happen in a 90-minute window on a rising tide and then shut off completely.',
     'On the Treasure Coast in winter, anglers and guides commonly describe the whole bite happening in a 90-minute window on a rising tide and then shutting off completely.')

# ═══════════════════════════ ITEMS 4 & 5 — the new posts ═══════════════════════════
NEW = [
  dict(key='winter',
       slug='florida-winter-fishing-guide',
       title='Florida Winter Fishing Guide: What\u2019s Biting December Through February',
       body='florida-winter-fishing-guide.html',
       category=4,
       seo_title='Florida Winter Fishing: What\u2019s Biting & Open',
       focus_kw='florida winter fishing',
       seo_desc=('Florida winter fishing runs on cold fronts. The four-stage front cycle, what is open '
                 'right now, and the five species worth targeting December to February.'),
       excerpt=('Most anglers fish winter like summer with a jacket on, and catch nothing. The whole '
                'season runs on cold fronts \u2014 here is how to read one and what to target.'),
       image='img/florida-oyster-bar-low-tide-winter.jpg',
       image_slug='florida-oyster-bar-low-tide-winter',
       alt=('Exposed oyster bar at low tide with mangrove shoreline and flat horizon under a clear '
            'winter sky, Robinson Preserve on Florida\u2019s Gulf coast')),
  dict(key='calendar',
       slug='florida-fishing-seasons-calendar',
       title='Florida Saltwater Fishing Season Calendar: Every Open & Closed Date',
       body='florida-fishing-seasons-calendar.html',
       category=4,
       seo_title='Florida Fishing Season Calendar: Every 2027 Date',
       focus_kw='florida fishing season calendar',
       seo_desc=('Every Florida saltwater open and closed date in one place \u2014 snook, grouper, red '
                 'snapper, flounder and stone crab, verified against FWC and dated.'),
       excerpt=('Florida doesn\u2019t have a fishing season, it has about forty. Every open and closed '
                'date in one place, checked against FWC and dated so you can see how fresh it is.'),
       image='img/florida-mangrove-waterway-weedon-island.jpg',
       image_slug='florida-mangrove-waterway-weedon-island',
       alt=('Calm mangrove-lined tidal waterway under a clear blue sky at Weedon Island, '
            'St. Petersburg, Florida')),
]

# ── down-links into the two new posts (§4: 2-3 older posts link DOWN)
edit('1892 sheepshead \u2192 winter guide', 1892,
     'That is the same logic that makes them the backbone of winter <a href="/florida-pier-fishing-guide/">pier fishing</a> and <a href="/florida-jetty-fishing/">jetty fishing</a> in Florida.',
     'That is the same logic that makes them the backbone of winter <a href="/florida-pier-fishing-guide/">pier fishing</a> and <a href="/florida-jetty-fishing/">jetty fishing</a> in Florida \u2014 and the reason they head our <a href="/florida-winter-fishing-guide/">Florida winter fishing guide</a>.')

edit('537 pompano \u2192 winter guide', 537,
     'A cold front that drops the water a few degrees will often turn a dead beach into a wide-open bite two or three days later — right after the water cleans up from the wind.',
     'A cold front that drops the water a few degrees will often turn a dead beach into a wide-open bite two or three days later \u2014 right after the water cleans up from the wind. That front cycle governs every winter fishery in the state; we break it down stage by stage in the <a href="/florida-winter-fishing-guide/">Florida winter fishing guide</a>.')

edit('173 summer guide \u2192 winter guide', 173,
     "<p>Florida in June and July is one of the most diverse fishing periods of the year. Offshore: red snapper season is wide open. Nearshore: tarpon are peaking. In the backcountry: redfish are aggressive and shallow. Go early, fish the tide, and target what's in season. You'll find fish.</p>",
     "<p>Florida in June and July is one of the most diverse fishing periods of the year. Offshore: red snapper season is wide open. Nearshore: tarpon are peaking. In the backcountry: redfish are aggressive and shallow. Go early, fish the tide, and target what's in season. You'll find fish.</p>\n\n<p>When the heat finally breaks, everything inverts \u2014 the clock, the depth and the species. Our <a href=\"/florida-winter-fishing-guide/\">Florida winter fishing guide</a> covers the cold-front playbook, and the <a href=\"/florida-fishing-seasons-calendar/\">Florida saltwater season calendar</a> has every open and closed date in one place.</p>")

edit('568 seatrout regs \u2192 season calendar', 568,
     'If you fish all three, you\'re now tracking three different regional maps — worth an evening with the FWC maps page before the season you care about.',
     'If you fish all three, you\'re now tracking three different regional maps \u2014 worth an evening with the FWC maps page before the season you care about, or a look at our <a href="/florida-fishing-seasons-calendar/">Florida saltwater season calendar</a>, which keeps every region\u2019s dates in one table.')

edit('1788 stone crab \u2192 season calendar', 1788,
     'That is a long window compared with lobster mini-season or scallops, and there is no separate two-day sport season — opening day is the same for everyone.',
     'That is a long window compared with lobster mini-season or scallops, and there is no separate two-day sport season \u2014 opening day is the same for everyone. Every other Florida open and closed date sits alongside it in our <a href="/florida-fishing-seasons-calendar/">saltwater season calendar</a>.')

# ───────────────────────────────────────────────────────── gate checks
def gate(label, seo_title, seo_desc, excerpt, body=None):
    ok = True
    if len(seo_title) > 60:
        print(f'   \u274c {label}: SEO title {len(seo_title)} > 60'); ok = False
    else:
        print(f'   \u2713 {label}: SEO title {len(seo_title)}')
    if not (120 <= len(seo_desc) <= 160):
        print(f'   \u274c {label}: meta {len(seo_desc)} not in 120-160'); ok = False
    else:
        print(f'   \u2713 {label}: meta {len(seo_desc)}')
    if not excerpt.strip():
        print(f'   \u274c {label}: empty excerpt'); ok = False
    else:
        print(f'   \u2713 {label}: excerpt {len(excerpt)}')
    if body is not None:
        h1 = len(re.findall(r'<h1', body, re.I))
        h2 = len(re.findall(r'<h2', body, re.I))
        imgs = re.findall(r'<img[^>]*>', body, re.I)
        noalt = [i for i in imgs if 'alt=' not in i]
        tick, cross = '\u2713', '\u274c'
        print('   %s %s: h1 in body = %d (must be 0)' % (tick if h1 == 0 else cross, label, h1))
        print('   %s %s: h2 count = %d (need 3+)' % (tick if h2 >= 3 else cross, label, h2))
        if noalt:
            print(f'   \u274c {label}: {len(noalt)} img without alt'); ok = False
        if h1 or h2 < 3: ok = False
    return ok

# ───────────────────────────────────────────────────────── run
def main():
    mode = 'PUBLISH' if PUBLISH else 'DRY RUN'
    print(f'\n{"="*78}\n  FBF December 27 run \u2014 {mode}\n{"="*78}')

    all_ok = True

    # 1. gate the new posts and the reframed ones
    print('\n\u2500\u2500 PUBLISH GATE \u2500\u2500')
    for n in NEW:
        body = draft(n['body'])
        if not gate(n['slug'], n['seo_title'], n['seo_desc'], n['excerpt'], body): all_ok = False
        print()
    for label, pid, kw in META:
        if 'seo_title' in kw:
            if not gate(f'post {pid}', kw['seo_title'], kw['seo_desc'], kw.get('excerpt', 'x')): all_ok = False
            print()

    # 2. verify wholesale replaces against the live content
    print('\u2500\u2500 GUARDED REWRITES \u2500\u2500')
    for label, pid, guard, new in REPLACE:
        live = get_raw(pid)
        sha = hashlib.sha256(live.encode()).hexdigest()[:16]
        if sha != guard:
            print(f'   \u274c {label}\n      live sha {sha} != expected {guard}')
            print('      The post changed since the draft was cut. Re-dump and re-diff before publishing.')
            all_ok = False
        else:
            print(f'   \u2713 {label} (sha {sha}, {len(live)} \u2192 {len(new)} bytes)')

    # 3. verify every edit matches exactly once
    print('\n\u2500\u2500 SINGLE-MATCH EDITS \u2500\u2500')
    cache = {}
    replaced_ids = {pid for _, pid, _, _ in REPLACE}
    for label, pid, old, new in EDITS:
        if pid in replaced_ids:
            print(f'   \u274c {label}: post {pid} is also a wholesale replace \u2014 conflict'); all_ok = False; continue
        if pid not in cache: cache[pid] = get_raw(pid)
        n = cache[pid].count(old)
        if n != 1:
            print(f'   \u274c {label}: expected 1 match, got {n}'); all_ok = False
        else:
            print(f'   \u2713 {label}')
            cache[pid] = cache[pid].replace(old, new)

    # 4. new post slugs free
    print('\n\u2500\u2500 NEW POSTS \u2500\u2500')
    for n in NEW:
        found = api('/wp-json/wp/v2/posts?slug=%s&status=publish,draft&_fields=id' % n['slug'])
        n['existing'] = found[0]['id'] if found else None
        state = ('exists as %s' % n['existing']) if n['existing'] else 'slug free'
        print('   %s: /%s/' % (state, n['slug']))
        p = os.path.join(ROOT, 'drafts', n['image'])
        ok_img = os.path.exists(p)
        print('   %s image %s (%d KB)' % ('\u2713' if ok_img else '\u274c', n['image'],
                                          os.path.getsize(p)//1024 if ok_img else 0))

    if not all_ok:
        sys.exit('\n\u274c Gate failed \u2014 nothing written. Fix the above and re-run.')

    print(f'\n\u2705 All checks passed. {len(EDITS)} edits, {len(REPLACE)} rewrites, '
          f'{len(NEW)} new posts, {len(META)} meta updates.')

    if not PUBLISH:
        print('\nDry run only \u2014 nothing written. Re-run with --publish to apply.\n')
        return

    # ---------------------------------------------------------------- APPLY
    print(f'\n{"="*78}\n  APPLYING\n{"="*78}')

    # new posts first, so the down-links point at live URLs
    for n in NEW:
        if n['existing']:
            pid = n['existing']
            print('   = /%s/ already exists as %s' % (n['slug'], pid))
        else:
            r = api('/wp-json/wp/v2/posts', 'POST', data=dict(
                title=n['title'], slug=n['slug'], status='publish',
                categories=[n['category']], content=draft(n['body']), excerpt=n['excerpt']))
            pid = r['id']
            print('   + created /%s/ as post %s' % (n['slug'], pid))
        n['id'] = pid

        # media
        mslug = n['image_slug']
        found = api(f'/wp-json/wp/v2/media?slug={mslug}&_fields=id')
        if found:
            mid = found[0]['id']; print(f'   = media {mid} already uploaded ({mslug})')
        else:
            path = os.path.join(ROOT, 'drafts', n['image'])
            blob = open(path, 'rb').read()
            fn = os.path.basename(path)
            r = api('/wp-json/wp/v2/media', 'POST', raw_body=blob,
                    ctype=mimetypes.guess_type(fn)[0] or 'image/jpeg',
                    extra={'Content-Disposition': f'attachment; filename="{fn}"'})
            mid = r['id']; print(f'   + uploaded media {mid} ({fn})')
            api(f'/wp-json/wp/v2/media/{mid}', 'POST',
                data=dict(alt_text=n['alt'], title=n['alt'][:90], slug=mslug))
        api(f'/wp-json/wp/v2/posts/{pid}', 'POST', data=dict(featured_media=mid))
        print(f'   \u2713 featured image set on {pid}')

        # rank math
        api('/wp-json/rankmath/v1/updateMeta', 'POST', data=dict(
            objectID=pid, objectType='post', meta={
                'rank_math_title': n['seo_title'],
                'rank_math_description': n['seo_desc'],
                'rank_math_focus_keyword': n['focus_kw'],
                'rank_math_rich_snippet': '',
                'rank_math_snippet_article_type': ''}))
        print(f'   \u2713 Rank Math set on {pid}')

    # wholesale rewrites
    for label, pid, guard, new in REPLACE:
        live = get_raw(pid)
        sha = hashlib.sha256(live.encode()).hexdigest()[:16]
        if sha != guard: sys.exit(f'\u274c {label}: sha moved to {sha} mid-run \u2014 aborting')
        api(f'/wp-json/wp/v2/posts/{pid}', 'POST', data=dict(content=new))
        print(f'   \u2713 {label}')

    # single-match edits, grouped per post so each post is written once
    byid = {}
    for label, pid, old, new in EDITS:
        byid.setdefault(pid, []).append((label, old, new))
    for pid, lst in byid.items():
        body = get_raw(pid)
        for label, old, new in lst:
            n = body.count(old)
            if n != 1: sys.exit(f'\u274c {label}: expected 1 match, got {n} \u2014 aborting, nothing further written')
            body = body.replace(old, new)
            print(f'   \u2713 {label}')
        api(f'/wp-json/wp/v2/posts/{pid}', 'POST', data=dict(content=body))
        print(f'   \u2192 post {pid} written ({len(lst)} edits)')

    # titles / excerpts / seo on retrofitted posts
    for label, pid, kw in META:
        payload = {}
        if 'title' in kw: payload['title'] = kw['title']
        if 'excerpt' in kw: payload['excerpt'] = kw['excerpt']
        if payload:
            api('/wp-json/wp/v2/posts/%s' % pid, 'POST', data=payload)
            print('   \u2713 %s: %s updated' % (label, ', '.join(payload)))
        if 'seo_title' in kw:
            api('/wp-json/rankmath/v1/updateMeta', 'POST', data=dict(
                objectID=pid, objectType='post', meta={
                    'rank_math_title': kw['seo_title'],
                    'rank_math_description': kw['seo_desc'],
                    'rank_math_focus_keyword': kw['focus_kw'],
                    'rank_math_rich_snippet': '',
                    'rank_math_snippet_article_type': ''}))
            print(f'   \u2713 {label}: Rank Math updated')

    # widgets
    dp = os.path.join(ROOT, 'deploy.py')
    src = open(dp, encoding='utf-8').read()
    added = []
    for n in NEW:
        tup = f"('posts', {n['id']}, "
        if tup not in src:
            added.append(n)
    if added:
        print('\n   deploy.py: add these targets by hand if the regs widget should mount:')
        for n in added:
            print(f"      ('posts', {n['id']}, 'snook' or 'sheepshead', 'keep'),   # /{n['slug']}/")
        print('   (both new posts author their own FBF:regs markers \u2014 the 4th element MUST be \'keep\')')

    # cache
    api('/wp-json/fbf/v1/flush-cache', 'POST', data={})
    print('\n   \u2713 cache flush queued (GoDaddy + Cloudflare)')
    print(f'\n{"="*78}\n  DONE\n{"="*78}\n')

main()
