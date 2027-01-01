#!/usr/bin/env python3
"""2027-01-01 run - Florida Keys region page (79) step-7 refresh.

Sha-guarded full-body rewrite of page 79 from drafts/keys-79-refresh.html. The four
live FBF:* marker blocks (tide, solunar, throw, fbooker) and the live disclosure are
re-read from the page at write time, so no loader ?v= is ever hand-written, and
the /go/ set may not shrink. Sets the Rank Math title + description, flushes cache,
then re-scans the live page cache-busted.

Dry run by default. Pass --publish to write.
"""
import os, re, sys, json, base64, hashlib, random, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIVE = '--publish' in sys.argv
PID = 79

ENV = dict(l.strip().split('=', 1) for l in open(os.path.join(ROOT, '.env'))
           if '=' in l and not l.startswith('#'))
WP = ENV['WP_URL'].rstrip('/')
AUTH = 'Basic ' + base64.b64encode(
    f"{ENV['WP_USERNAME']}:{ENV['WP_APP_PASSWORD'].replace(' ', '')}".encode()).decode()
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')

SEO_TITLE = 'Florida Keys Fishing Guide: Species, Spots & Seasons'
FOCUS_KW = 'florida keys fishing'
META_DESC = ('Florida Keys fishing by season: tarpon, permit, bonefish, sailfish and reef '
             'snapper, the best spots from Key Largo to Key West, and the 2027 regs.')
# phrases this refresh exists to kill - must be absent from the live page afterwards
KILL = ['Check back for our Florida Keys Fishing Report', 'honest recommendations',
        'Best from fall through spring', 'Season and size limits apply']

def req(path, method='GET', data=None):
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(f'{WP}/wp-json/{path}', data=body, method=method, headers={
        'Authorization': AUTH, 'User-Agent': UA, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=60) as resp:
        t = resp.read().decode()
    return json.loads(t) if t.strip().startswith(('{', '[')) else t

def get_raw():
    return req(f'wp/v2/pages/{PID}?context=edit&_fields=content')['content']['raw']

def fetch(url, follow=True):
    class NoRedir(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    op = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedir)
    try:
        resp = op.open(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=45)
        return resp.status, resp.headers.get('Location'), resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('Location'), ''

tpl = open(os.path.join(HERE, 'keys-79-refresh.html')).read()
print(f'MODE: {"PUBLISH" if LIVE else "DRY RUN"}')
assert len(SEO_TITLE) <= 60, f'SEO title {len(SEO_TITLE)}'
assert 120 <= len(META_DESC) <= 160, f'meta {len(META_DESC)}'
assert '<h1' not in tpl and tpl.count('<h2>') >= 3
print(f'  SEO title {len(SEO_TITLE)} | meta {len(META_DESC)} | H2s {tpl.count("<h2>")} | H3s {tpl.count("<h3>")}')

live = get_raw()
blocks = {}
for marker in ('tide', 'solunar', 'throw', 'fbooker'):
    m = re.search(r'<!-- FBF:%s:start -->.*?<!-- FBF:%s:end -->' % (marker, marker), live, re.S)
    if not m:
        raise SystemExit(f'ABORT: FBF:{marker} block not found on live page {PID}')
    blocks[marker.upper()] = m.group(0)
m = re.search(r'(?:<!-- wp:paragraph \{"className":"fbf-disclosure"\} -->\s*)?'
              r'<p[^>]*class="[^"]*fbf-disclosure[^"]*"[^>]*>.*?</p>'
              r'(?:\s*<!-- /wp:paragraph -->)?', live, re.S)
if not m:
    raise SystemExit('ABORT: live disclosure not found')
blocks['DISCLOSURE'] = m.group(0)

new = tpl
for k, v in blocks.items():
    tok = '{{%s}}' % k
    if new.count(tok) != 1:
        raise SystemExit(f'ABORT: token {tok} expected once, got {new.count(tok)}')
    new = new.replace(tok, v)
assert '{{' not in new

go_before = sorted(set(re.findall(r'floridasbestfishing\.com/go/([a-z0-9-]+)/', live)))
go_after = sorted(set(re.findall(r'floridasbestfishing\.com/go/([a-z0-9-]+)/', new)))
missing = set(go_before) - set(go_after)
if missing:
    raise SystemExit(f'ABORT: /go/ links dropped: {missing}')
for k in KILL:
    assert k not in new, f'kill phrase still in new body: {k}'
assert len(re.findall(r'<p[^>]*fbf-disclosure', new)) == 1 and 'd7lo40i9d878d' in new
sha = hashlib.sha1(live.encode()).hexdigest()[:12]
print(f'  page {PID}: {len(live)} -> {len(new)} bytes, markers {sorted(blocks)}, live sha {sha}')
print(f'  /go/ kept: {go_after}')

# link check: every internal link 200, every /go/ 301 to a tagged Amazon URL
internal = sorted(set(re.findall(r'href="(/[^"#]*)"', new)) |
                  set(u for u in re.findall(r'href="(https://floridasbestfishing\.com/[^"#]*)"', new)
                      if '/go/' not in u))
bad = 0
for u in internal:
    url = u if u.startswith('http') else WP + u
    code, _, _ = fetch(url)
    if code != 200: bad += 1; print(f'  LINK {code} {u}')
for g in go_after:
    code, loc, _ = fetch(f'{WP}/go/{g}/', follow=False)
    ok = code in (301, 302, 307) and loc and 'amazon.' in loc and 'floridasbestf-20' in loc
    if not ok: bad += 1; print(f'  GO {code} {g} -> {loc}')
print(f'  links: {len(internal)} internal + {len(go_after)} /go/ checked, {bad} bad')
if bad:
    raise SystemExit('ABORT: fix the links above first')

if not LIVE:
    out = os.path.join(HERE, 'keys-79-refresh.rendered.html')
    open(out, 'w').write(new)
    print(f'\nDRY RUN CLEAN - nothing written. Preview body: {out}\nRe-run with --publish')
    sys.exit(0)

# ------------------------------------------------------------------ WRITE
if hashlib.sha1(get_raw().encode()).hexdigest()[:12] != sha:
    raise SystemExit('ABORT: page 79 changed since this run read it - re-run')
req(f'wp/v2/pages/{PID}', 'POST', {'content': new})
print(f'page {PID}: content written')
req('rankmath/v1/updateMeta', 'POST', {'objectID': PID, 'objectType': 'post', 'meta': {
    'rank_math_focus_keyword': FOCUS_KW, 'rank_math_title': SEO_TITLE,
    'rank_math_description': META_DESC}})
print(f'page {PID}: Rank Math title/description/focus set')
try:
    req('fbf/v1/flush-cache', 'POST', {}); print('cache: flushed (GoDaddy + Cloudflare)')
except Exception as e:
    print('cache flush failed:', e)

# ------------------------------------------------------- LIVE RE-SCAN (§8)
code, _, html = fetch(f'{WP}/florida-keys/?v={random.randint(1, 10**7)}')
stripped = re.sub(r'(?is)<script.*?</script>', '', html)
checks = {
    'status 200': code == 200,
    'one H1': len(re.findall(r'<h1[\s>]', stripped)) == 1,
    'H2 >= 8': len(re.findall(r'<h2[\s>]', stripped)) >= 8,
    'tide/solunar/throw mounted': all(x in html for x in ('data-fbf-tide', 'data-fbf-solunar', 'data-fbf-throw')),
    'FishingBooker anchor': 'd7lo40i9d878d' in html,
    'one disclosure': len(re.findall(r'<p[^>]*fbf-disclosure', stripped)) == 1,
    '/go/ links': all(f'/go/{g}/' in html for g in go_after),
    'Rank Math title': SEO_TITLE.replace('&', '&amp;') in html or SEO_TITLE in html,
    'kill phrases gone': not any(k in stripped for k in KILL),
}
for k, v in checks.items():
    print(f'  {"OK   " if v else "CHECK"} {k}')
print('\nDONE' + ('' if all(checks.values()) else ' - something needs a look'))
