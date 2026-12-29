#!/usr/bin/env python3
"""
Publish the January 2027 run:
  1. NEW post  — Florida Fishing Report, January 2027 (category 1)
  2. Featured image upload + assign (idempotent by slug)
  3. Rank Math meta: schema clear, focus keyword, description, SEO title
  4. PAGE 83 (Panhandle) seasonal refresh — sha-guarded full-body rewrite that
     re-reads the LIVE widget marker blocks and the LIVE disclosure, so no
     loader URL is ever hand-written and no FBF:* marker is lost
  5. 4 single-match down-link / de-stale edits: 1889, 1972, 1975, page 659
  6. Cache flush, then a LIVE cache-busted re-scan of every touched URL

Dry run by default. Pass --publish to write.
"""
import os, re, sys, json, base64, hashlib, random, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIVE = '--publish' in sys.argv

ENV = dict(l.strip().split('=', 1) for l in open(os.path.join(ROOT, '.env'))
           if '=' in l and not l.startswith('#'))
WP = ENV['WP_URL'].rstrip('/')
AUTH = 'Basic ' + base64.b64encode(
    f"{ENV['WP_USERNAME']}:{ENV['WP_APP_PASSWORD'].replace(' ', '')}".encode()).decode()
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')

SLUG = 'florida-fishing-report-january-2027'
TITLE = ('Florida Fishing Report &mdash; January 2027: The Atlantic Bottom '
         'Closes, Sheepshead Takes Over')
SEO_TITLE = 'Florida Fishing Report January 2027: Seasons & Bite'
FOCUS_KW = 'florida fishing report january 2027'
META_DESC = ('Atlantic grouper and red snapper close January 1, Gulf red snapper ends the 4th, '
             'and sheepshead carries the month. Every Florida date, FWC-verified.')
EXCERPT = ('Atlantic grouper and Atlantic red snapper shut on the 1st, Gulf red snapper has four '
           'days left, and Indian River Lagoon trout returns in January.')
IMG_URL = ('https://images.unsplash.com/photo-1644672699827-9b59b6ab51b4'
           '?w=1280&q=58&auto=format&fit=max')
IMG_SLUG = 'florida-seagrass-flat-kayak-anglers-dunedin'
IMG_ALT = ('Two kayak anglers fishing a shallow seagrass flat at low tide near '
           'Dunedin on Florida\u2019s Gulf coast')

def req(path, method='GET', data=None, ctype='application/json', raw_url=None,
        extra_headers=None):
    url = raw_url or f'{WP}/wp-json/{path}'
    body = None
    if data is not None:
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
    hdrs = {'Authorization': AUTH, 'User-Agent': UA, 'Content-Type': ctype}
    hdrs.update(extra_headers or {})
    r = urllib.request.Request(url, data=body, method=method, headers=hdrs)
    with urllib.request.urlopen(r, timeout=60) as resp:
        t = resp.read().decode()
    return json.loads(t) if t.strip().startswith(('{', '[')) else t

def get_raw(kind, pid):
    return req(f'wp/v2/{kind}/{pid}?context=edit&_fields=content,modified')['content']['raw']

def once(hay, needle, label):
    n = hay.count(needle)
    if n != 1:
        raise SystemExit(f'ABORT {label}: expected 1 match, got {n}')
    return True

# ---------------------------------------------------------------- the content
body = open(os.path.join(HERE, 'florida-fishing-report-january-2027.html')).read()
pan_tpl = open(os.path.join(HERE, 'panhandle-83-refresh.html')).read()

print(f'MODE: {"PUBLISH" if LIVE else "DRY RUN"}')
print(f'  report body  : {len(body)} bytes, {body.count("<h2>")} H2s, {body.count("<h1")} H1s')
print(f'  SEO title    : {len(SEO_TITLE)} chars  | meta: {len(META_DESC)} | excerpt: {len(EXCERPT)}')
assert len(SEO_TITLE) <= 60, 'SEO title over 60'
assert 120 <= len(META_DESC) <= 160, f'meta description {len(META_DESC)} outside 120-160'
assert body.count('<h1') == 0 and body.count('<h2>') >= 3
assert EXCERPT.strip()

# ------------------------------------------------- page 83: rebuild from live
pan_live = get_raw('pages', 83)
blocks = {}
for key, marker in (('TIDE', 'tide'), ('SOLUNAR', 'solunar'),
                    ('THROW', 'throw'), ('FBOOKER', 'fbooker')):
    m = re.search(r'<!-- FBF:%s:start -->.*?<!-- FBF:%s:end -->' % (marker, marker),
                  pan_live, re.S)
    if not m:
        raise SystemExit(f'ABORT page 83: FBF:{marker} block not found on the live page')
    blocks[key] = m.group(0)
m = re.search(r'<p[^>]*class="[^"]*fbf-disclosure[^"]*"[^>]*>.*?</p>', pan_live, re.S)
if not m:
    raise SystemExit('ABORT page 83: live disclosure paragraph not found')
blocks['DISCLOSURE'] = m.group(0)

pan_new = pan_tpl
for k, v in blocks.items():
    tok = '{{%s}}' % k
    once(pan_new, tok, f'page 83 token {tok}')
    pan_new = pan_new.replace(tok, v)
assert '{{' not in pan_new, 'page 83: unsubstituted token remains'

# every /go/ link that was live must survive
go_before = sorted(set(re.findall(r'floridasbestfishing\.com/go/([a-z0-9-]+)/', pan_live)))
go_after = sorted(set(re.findall(r'floridasbestfishing\.com/go/([a-z0-9-]+)/', pan_new)))
missing = [g for g in go_before if g not in go_after]
if missing:
    raise SystemExit(f'ABORT page 83: /go/ links dropped: {missing}')
print(f'  page 83      : {len(pan_live)} -> {len(pan_new)} bytes, '
      f'{pan_new.count("<h2>")} H2s (was {pan_live.count("<h2>")}), '
      f'markers {sorted(blocks)}, /go/ kept {go_after}')
pan_sha = hashlib.sha1(pan_live.encode()).hexdigest()[:12]
print(f'  page 83 live sha: {pan_sha}')

# ------------------------------------------------------- single-match edits
EDITS = [
    ('posts', 1889, 'October report -> forward link',
     '<p><strong>Keep reading:</strong> <a href="/florida-snook-season-2026/">snook season by region</a>',
     '<p><strong>Newer:</strong> <a href="/' + SLUG + '/">the January 2027 report</a> '
     '&mdash; what has changed on the calendar since.</p>\n\n'
     '<p><strong>Keep reading:</strong> <a href="/florida-snook-season-2026/">snook season by region</a>'),

    ('posts', 1972, 'winter guide -> January report',
     '<p><strong>Keep reading:</strong> the <a href="/florida-fishing-seasons-calendar/">Florida saltwater season calendar</a> for every date in one place',
     '<p><strong>Keep reading:</strong> <a href="/' + SLUG + '/">this month&#8217;s Florida fishing report</a> '
     '&middot; the <a href="/florida-fishing-seasons-calendar/">Florida saltwater season calendar</a> for every date in one place'),

    ('posts', 1975, 'season calendar -> January report',
     '<a href="/reports/">latest Florida fishing report</a>',
     '<a href="/' + SLUG + '/">the January 2027 fishing report</a> &middot; <a href="/reports/">all reports</a>'),

    ('pages', 659, 'reports hub: de-stale the gag opener line',
     '<li><a href="/florida-gag-grouper-season-2026/">Gulf gag grouper</a> &mdash; a short September window</li>',
     '<li><a href="/florida-gag-grouper-season-2026/">Gulf gag grouper</a> &mdash; FWC has it closed until September 1, 2027</li>\n'
     '<li><a href="/florida-fishing-seasons-calendar/">The full Florida season calendar</a> &mdash; every opener and closure in one table</li>'),
]

cache = {}
for kind, pid, label, old, new in EDITS:
    cache.setdefault((kind, pid), get_raw(kind, pid))
    src = cache[(kind, pid)]
    if new.split('>')[0] and f'/{SLUG}/' in src and SLUG in new:
        print(f'  SKIP {kind} {pid} ({label}) - already links the new post')
        continue
    once(src, old, f'{kind} {pid} ({label})')
    cache[(kind, pid)] = src.replace(old, new)
    print(f'  OK   {kind} {pid} ({label})')

if not LIVE:
    print('\nDRY RUN CLEAN - nothing written. Re-run with --publish')
    sys.exit(0)

# ======================================================================= WRITE
print('\n--- writing ---')
existing = req(f'wp/v2/posts?slug={SLUG}&status=publish,draft&_fields=id')
if existing:
    post_id = existing[0]['id']
    req(f'wp/v2/posts/{post_id}', 'POST', {'content': body, 'excerpt': EXCERPT})
    print(f'post {post_id}: updated (already existed)')
else:
    p = req('wp/v2/posts', 'POST', {
        'title': TITLE, 'slug': SLUG, 'status': 'publish', 'categories': [1],
        'content': body, 'excerpt': EXCERPT})
    post_id = p['id']
    print(f'post {post_id}: created /{SLUG}/')

# featured image (idempotent by slug)
med = req(f'wp/v2/media?slug={IMG_SLUG}&_fields=id')
if med:
    mid = med[0]['id']
    print(f'media {mid}: already present')
else:
    r = urllib.request.Request(IMG_URL, headers={'User-Agent': UA})
    raw = urllib.request.urlopen(r, timeout=60).read()
    m = req('wp/v2/media', 'POST', raw, ctype='image/jpeg',
            raw_url=f'{WP}/wp-json/wp/v2/media',
            extra_headers={'Content-Disposition':
                           f'attachment; filename="{IMG_SLUG}.jpg"'})
    mid = m['id']
    req(f'wp/v2/media/{mid}', 'POST', {'slug': IMG_SLUG, 'alt_text': IMG_ALT,
                                       'title': IMG_ALT})
    print(f'media {mid}: uploaded {len(raw)} bytes')
req(f'wp/v2/posts/{post_id}', 'POST', {'featured_media': mid})
print(f'post {post_id}: featured image {mid} assigned')

# Rank Math
req('rankmath/v1/updateMeta', 'POST', {
    'objectID': post_id, 'objectType': 'post',
    'meta': {'rank_math_rich_snippet': '', 'rank_math_snippet_article_type': '',
             'rank_math_focus_keyword': FOCUS_KW, 'rank_math_title': SEO_TITLE,
             'rank_math_description': META_DESC}})
print(f'post {post_id}: Rank Math set')

# page 83
cur = get_raw('pages', 83)
if hashlib.sha1(cur.encode()).hexdigest()[:12] != pan_sha:
    raise SystemExit('ABORT page 83: content changed since the dry run - re-run')
req('wp/v2/pages/83', 'POST', {'content': pan_new})
print('page 83: Panhandle refreshed')

for (kind, pid), new_src in cache.items():
    req(f'wp/v2/{kind}/{pid}', 'POST', {'content': new_src})
    print(f'{kind} {pid}: edits applied')

# Rank Math descriptions that a reframe must also move (excerpt != RM description)
req('rankmath/v1/updateMeta', 'POST', {
    'objectID': 1889, 'objectType': 'post',
    'meta': {'rank_math_description':
             'Florida\u2019s October 2026 report: gag grouper closed, snook opened in all nine '
             'regions, and Atlantic red snapper ran October 9-22. Archived.'}})
print('post 1889: Rank Math description de-dated')

try:
    req('fbf/v1/flush-cache', 'POST', {})
    print('cache: flushed (GoDaddy + Cloudflare)')
except Exception as e:
    print('cache flush failed:', e)

# ------------------------------------------------------- LIVE RE-SCAN (§8)
print('\n--- live re-scan (cache-busted) ---')
checks = [
    (f'/{SLUG}/', ['January 2027', 'December 29, 2026', 'fbf-disclosure']),
    ('/panhandle/', ['Fishing the Panhandle Right Now', 'data-fbf-tide',
                     'data-fbf-solunar', 'data-fbf-throw', 'd7lo40i9d878d']),
    ('/florida-fishing-report-october-2026/', [f'/{SLUG}/']),
    ('/florida-winter-fishing-guide/', [f'/{SLUG}/']),
    ('/florida-fishing-seasons-calendar/', [f'/{SLUG}/']),
    ('/reports/', ['closed until September 1, 2027']),
]
bad = 0
for path, needles in checks:
    url = f'{WP}{path}?v={random.randint(1, 10**7)}'
    try:
        html = urllib.request.urlopen(
            urllib.request.Request(url, headers={'User-Agent': UA}), timeout=45).read().decode('utf-8', 'replace')
    except Exception as e:
        print(f'  FAIL {path}: {e}'); bad += 1; continue
    stripped = re.sub(r'(?is)<script.*?</script>', '', html)
    h1s = len(re.findall(r'<h1[\s>]', stripped))
    ld = sum(len(x) for x in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', html, re.S))
    miss = [n for n in needles if n not in html]
    flag = 'OK  ' if not miss and h1s == 1 else 'CHECK'
    if miss or h1s != 1: bad += 1
    print(f'  {flag} {path}  h1={h1s}  jsonld={ld}B  missing={miss or "none"}')
print('\nDONE' + ('' if not bad else f' - {bad} item(s) need a look'))
