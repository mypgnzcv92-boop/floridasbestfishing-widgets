#!/usr/bin/env python3
"""Deploy FBF widget loaders to their target pages/posts via the WordPress REST
API (Application Password auth, stdlib only).

Each widget is a tiny loader (placeholder <div> + jsDelivr <script src>) — the JS
is hosted on jsDelivr, so nothing inline gets garbled by WordPress. Idempotent:
upserts the loader between <!-- FBF:<marker>:start --> ... :end --> markers.

  python3 deploy.py                      # all widgets
  python3 deploy.py throw setup          # only these
  python3 deploy.py solunar --dry-run    # preview, write nothing

A target is (rest_type, id, preset[, anchor]). A preset may carry "@zone" (regs)
or "+picker" (tide/solunar: render the region select). Anchor (per-target, else widget
default): 'after-tide' | 'before-h2' | 'after-p' | 'append' | ('before-text', T)
| 'keep' (post authors its own placement) | 'replace-legacy-tide' (tide only).

Requires .env: WP_USERNAME, WP_APP_PASSWORD, WP_URL
"""
import sys, os, re, json, base64, subprocess, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
DRY = '--dry-run' in sys.argv
KEYS = [a for a in sys.argv[1:] if not a.startswith('--')]

def load_env():
    p = os.path.join(ROOT, '.env')
    if not os.path.exists(p):
        sys.exit('Missing .env — copy .env.example to .env.')
    env = {}
    for line in open(p, encoding='utf-8'):
        line = line.strip()
        if '=' in line and not line.startswith('#'):
            k, _, v = line.partition('=')
            env[k.strip()] = v.strip().strip('"\'')
    return env

ENV = load_env()
WP_URL = ENV.get('WP_URL', 'https://floridasbestfishing.com').rstrip('/')
WP_USER = ENV.get('WP_USERNAME') or ENV.get('WP_USER') or ''
WP_PASS = ENV.get('WP_APP_PASSWORD', '')
if not WP_USER or not WP_PASS:
    sys.exit('Set WP_USERNAME and WP_APP_PASSWORD in .env')
AUTH = 'Basic ' + base64.b64encode(f'{WP_USER}:{WP_PASS.replace(" ", "")}'.encode()).decode()

GEAR = 'gear-section'  # region-page: before the gear-section heading (any era), else after solunar

REGION_PAGES = [
    ('pages', 238, 'jacksonville-ne-florida'), ('pages', 234, 'indian-river-lagoon'),
    ('pages', 230, 'mosquito-lagoon'), ('pages', 81, 'southeast-coast'),
    ('pages', 79, 'florida-keys'), ('pages', 242, 'everglades-flamingo'),
    ('pages', 236, 'charlotte-harbor-boca-grande'), ('pages', 77, 'tampa-bay'),
    ('pages', 240, 'cedar-key-nature-coast'), ('pages', 83, 'panhandle'),
]

DEPLOY = {
    'tide': {  # live NOAA tides -> the 10 region pages, in the slot the old inline script occupied
        # Runs FIRST: the solunar anchor below is "after the first wp:html block", i.e. after this one.
        'marker': 'tide', 'template': 'dist/tide-block.template.html',
        'placeholder': '{{REGION}}', 'anchor': 'replace-legacy-tide',
        'targets': list(REGION_PAGES) + [
            ('pages', 1574, 'tampa-bay+picker', 'keep'),  # /tools/tides/ (2026-08-21) — region select, remembered
            ('pages', 298, 'tampa-bay+picker', 'keep'),   # tools hub band (2026-08-21)
        ],
    },
    'solunar': {
        'marker': 'solunar', 'template': 'dist/solunar-block.template.html',
        'placeholder': '{{REGION}}', 'anchor': 'after-tide',
        'targets': list(REGION_PAGES) + [
            # hand-placed inside the "bite" bands at the 2026-08-15 rebuild; markers were already there
            ('pages', 12, 'tampa-bay', 'keep'),   # homepage "Today's Bite"
            ('pages', 659, 'tampa-bay', 'keep'),  # reports hub "Conditions Right Now"
            ('pages', 1575, 'tampa-bay+picker', 'keep'),  # /tools/bite-times/ (2026-08-21) — region select, remembered
        ],
    },
    'throw': {  # "What should I throw?" -> species guides + topwater post + ALL 10 region pages
        'marker': 'throw', 'template': 'dist/whatsthrow-block.template.html',
        'placeholder': '{{SPECIES}}', 'anchor': 'before-h2',
        'targets': [
            ('pages', 1576, 'snook', 'keep'),  # /tools/what-should-i-throw/ (2026-08-21) — the hub now links here
            ('posts', 138, 'snook'), ('posts', 206, 'redfish'), ('posts', 170, 'seatrout'),
            ('posts', 139, 'tarpon'), ('posts', 171, 'snook'), ('posts', 301, 'mangrove-snapper'),
            ('posts', 314, 'flounder', 'keep'), ('posts', 315, 'spanish-mackerel'),  # added 2026-06-28
            ('posts', 321, 'jack-crevalle'),  # added 2026-07-04
            ('posts', 344, 'black-drum'),  # added 2026-07-08 (black drum guide)
            ('posts', 561, 'redfish'),  # added 2026-08-04 (best redfish lures gear post)
            ('posts', 567, 'seatrout'),  # added 2026-08-08 (best seatrout lures gear post)
            ('posts', 576, 'seatrout'),  # added 2026-08-13 (popping cork how-to — seatrout cluster spoke)
            ('posts', 1323, 'spanish-mackerel', 'keep'),  # bluefish/Spanish surf guide (2026-08-16) — sits in the lure section
            ('posts', 1892, 'sheepshead', 'keep'),  # sheepshead guide — widget sits after the bait section
            # region pages — preset to each region's signature inshore species, placed by the gear section
            ('pages', 238, 'redfish', GEAR), ('pages', 234, 'snook', GEAR),
            ('pages', 230, 'redfish', GEAR), ('pages', 81, 'snook', GEAR),
            ('pages', 79, 'tarpon', GEAR), ('pages', 242, 'snook', GEAR),
            ('pages', 236, 'snook', GEAR), ('pages', 77, 'snook', GEAR),
            ('pages', 240, 'redfish', GEAR), ('pages', 83, 'redfish', GEAR),
        ],
    },
    'setup': {  # "Pick the right setup" -> gear hub + combos/beginner/reels + offshore
        'marker': 'setup', 'template': 'dist/setup-block.template.html',
        'placeholder': '{{SCENARIO}}', 'anchor': 'before-h2',
        'targets': [
            ('pages', 24, 'inshore-allround', 'after-p'), ('pages', 273, 'offshore-bottom'),
            ('pages', 1577, 'inshore-allround', 'keep'),  # /tools/setup-matcher/ (2026-08-21) — the hub now links here
            ('posts', 141, 'inshore-allround'), ('posts', 40, 'beginner', 'after-p'),
            ('posts', 38, 'inshore-allround', 'after-p'),
            ('posts', 302, 'offshore-bottom'), ('posts', 303, 'nearshore'),
            ('posts', 311, 'offshore-bottom'),  # grouper species guide (2026-06-26)
            ('posts', 313, 'big-snook', 'keep'),  # night snook how-to — retrofitted 2026-08-31 for the Sept 1 opener; authors its own markers
            ('posts', 319, 'offshore-bottom'), ('posts', 320, 'surf'),  # added 2026-07-04 (yellowtail, shark surf)
            ('posts', 330, 'nearshore'),  # added 2026-07-07 (tripletail)
            ('posts', 331, 'big-snook', 'keep'),  # snook season post authors its markers above the first H2 (2026-08-29)
            ('posts', 332, 'offshore-bottom'), ('posts', 333, 'offshore-bottom'),  # added 2026-07-07 (mutton, goliath)
            ('posts', 345, 'offshore-bottom', 'keep'), ('posts', 346, 'offshore-bottom'),  # gag season authors its own placement
            ('posts', 383, 'inshore-allround'), ('posts', 384, 'inshore-allround'),  # added 2026-07-10 (braid, inshore rods gear reviews)
            ('posts', 385, 'offshore-bottom'),  # added 2026-07-10 (hogfish species guide)
            ('posts', 501, 'big-snook', 'keep'),  # mullet run pillar — hand-placed after the tackle list
            ('posts', 530, 'offshore-bottom'),  # added 2026-07-20 (Florida snapper fishing PILLAR)
            ('posts', 537, 'surf'),  # added 2026-07-26 (pompano surf-fishing pillar)
            ('posts', 550, 'surf'), ('posts', 551, 'surf'),  # added 2026-07-29 (surf beginners PILLAR, whiting spoke)
            ('posts', 560, 'nearshore'),  # added 2026-08-04 (bull redfish fall run — passes/jetties)
            ('posts', 579, 'tarpon'),  # added 2026-08-13 (tarpon leader gear post — tarpon cluster)
            ('posts', 829, 'offshore-bottom', 'keep'),  # grouper tackle guide (2026-08-16) — authors its own placement
            ('posts', 1387, 'pier', 'keep'),  # pier fishing PILLAR (2026-08-20) — first target for the 'pier' preset
            ('posts', 1458, 'inshore-allround', 'keep'),  # saltwater knots guide (2026-08-21) — sits in the leader-sizing section
            ('posts', 1629, 'pier', 'keep'),  # jetty guide (2026-08-29) — second target for the 'pier' preset
            ('posts', 1784, 'offshore-troll', 'keep'),  # sailfish guide (2026-09-23) — first target anywhere for 'offshore-troll'
        ],
    },
    'regs': {  # "Is it in season?" FWC size/bag checker -> reg-sensitive guides + tools hub
        'marker': 'regs', 'template': 'dist/regs-block.template.html',
        'placeholder': '{{SPECIES}}', 'anchor': 'before-h2',
        'targets': [
            ('pages', 1572, 'snook@gulf', 'keep'),      # /tools/season-checker/ (2026-08-21) — the hub now links here
            ('posts', 138, 'snook'),
            ('posts', 331, 'snook', 'keep'),  # ditto — hand-placed with the setup block, above the first H2
            ('posts', 206, 'redfish'), ('posts', 560, 'redfish'),
            ('posts', 170, 'seatrout'), ('posts', 568, 'seatrout'),
            ('posts', 139, 'tarpon'),
            ('posts', 314, 'flounder', 'keep'), ('posts', 537, 'pompano'),
            ('posts', 343, 'permit@keys'), ('posts', 385, 'hogfish@keys'),
            ('posts', 209, 'cobia'),
            ('posts', 311, 'red-grouper'), ('posts', 345, 'gag-grouper', 'keep'),
            ('posts', 333, 'black-grouper'),
            ('posts', 530, 'mangrove-snapper'), ('posts', 301, 'mangrove-snapper'),
            ('posts', 319, 'yellowtail-snapper@keys'), ('posts', 332, 'mutton-snapper@keys'),
            ('posts', 172, 'red-snapper'), ('posts', 302, 'red-snapper@atlantic'),
            ('posts', 1972, 'sheepshead', 'keep'),  # winter fishing guide (2026-12-27) — authors its own marker
            ('posts', 1975, 'snook', 'keep'),       # season calendar (2026-12-27) — authors its own marker
            ('posts', 829, 'gag-grouper', 'keep'),  # grouper tackle guide (2026-08-16) — authors its own placement
            ('posts', 1290, 'mullet', 'keep'),  # cast net guide (2026-08-16) — widget sits inside its own bite band
            ('posts', 501, 'snook', 'keep'),  # mullet run pillar — was hand-placed and unmanaged until 2026-08-16
            ('posts', 1323, 'bluefish@atlantic', 'keep'),  # bluefish/Spanish surf guide (2026-08-16) — inside its own bite band
            ('posts', 315, 'spanish-mackerel'),  # retrofit 2026-08-16 — possible once spanish-mackerel entered lib/regs.js
            ('posts', 1387, 'sheepshead', 'keep'),  # pier fishing pillar (2026-08-20) — widget sits in its own regs section
            ('posts', 1459, 'mangrove-snapper', 'keep'),  # fillet/cook guide (2026-08-21) — sits in the whole-condition section; reader switches species
            ('posts', 1629, 'snook', 'keep'),  # jetty guide (2026-08-29) — sits under its own season section; reader switches species
            ('posts', 313, 'snook', 'keep'),  # night snook retrofit (2026-08-31) — Sept 1 opener; markers authored above the first H2
            ('posts', 1784, 'sailfish@atlantic', 'keep'),  # sailfish guide (2026-09-23) — widget sits inside its own bite band
            ('posts', 1892, 'sheepshead', 'keep'),  # sheepshead guide (how-to-catch-sheepshead-florida) — authors its own markers above the first H2
        ],
    },
}

HDR = {'Authorization': AUTH, 'Accept': 'application/json',
       'Content-Type': 'application/json', 'User-Agent': 'FBF-Deploy/3.1'}

def wp(method, ep, body=None):
    url = f'{WP_URL}/wp-json/wp/v2/{ep}'
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=HDR, method=method)
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        sys.exit(f'\n{method} {ep} -> HTTP {e.code}: {e.read().decode()[:300]}')

def flush_cache():
    """Purge the GoDaddy page cache AND the Cloudflare edge, headlessly.

    Backed by a custom REST route added to the server mu-plugin (fbf-tweaks.php)
    on 2026-08-04. It queues WPaaS Cache_V2::ban() onto the 'shutdown' action,
    which also calls flush_cdn() -- so unlike the admin-bar link this reaches the
    Cloudflare layer. No browser required.

    GoDaddy throttles bans, so a rapid repeat call may silently no-op.
    """
    url = f'{WP_URL}/wp-json/fbf/v1/flush-cache'
    req = urllib.request.Request(url, data=b'{}', headers=HDR, method='POST')
    try:
        with urllib.request.urlopen(req) as r:
            json.loads(r.read().decode())
            print('Cache flushed (GoDaddy + Cloudflare).')
            return True
    except urllib.error.HTTPError as e:
        print(f'Cache flush FAILED (HTTP {e.code}) - flush manually via the admin bar.')
        return False


# The inline NOAA tide card the region pages carried from 2026-06-21 until the
# 2026-08-15 rebuild re-saved them unslashed and broke its script. One wp:html
# block, one <script>, adjacent to the opening comment.
LEGACY_TIDE = re.compile(r'<!-- wp:html -->\s*<div class="fbf-tide-widget"[^>]*>.*?</script>\s*<!-- /wp:html -->', re.S)

def insert_at(cleaned, block, anchor):
    if anchor == 'replace-legacy-tide':
        m = LEGACY_TIDE.search(cleaned)
        if m:
            return cleaned[:m.start()] + block + cleaned[m.end():], 'replaced legacy tide block'
        anchor = 'before-h2'  # nothing to replace (never had the card) — fall through
    if anchor == 'gear-section':
        m = re.search(r'<h[23][^>]*>[^<]{0,30}[Gg]ear', cleaned)
        if m:
            return cleaned[:m.start()] + block + '\n\n' + cleaned[m.start():], 'before gear section'
        i = cleaned.find('<!-- FBF:solunar:end -->')
        if i != -1:
            cut = i + len('<!-- FBF:solunar:end -->')
            return cleaned[:cut] + '\n\n' + block + '\n' + cleaned[cut:], 'after solunar widget'
        anchor = 'before-h2'  # fall through
    if isinstance(anchor, tuple) and anchor[0] == 'before-text':
        i = cleaned.find(anchor[1])
        if i != -1:
            h2 = cleaned.rfind('<h2', 0, i)
            pos = h2 if h2 != -1 else i
            return cleaned[:pos] + block + '\n\n' + cleaned[pos:], f'before "{anchor[1]}"'
        anchor = 'before-h2'  # fall through
    if anchor == 'after-tide':
        # The tide card is itself a marker-wrapped loader now, so land AFTER its end
        # marker — inserting after the first </wp:html> would nest this block inside
        # the tide markers, and the next tide run would silently delete it.
        i = cleaned.find('<!-- FBF:tide:end -->')
        if i != -1:
            cut = i + len('<!-- FBF:tide:end -->')
            # normalise the surrounding blank lines so a re-run is byte-identical
            return cleaned[:cut] + '\n\n' + block + '\n\n' + cleaned[cut:].lstrip('\n'), 'after tide widget'
        i = cleaned.find('<!-- /wp:html -->')   # a page that never had the tide card
        if i != -1:
            cut = i + len('<!-- /wp:html -->')
            return cleaned[:cut] + '\n\n' + block + '\n' + cleaned[cut:], 'after first html block'
    if anchor == 'after-p':
        m = re.search(r'</p>', cleaned)
        if m:
            return cleaned[:m.end()] + '\n\n' + block + '\n' + cleaned[m.end():], 'after first paragraph'
    if anchor in ('before-h2', 'after-tide', 'after-p'):
        m = re.search(r'<h2', cleaned)
        if m:
            return cleaned[:m.start()] + block + '\n\n' + cleaned[m.start():], 'before first H2'
    return cleaned.rstrip() + '\n\n' + block + '\n', 'appended at end'

def upsert(content, block, marker, anchor):
    pat = re.compile(r'\n?<!-- FBF:' + re.escape(marker) + r':start -->.*?<!-- FBF:'
                     + re.escape(marker) + r':end -->\n?', re.S)

    # 'keep' = the post AUTHORS its own widget placement. Every other anchor
    # strips the existing block and re-inserts at the anchor, i.e. it RELOCATES
    # the widget on every run — which silently hoists hand-placed widgets out of
    # the section they were written into. Use 'keep' for any post whose body was
    # written with the markers already in the right spot.
    # 'replace-legacy-tide' is a keep-variant: first deploy swaps the legacy inline
    # card for the loader, every later run refreshes the loader where it sits.
    if anchor in ('keep', 'replace-legacy-tide'):
        m = pat.search(content)
        if m:
            return content[:m.start()] + '\n' + block + '\n' + content[m.end():], 'kept in place'
        return insert_at(content, block, 'before-h2' if anchor == 'keep' else anchor)   # first deploy

    return insert_at(pat.sub('', content), block, anchor)

def pin_to_commit(tpl):
    """Rewrite @main loader URLs to the commit currently checked out.

    build.py can't know the SHA (the commit doesn't exist until after it runs),
    but deploy.py always runs after commit + push, so it can. This matters
    because jsDelivr serves @main with max-age=604800: a reader who fetched the
    old bundle keeps it for a week while a new reader gets the new one. A commit
    SHA is immutable, so the URL necessarily changes whenever the bundle does.

    Refuses to pin a SHA that isn't pushed — jsDelivr would 404 on it.
    """
    def git(*args):
        return subprocess.run(('git',) + args, cwd=ROOT, capture_output=True,
                              text=True).stdout.strip()

    sha = git('rev-parse', 'HEAD')
    if not re.fullmatch(r'[0-9a-f]{40}', sha):
        print('  ! not a git checkout — leaving loaders on @main')
        return tpl

    if git('status', '--porcelain', 'dist'):
        sys.exit('dist/ has uncommitted changes — commit and push before deploying.')

    if not git('branch', '-r', '--contains', sha):
        sys.exit('HEAD (%s) is on no remote branch — jsDelivr would 404 on it.' % sha[:8])

    return tpl.replace('@main/dist/', '@' + sha + '/dist/')

def deploy_widget(key):
    w = DEPLOY[key]
    tpl_path = os.path.join(ROOT, w['template'])
    if not os.path.exists(tpl_path):
        sys.exit('No build for ' + key + ' — run: python3 build.py')
    tpl = pin_to_commit(open(tpl_path, encoding='utf-8').read())
    print(f"\n[{key}] -> {len(w['targets'])} page(s){'  [DRY RUN]' if DRY else ''}")
    for t in w['targets']:
        ptype, pid, preset = t[0], t[1], t[2]
        anchor = t[3] if len(t) > 3 else w['anchor']
        page = wp('GET', f'{ptype}/{pid}?context=edit&_fields=id,content')
        raw = (page.get('content') or {}).get('raw', '')
        verb = 'refresh' if ('FBF:' + w['marker'] + ':start') in raw else 'ADD'
        # A preset may carry a zone as "species@zone" (regs widget only). Splitting
        # here keeps the targets list readable and leaves single-value presets
        # (every other widget) working exactly as before.
        species, _, zone = preset.partition('@')
        # "+picker" on a region preset renders the widget with its region <select>
        # (tide/solunar only) — used on the tool pages, where the reader picks the water.
        picker = species.endswith('+picker')
        if picker:
            species = species[:-len('+picker')]
        block = tpl.replace(w['placeholder'], species)
        if '{{ZONE}}' in block:
            block = block.replace('{{ZONE}}', zone or 'gulf')
        if picker:
            block = block.replace('></div>', ' data-picker="1"></div>', 1)
        new, where = upsert(raw, block, w['marker'], anchor)
        if DRY:
            print(f"  {ptype}/{pid:<4} [{preset:<16}] would {verb:<7} ({where})  net {len(new)-len(raw):+,}b")
        else:
            wp('POST', f'{ptype}/{pid}', {'content': new})
            print(f"  {ptype}/{pid:<4} [{preset:<16}] {verb:<7} ({where})  OK")

def main():
    keys = KEYS or list(DEPLOY)
    for k in keys:
        if k not in DEPLOY:
            sys.exit('unknown widget: ' + k + ' (known: ' + ', '.join(DEPLOY) + ')')
        deploy_widget(k)
    if not DRY:
        print()
        flush_cache()
        print('Done.')

main()
