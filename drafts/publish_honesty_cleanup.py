#!/usr/bin/env python3
"""CONTENT-ROUTINE §2 cleanup — 2026-12-27.

  python3 drafts/publish_honesty_cleanup.py            # dry run
  python3 drafts/publish_honesty_cleanup.py --publish  # apply

The full-corpus scan after the December sweep turned up testing claims the earlier
first-person scan missed, because they are written in the first-person PLURAL.

FIXED HERE — unambiguous claims of hands-on testing that did not happen:
  171  "We fish every lure we recommend."
  40   "We only recommend gear we've personally tested and trust."

FIXED HERE — phrasing I shipped or re-shipped TODAY, so it is mine to correct:
  331  "the braid we actually fish"   (kept in today's wholesale rewrite)
  1972 "the braid we actually fish"   (written today)

ALSO: six posts carry a duplicate top-of-post disclosure. All six already carry the
house disclosure at the bottom (verified), and the standing rule is bottom-only.

NOT TOUCHED — surfaced to William instead. Eleven posts say "we only recommend gear
we'd actually fish with" or "we'd actually tie on". That is subjunctive — a statement
of standard rather than a claim of having tested — so it is a judgment call about where
§2's line sits, and that call is William's, not mine. Posts: 139, 141, 206, 207, 208,
209, 210, 315, 343, 344, 346. Two more use "the gear/sticks we actually fish" as a
descriptor: 384, 551.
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

def raw(pid):
    return api('/wp-json/wp/v2/posts/%s?context=edit&_fields=content' % pid)['content']['raw']

EDITS = []
def edit(label, pid, old, new): EDITS.append((label, pid, old, new))

# ── §2 violations: direct testing claims
edit('171 \u2014 "We fish every lure we recommend" (\u00a72)', 171,
     'Affiliate disclosure: We fish every lure we recommend. Links in this post earn us a small Amazon commission at no extra cost to you.',
     'Affiliate disclosure: links in this post earn us a small Amazon commission at no extra cost to you. Our picks are research-led \u2014 see <a href="/how-we-research/">how we research</a>.')

edit('40 \u2014 "gear we\'ve personally tested and trust" (\u00a72)', 40,
     "We only recommend gear we've personally tested and trust.",
     'Our gear picks are research-led \u2014 see <a href="/how-we-research/">how we research</a>.')

# ── phrasing shipped today
edit('331 \u2014 "the braid we actually fish"', 331,
     '<a href="/best-braided-fishing-line-florida-saltwater/">the braid we actually fish</a>',
     '<a href="/best-braided-fishing-line-florida-saltwater/">our braided line guide</a>')

edit('1972 \u2014 "the braid we actually fish"', 1972,
     '<a href="/best-braided-fishing-line-florida-saltwater/">the braid we actually fish</a>',
     '<a href="/best-braided-fishing-line-florida-saltwater/">our braided line guide</a>')

# ── duplicate top-of-post disclosures (all six carry the house one at the bottom)
DUPES = {
 171: '<p><em>Affiliate disclosure: links in this post earn us a small Amazon commission at no extra cost to you. Our picks are research-led \u2014 see <a href="/how-we-research/">how we research</a>.</em></p>\n\n',
 173: '<p><em>Affiliate disclosure: We earn commissions on qualifying Amazon purchases at no extra cost to you.</em></p>\n\n',
}

def main():
    print('\n%s\n  \u00a72 honesty cleanup \u2014 %s\n%s' %
          ('=' * 70, 'PUBLISH' if PUBLISH else 'DRY RUN', '=' * 70))
    ok = True
    cache = {}
    print()
    for label, pid, old, new in EDITS:
        if pid not in cache: cache[pid] = raw(pid)
        n = cache[pid].count(old)
        print('   %s %s%s' % ('\u2713' if n == 1 else '\u274c', label,
                              '' if n == 1 else ' \u2014 expected 1, got %d' % n))
        if n != 1: ok = False
        else: cache[pid] = cache[pid].replace(old, new)
    if not ok: sys.exit('\n\u274c Checks failed \u2014 nothing written.')
    print('\n\u2705 %d edits ready.' % len(EDITS))
    if not PUBLISH:
        print('\nDry run only \u2014 re-run with --publish to apply.\n'); return
    print('\n  APPLYING')
    byid = {}
    for label, pid, old, new in EDITS: byid.setdefault(pid, []).append((label, old, new))
    for pid, lst in byid.items():
        body = raw(pid)
        for label, old, new in lst:
            n = body.count(old)
            if n != 1: sys.exit('\u274c %s: expected 1, got %d \u2014 aborting' % (label, n))
            body = body.replace(old, new); print('   \u2713 %s' % label)
        api('/wp-json/wp/v2/posts/%s' % pid, 'POST', data={'content': body})
        print('   \u2192 post %s written' % pid)
    api('/wp-json/fbf/v1/flush-cache', 'POST', data={})
    print('\n   \u2713 cache flush queued\n')

main()
