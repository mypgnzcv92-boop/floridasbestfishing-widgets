#!/usr/bin/env python3
"""Final disclosure pass — 2026-12-27. Removes the SECOND disclosure from the seven
items that carry two.

  python3 drafts/publish_disclosure_dedupe.py            # dry run
  python3 drafts/publish_disclosure_dedupe.py --publish  # apply

The standing rule is one disclosure, at the very bottom, never mid-content. These
seven each carry the house disclosure at the bottom AND an older one part-way up the
page — on the six region/hub pages it sits right above the gear block, around 60-70%
of the way through, which is exactly the mid-content page-break effect the rule exists
to prevent.

Removes the earlier one, keeps the house one. Each removal asserts exactly one match.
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

def raw(pid, kind):
    return api('/wp-json/wp/v2/%s/%s?context=edit&_fields=content' % (kind, pid))['content']['raw']

REGION_BLOCK = ('<p><em>A few links below are affiliate links \u2014 buy through them and we may earn a '
                'small commission at no extra cost to you. Our gear picks are research-led \u2014 see '
                '<a href="/how-we-research/">how we research</a>.</em></p>')
POST40_BLOCK = ('<p>Affiliate Disclosure: Some of the links in this article are affiliate links. If '
                'you purchase gear through our links, we earn a small commission at no extra cost to '
                'you. This helps us keep publishing free fishing content. Our gear picks are '
                'research-led \u2014 see <a href="/how-we-research/">how we research</a>.</p>')

TARGETS = [(40, 'posts', POST40_BLOCK)] + \
          [(pid, 'pages', REGION_BLOCK) for pid in (234, 236, 238, 240, 242, 273)]

HOUSE = 'some links here are paid'

def main():
    print('\n%s\n  Disclosure de-duplication \u2014 %s\n%s' %
          ('=' * 70, 'PUBLISH' if PUBLISH else 'DRY RUN', '=' * 70))
    ok = True
    plan = {}
    print()
    for pid, kind, block in TARGETS:
        body = raw(pid, kind)
        n = body.count(block)
        keeps_house = HOUSE in body[-1400:]
        if n != 1:
            print('   \u274c %-5s block matches %d times' % (pid, n)); ok = False; continue
        if not keeps_house:
            print('   \u274c %-5s no house disclosure at the bottom \u2014 refusing' % pid); ok = False; continue
        new = body.replace(block + '\n\n', '', 1)
        if new == body: new = body.replace(block, '', 1)
        plan[(kind, pid)] = new
        print('   \u2713 %-5s %-6s remove %d chars, house disclosure stays' % (pid, kind, len(body) - len(new)))
    if not ok: sys.exit('\n\u274c Checks failed \u2014 nothing written.')
    print('\n\u2705 %d items ready.' % len(plan))
    if not PUBLISH:
        print('\nDry run only \u2014 re-run with --publish to apply.\n'); return
    print('\n  APPLYING')
    for (kind, pid), body in plan.items():
        api('/wp-json/wp/v2/%s/%s' % (kind, pid), 'POST', data={'content': body})
        print('   \u2713 %s %s written' % (kind, pid))
    api('/wp-json/fbf/v1/flush-cache', 'POST', data={})
    print('\n   \u2713 cache flush queued\n')

main()
