"""Looks/layout screenshots + automated layout checks. Run: python3 tests/looks/shoot.py
Needs a server on 127.0.0.1:8772 (python3 -m http.server 8772 --bind 127.0.0.1)."""
import json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, 'shots'); os.makedirs(OUT, exist_ok=True)
URL = 'http://127.0.0.1:8772/'
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
VPS = {'se': (375, 667), 'iphone': (390, 844), 'iphone-land': (844, 390), 'ipad': (820, 1180), 'ipad-land': (1180, 820)}
only = sys.argv[1:]  # optional filter of vp names

t = open(os.path.join(ROOT, 'data.js')).read()
G = json.loads(t[t.index('=') + 1:].rstrip().rstrip(';'))
MAIN = [s for s in G['steps'] if not s.get('optional')]
HINT = next(s for s in MAIN if len(s.get('hints') or []) >= 3 and not s.get('boss'))
BOSS = next(s for s in MAIN if s.get('boss'))
LONG = max(MAIN, key=lambda s: len(s['kidTitle']) + len(s['kidSay']))

def state(mode, big, upto=None, all_=False):
    ticks = {}
    for s in MAIN:
        if upto and s['id'] == upto: break
        if upto or all_: ticks['step:' + s['id']] = {'v': True, 't': 1}
    return {'schema': 1, 'updated': 1, 'ticks': ticks, 'counts': {'skull:kokiri': {'v': 2, 't': 1}},
            'settings': {'mode': mode, 'voice': '', 'big': big, 'autoRead': False, 'wake': False, 't': 1},
            'lastBackup': 1, 'homeSeen': 1, 'backupNudge': {}}

CHECK_JS = r"""() => {
 const W = innerWidth, out = {overflowX: document.documentElement.scrollWidth - W, wide: [], small: [], clipped: []};
 for (const el of document.querySelectorAll('main *, .tabs *, #layer *, .toast *')){
   const r = el.getBoundingClientRect(); if (!r.width) continue;
   if (r.right > W + 1 && !el.closest('.mapwrap')) out.wide.push(el.tagName + '.' + el.className + ' ' + (el.textContent||'').trim().slice(0,30) + ' right=' + Math.round(r.right));
   if (el.matches('button, a, input, select, [role=button], summary') && !el.closest('svg') && !el.closest('.foot')){
     const sz = Math.min(r.width, r.height); if (sz < 44) out.small.push(el.tagName + '.' + el.className + ' "' + (el.getAttribute('aria-label')||el.textContent||'').trim().slice(0,28) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
   }
   if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflowX !== 'auto' && el.clientWidth && !el.closest('svg') && !el.closest('.mapwrap')) out.clipped.push(el.tagName + '.' + el.className + ' sw=' + el.scrollWidth + ' cw=' + el.clientWidth);
 }
 out.wide = [...new Set(out.wide)].slice(0, 12); out.small = [...new Set(out.small)].slice(0, 25); out.clipped = [...new Set(out.clipped)].slice(0, 12);
 return out; }"""

MAP_JS = r"""() => { // label vs marker/label overlap inside map svg (in svg units)
 const svg = document.querySelector('.mapwrap svg'); if (!svg) return [];
 const texts = [...svg.querySelectorAll('g.area-node text')].map(t => ({n: t.textContent, b: t.getBBox()}));
 const marks = [...svg.querySelectorAll('g.area-node circle, g.area-node rect')].map(m => { const b = m.getBBox(); const g = m.closest('g'); return {n: g.dataset.area, b}; });
 const hit = (a, b) => a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;
 const res = [];
 texts.forEach((t, i) => { texts.forEach((u, j) => { if (j > i && hit(t.b, u.b)) res.push('label "' + t.n + '" overlaps label "' + u.n + '"'); });
   marks.forEach(m => { if (hit(t.b, m.b) && !svg.querySelector(`g[data-area="${m.n}"] text`)?.textContent?.includes(t.n)) res.push('label "' + t.n + '" overlaps marker ' + m.n); }); });
 return res; }"""

report = {}

def shot(pg, name, full=False):
    p = os.path.join(OUT, name + '.png'); pg.screenshot(path=p, full_page=full); return p

def check(pg, key):
    r = pg.evaluate(CHECK_JS)
    if r['overflowX'] > 0 or r['wide'] or r['small'] or r['clipped']: report[key] = r

def run():
    with sync_playwright() as pw:
        br = pw.webkit.launch()
        for vp, (w, h) in VPS.items():
            if only and vp not in only: continue
            for mode in ('kid', 'parent'):
                for big in (False, True):
                    tag = f'{vp}-{mode}' + ('-big' if big else '')
                    holder = {}
                    def load(st):
                        if holder.get('ctx'): holder['ctx'].close()
                        c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, has_touch=True, is_mobile=True, user_agent=UA, service_workers='block')
                        c.add_init_script('localStorage.setItem("ootq-taner:state", ' + json.dumps(json.dumps(st)) + ')')
                        holder['ctx'] = c; p = c.new_page(); holder['pg'] = p
                        p.goto(URL); p.wait_for_selector('#main .card'); p.wait_for_timeout(150)
                        return p
                    pg = load(state(mode, big))
                    shot(pg, f'{tag}-now'); check(pg, f'{tag}-now')
                    if not big: shot(pg, f'{tag}-now-full', True)
                    tabs = ['map', 'collect', 'settings'] + (['journey', 'tips'] if mode == 'parent' else [])
                    for tb in tabs:
                        pg.click(f'[data-tab={tb}]'); pg.wait_for_timeout(250)
                        shot(pg, f'{tag}-{tb}'); check(pg, f'{tag}-{tb}')
                        if tb not in ('map', 'journey', 'collect') and vp in ('se', 'ipad'): shot(pg, f'{tag}-{tb}-full', True)
                        if tb == 'map':
                            ov = pg.evaluate(MAP_JS)
                            if ov: report[f'{tag}-map-overlaps'] = ov
                    # hint states
                    pg = load(state(mode, big, upto=HINT['id']))
                    b = lambda i: pg.locator('.now .bulb').nth(i)
                    b(0).click(); pg.wait_for_timeout(100); b(1).click(); pg.wait_for_timeout(100); b(2).click(); pg.wait_for_timeout(100)
                    pg.locator('.now .hints').scroll_into_view_if_needed(); shot(pg, f'{tag}-hints-armed'); check(pg, f'{tag}-hints')
                    pg.locator('.now .bulb').nth(2).click(); pg.wait_for_timeout(100)
                    pg.locator('.now .hints').scroll_into_view_if_needed(); shot(pg, f'{tag}-hints-all')
                    if vp in ('se', 'ipad'): shot(pg, f'{tag}-hints-full', True)
                    # boss
                    pg = load(state(mode, big, upto=BOSS['id']))
                    pg.locator('.now .boss').scroll_into_view_if_needed(); shot(pg, f'{tag}-boss'); check(pg, f'{tag}-boss')
                    # longest text step
                    pg = load(state(mode, big, upto=LONG['id'])); shot(pg, f'{tag}-longstep'); check(pg, f'{tag}-longstep')
                    # toast after I did it
                    pg.click('button.did'); pg.wait_for_timeout(500); shot(pg, f'{tag}-toast'); check(pg, f'{tag}-toast')
                    # end screen
                    pg = load(state(mode, big, all_=True)); shot(pg, f'{tag}-end'); check(pg, f'{tag}-end')
                    # add to home screen guide (shown on first iOS launch)
                    st = state(mode, big); st['homeSeen'] = 0; pg = load(st); pg.wait_for_selector('.overlay'); shot(pg, f'{tag}-homeguide'); check(pg, f'{tag}-homeguide')
                    pg.click('[data-act=close]')
                    # photo viewer
                    if not big:
                        pg.evaluate("photoFor = currentStep().id")
                        pg.set_input_files('#photoIn', os.path.join(ROOT, 'tests', 'sample.jpg')); pg.wait_for_timeout(800)
                        shot(pg, f'{tag}-photo-toast')
                        pg.locator('.now .photos img').first.scroll_into_view_if_needed(); shot(pg, f'{tag}-photo-thumb')
                        pg.locator('.now .photos img').first.click(); pg.wait_for_selector('.viewer img'); pg.wait_for_timeout(300)
                        shot(pg, f'{tag}-photoviewer'); check(pg, f'{tag}-photoviewer')
                    holder['ctx'].close()
                    print('done', tag, flush=True)
        br.close()
    with open(os.path.join(HERE, 'auto_checks' + ('-' + '-'.join(only) if only else '') + '.json'), 'w') as f: json.dump(report, f, indent=1)
    print('HINT', HINT['id'], 'BOSS', BOSS['id'], 'LONG', LONG['id'])

run()
