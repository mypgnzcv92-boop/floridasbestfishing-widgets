#!/usr/bin/env python3
"""Site-wide §2 honesty + disclosure cleanup — 2026-12-27, on William's go.

  python3 drafts/publish_sitewide_honesty.py            # dry run
  python3 drafts/publish_sitewide_honesty.py --publish  # apply

Three jobs, all from a full scan of every published post and page.

A. DUPLICATE TOP-OF-POST DISCLOSURES — 31 items. Every one of them was verified to
   already carry the house disclosure at the bottom, so the top paragraph is pure
   duplication, and the standing rule is bottom-only. Removing it also deletes 17 of
   the 26 testing claims below, because they were written into those paragraphs.

B. TESTING CLAIMS (§2) — the 13 that survive step A. Two are flat claims of hands-on
   testing that never happened ("We fish every lure we recommend", "gear we've
   personally tested and trust"). Six are region/hub pages saying "gear we'd actually
   tie on / run offshore". Four say "the gear/sticks/braid/tackle we actually fish",
   two of which I shipped myself earlier today. One is a charter cross-reference
   ("we reviewed them") that overstates a research-led profile.

C. SPECIES COUNT — the checker went 23 -> 26 species today. Four places still say 22,
   including the calendar page published this morning.

Every edit asserts exactly one match. Top disclosures are extracted from live content
at run time rather than hard-coded, so entity encoding can't drift.
"""
import os, re, sys, json, base64, html, urllib.request, urllib.error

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

CACHE = {}
def raw(pid, kind='posts'):
    if (kind, pid) not in CACHE:
        CACHE[(kind, pid)] = api('/wp-json/wp/v2/%s/%s?context=edit&_fields=content' % (kind, pid))['content']['raw']
    return CACHE[(kind, pid)]

# ── A. the 31 duplicate top-of-post disclosures
TOP_DISCLOSURE_IDS = [139, 141, 142, 171, 173, 206, 207, 208, 209, 210, 301, 303, 309,
                      310, 311, 315, 319, 320, 321, 322, 330, 332, 333, 343, 344, 346,
                      382, 383, 384, 385, 386]

RESEARCH_LED = ('Our gear picks are research-led \u2014 see <a href="/how-we-research/">how we '
                'research</a>.')

# ── B. the claims that survive removing the top paragraph
EDITS = []
def edit(label, pid, old, new, kind='posts'): EDITS.append((label, pid, old, new, kind))

edit('40 \u2014 "gear we\u2019ve personally tested and trust" (\u00a72)', 40,
     "We only recommend gear we've personally tested and trust.", RESEARCH_LED)

edit('172 \u2014 "we reviewed them" overstates a research-led profile', 172,
     'we reviewed them; they run excellent offshore trips',
     'see our write-up of their operation')

for pid, kind, phrase in [
        (234, 'pages', "We only list gear we'd actually tie on."),
        (236, 'pages', "We only list gear we'd actually tie on."),
        (238, 'pages', "We only list gear we'd actually tie on."),
        (240, 'pages', "We only list gear we'd actually tie on."),
        (242, 'pages', "We only list gear we'd actually tie on."),
        (273, 'pages', "We only list gear we'd actually run offshore.")]:
    edit('%s \u2014 "%s" (\u00a72)' % (pid, phrase), pid, phrase, RESEARCH_LED, kind)

edit('300 \u2014 "gear we\u2019d actually tie on ourselves" (\u00a72)', 300,
     "We only point you toward gear we'd actually tie on ourselves.", RESEARCH_LED)

edit('331 \u2014 "the braid we actually fish" (shipped today)', 331,
     '<a href="/best-braided-fishing-line-florida-saltwater/">the braid we actually fish</a>',
     '<a href="/best-braided-fishing-line-florida-saltwater/">our braided line guide</a>')

edit('1972 \u2014 "the braid we actually fish" (shipped today)', 1972,
     '<a href="/best-braided-fishing-line-florida-saltwater/">the braid we actually fish</a>',
     '<a href="/best-braided-fishing-line-florida-saltwater/">our braided line guide</a>')

edit('384 \u2014 "the sticks we actually fish" (\u00a72)', 384,
     'Below are the sticks we actually fish for redfish, seatrout and snook on the flats and around the docks',
     'Below are the rods worth considering for redfish, seatrout and snook on the flats and around the docks')

edit('551 \u2014 "tackle we actually fish" (\u00a72)', 551,
     'rods, reels, line and terminal tackle we actually fish',
     'rods, reels, line and terminal tackle for Florida saltwater')

# ── C. species count: the checker is 26 species as of today
edit('1975 \u2014 species count (calendar, published today)', 1975,
     'The season checker at the top of this page covers 22 species',
     'The season checker at the top of this page covers 26 species')
edit('1892 \u2014 species count', 1892,
     'The <a href="/season-checker/">season and limit checker</a> covers 22 species',
     'The <a href="/tools/season-checker/">season and limit checker</a> covers 26 species')
edit('1572 \u2014 species count (Season Checker page)', 1572,
     'Twenty-two species, three coasts', 'Twenty-six species, three coasts', 'pages')
edit('298 \u2014 species count (tools hub)', 298,
     '22 species, checked against FWC and dated', '26 species, checked against FWC and dated', 'pages')

def find_top(pid):
    """Pull the exact first-paragraph disclosure out of live content."""
    s = raw(pid)
    lead = s.lstrip()
    off = len(s) - len(lead)
    m = re.match(r'(<p[^>]*>\s*<em>.{0,400}?</em>\s*</p>)', lead, re.S)
    if not m: return None
    txt = html.unescape(re.sub('<[^>]+>', '', m.group(1)))
    if not re.search(r'(affiliate|commission|disclosure|links below|earn)', txt, re.I): return None
    # swallow the blank line that follows it
    after = lead[m.end():]
    trail = re.match(r'\n{1,2}', after)
    return s[off:off + m.end() + (trail.end() if trail else 0)]

def main():
    print('\n%s\n  Site-wide \u00a72 honesty cleanup \u2014 %s\n%s' %
          ('=' * 76, 'PUBLISH' if PUBLISH else 'DRY RUN', '=' * 76))
    ok = True

    print('\n\u2500\u2500 A. DUPLICATE TOP DISCLOSURES (%d) \u2500\u2500' % len(TOP_DISCLOSURE_IDS))
    tops = {}
    for pid in TOP_DISCLOSURE_IDS:
        blk = find_top(pid)
        body = raw(pid)
        bottom = 'some links here are paid' in body[-1200:] or 'fbf-disclosure' in body
        if not blk:
            print('   \u274c %s: no top disclosure found (already removed?)' % pid); ok = False; continue
        if not bottom:
            print('   \u274c %s: NO bottom disclosure \u2014 refusing to strip the only one' % pid); ok = False; continue
        if body.count(blk) != 1:
            print('   \u274c %s: top block matches %d times' % (pid, body.count(blk))); ok = False; continue
        tops[pid] = blk
        print('   \u2713 %-5s strip %3d chars, bottom disclosure present' % (pid, len(blk)))

    print('\n\u2500\u2500 B+C. EXPLICIT EDITS (%d) \u2500\u2500' % len(EDITS))
    sim = {}
    for pid, blk in tops.items():
        sim[('posts', pid)] = raw(pid).replace(blk, '', 1)
    for label, pid, old, new, kind in EDITS:
        k = (kind, pid)
        if k not in sim: sim[k] = raw(pid, kind)
        n = sim[k].count(old)
        print('   %s %s%s' % ('\u2713' if n == 1 else '\u274c', label,
                              '' if n == 1 else ' \u2014 expected 1, got %d' % n))
        if n != 1: ok = False
        else: sim[k] = sim[k].replace(old, new)

    if not ok: sys.exit('\n\u274c Checks failed \u2014 nothing written.')
    print('\n\u2705 All checks passed: %d disclosures stripped, %d edits, %d items touched.'
          % (len(tops), len(EDITS), len(sim)))
    if not PUBLISH:
        print('\nDry run only \u2014 re-run with --publish to apply.\n'); return

    print('\n%s\n  APPLYING\n%s' % ('=' * 76, '=' * 76))
    for (kind, pid), body in sim.items():
        api('/wp-json/wp/v2/%s/%s' % (kind, pid), 'POST', data={'content': body})
        print('   \u2713 %s %s written' % (kind, pid))
    api('/wp-json/fbf/v1/flush-cache', 'POST', data={})
    print('\n   \u2713 cache flush queued\n')

main()
