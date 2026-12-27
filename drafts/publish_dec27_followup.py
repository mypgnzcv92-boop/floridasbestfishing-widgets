#!/usr/bin/env python3
"""Follow-up patch to the 2026-12-27 run — three defects found in live verification.

  python3 drafts/publish_dec27_followup.py            # dry run
  python3 drafts/publish_dec27_followup.py --publish  # apply

1. post 501 — the PRIMARY snook paragraph ("Can You Keep a Snook During the Run?") still
   said harvest is open right now in all nine regions. The main sweep fixed three other
   spots in 501 and missed this one, which is the legality-critical one.
2. post 313 — Rank Math description still read "Snook harvest is open statewide this fall".
   The sweep updated the WP excerpt but not the meta description.
3. post 172 — Rank Math description still read "open now through July 31".
"""
import os, sys, json, base64, urllib.request, urllib.error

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

OLD_501 = ('<p>This is the question that costs people a citation every single year. '
           '<strong>Snook harvest is open right now</strong> in all nine management regions '
           '&mdash; the Gulf from Sarasota north and the whole Atlantic coast reopened '
           'September 1, right as the run hit its stride. <strong>Charlotte Harbor and '
           'Southwest came in on October 1</strong>, so Boca Grande, Pine Island Sound, '
           'Matlacha, Fort Myers, Naples and Marco are open too \u2014 the whole state, until '
           'the Gulf closes again on December 1. The region-by-region breakdown is in our '
           '<a href="/florida-snook-season-2026/">snook season guide</a>. Check any species '
           'before you keep it:</p>')
NEW_501 = ('<p>This is the question that costs people a citation every single year, and the '
           'answer changes with the calendar. Through the autumn run itself harvest is open in '
           'most regions \u2014 the Gulf from Sarasota north and the whole Atlantic coast from '
           'September 1, with Charlotte Harbor and the Southwest joining on October 1. '
           '<strong>From December the whole state is closed:</strong> the six Gulf regions shut '
           'on December 1 and reopen <strong>March 1</strong>, the three Atlantic regions shut '
           'on December 15 and reopen <strong>February 1</strong>. The region-by-region '
           'breakdown is in our <a href="/florida-snook-season-2026/">snook season guide</a>. '
           'Check any species before you keep it:</p>')

METAS = [
    (313, {'rank_math_description': (
        'Snook harvest is closed statewide, but the best snook fishing of the winter still '
        'happens after dark. Dock lights, bridges, piers and the rules.')}),
    (172, {'rank_math_description': (
        'Every 2026-27 Gulf red snapper date: open daily through December 31, then January 1-4, '
        '2027. Size and bag limits, where to go, and the gear to bring.')}),
]

def main():
    print('\n%s\n  FBF follow-up patch \u2014 %s\n%s' %
          ('=' * 74, 'PUBLISH' if PUBLISH else 'DRY RUN', '=' * 74))
    ok = True

    body = api('/wp-json/wp/v2/posts/501?context=edit&_fields=content')['content']['raw']
    n = body.count(OLD_501)
    print('   %s 501 snook paragraph: %d match(es)' % ('\u2713' if n == 1 else '\u274c', n))
    if n != 1: ok = False

    for pid, m in METAS:
        d = m['rank_math_description']
        good = 120 <= len(d) <= 160
        print('   %s %s meta description: %d chars' % ('\u2713' if good else '\u274c', pid, len(d)))
        if not good: ok = False

    if not ok: sys.exit('\n\u274c Checks failed \u2014 nothing written.')
    print('\n\u2705 Checks passed.')
    if not PUBLISH:
        print('\nDry run only \u2014 re-run with --publish to apply.\n'); return

    api('/wp-json/wp/v2/posts/501', 'POST', data={'content': body.replace(OLD_501, NEW_501)})
    print('   \u2713 501 snook paragraph rewritten')
    for pid, m in METAS:
        api('/wp-json/rankmath/v1/updateMeta', 'POST',
            data=dict(objectID=pid, objectType='post', meta=m))
        print('   \u2713 %s meta description updated' % pid)
    api('/wp-json/fbf/v1/flush-cache', 'POST', data={})
    print('   \u2713 cache flush queued\n')

main()
