"""Accessibility audit for Taner's Quest Guide.
Run:  python3 tests/a11y/audit.py   (starts/stops its own server on 127.0.0.1:8773)
Writes raw results to tests/a11y/results.json and screenshots to tests/a11y/shots/.
"""
import json, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SHOTS = os.path.join(HERE, 'shots'); os.makedirs(SHOTS, exist_ok=True)
PORT = 8773
URL = f'http://127.0.0.1:{PORT}/'
AXE = open(os.path.join(HERE, 'node_modules', 'axe-core', 'axe.min.js')).read()
OUT = {}

def state_with(done_ids, mode='kid'):
    t = int(time.time() * 1000)
    return json.dumps({'schema': 1, 'updated': t, 'ticks': {f'step:{i}': {'v': True, 't': t} for i in done_ids},
                       'counts': {}, 'settings': {'mode': mode, 'voice': '', 'big': False, 'autoRead': False, 'wake': False, 't': t},
                       'lastBackup': 0, 'homeSeen': t, 'backupNudge': {}})

def fresh(ctx, done, mode):
    pg = ctx.new_page()
    pg.add_init_script(f"""(() => {{ if (!sessionStorage.getItem('seeded')) {{ indexedDB.deleteDatabase('ootq-taner');
        localStorage.setItem('ootq-taner:state', {json.dumps(state_with(done, mode))}); sessionStorage.setItem('seeded','1'); }} }})();""")
    pg.goto(URL); pg.wait_for_selector('#main section, #main .card'); pg.wait_for_timeout(300)
    return pg

def axe(pg, label):
    pg.evaluate(AXE) if not pg.evaluate('!!window.axe') else None
    r = pg.evaluate("""async () => { const r = await axe.run(document, {runOnly:{type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
        return r.violations.map(v => ({id:v.id, impact:v.impact, help:v.help, n:v.nodes.length,
            nodes:v.nodes.slice(0,6).map(n => ({t:n.target.join(' '), s:(n.failureSummary||'').slice(0,240)}))})); }""")
    OUT.setdefault('axe', {})[label] = r
    return r

TARGETS_JS = """(minKid) => { const out=[]; const sel='button,a[href],input:not([type=hidden]),select,summary,[role=button],[role=checkbox],[tabindex]:not([tabindex="-1"])';
  document.querySelectorAll(sel).forEach(el => { if (el.closest('.hide')) return; const r=el.getBoundingClientRect(); if(!r.width&&!r.height) return;
    let w=r.width,h=r.height; const lab=el.closest('label'); if(el.tagName==='INPUT'&&lab){const lr=lab.getBoundingClientRect(); w=Math.max(w,lr.width); h=Math.max(h,lr.height);}
    const name=(el.getAttribute('aria-label')||el.textContent||el.getAttribute('title')||'').trim().replace(/\\s+/g,' ').slice(0,50);
    if (w<44||h<44||(minKid&&(w<60||h<60))) out.push({tag:el.tagName.toLowerCase(), cls:(el.getAttribute('class')||''), name, w:Math.round(w), h:Math.round(h)}); });
  const seen={}; return out.filter(o=>{const k=o.tag+o.cls+o.w+'x'+o.h; if(seen[k]) {seen[k].count++; return false;} seen[k]=o; o.count=1; return true;}); }"""

NAMES_JS = """() => { const bad=[]; const names={};
  document.querySelectorAll('button,[role=button],[role=checkbox],a[href],select,input:not([type=hidden])').forEach(el=>{ if(el.closest('.hide')) return;
    const n=(el.getAttribute('aria-label')|| (el.labels&&el.labels[0]&&el.labels[0].textContent) || el.textContent||'').trim().replace(/\\s+/g,' ');
    if(!n) bad.push(el.outerHTML.slice(0,120)); names[n]=(names[n]||0)+1; });
  return {unnamed:bad, dupes:Object.entries(names).filter(([k,v])=>v>2).map(([k,v])=>k+' x'+v)}; }"""

HEADINGS_JS = """() => [...document.querySelectorAll('h1,h2,h3,h4,h5,h6,[role=heading]')].filter(h=>h.offsetParent||h.closest('.top')).map(h=>h.tagName+': '+h.textContent.trim().replace(/\\s+/g,' ').slice(0,50))"""

def keyboard(pg, n=40):
    seq = []
    pg.evaluate('document.activeElement && document.activeElement.blur(); window.scrollTo(0,0)')
    for _ in range(n):
        pg.keyboard.press('Tab')
        info = pg.evaluate("""() => { const el=document.activeElement; if(!el||el===document.body) return null; const cs=getComputedStyle(el);
            const r=el.getBoundingClientRect();
            return {tag:el.tagName.toLowerCase(), cls:(el.getAttribute('class')||'').baseVal!==undefined?el.getAttribute('class'):el.getAttribute('class'),
              name:(el.getAttribute('aria-label')||el.textContent||'').trim().replace(/\\s+/g,' ').slice(0,40),
              outline:cs.outlineStyle+' '+cs.outlineWidth+' '+cs.outlineColor, boxShadow:cs.boxShadow, y:Math.round(r.top), inView: r.bottom>0 && r.top<innerHeight}; }""")
        seq.append(info)
    return seq

def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        with sync_playwright() as pw:
            for bname, btype in (('chromium', pw.chromium), ('webkit', pw.webkit)):
                browser = btype.launch()
                ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, service_workers='block')
                views = {'kid': ['now', 'map', 'collect', 'settings'], 'parent': ['now', 'journey', 'map', 'collect', 'tips', 'settings']}
                for mode, tabs in views.items():
                    for scen, done in (('hints', ['c01']), ('boss', [f'c{i:02d}' for i in range(1, 12)])):
                        pg = fresh(ctx, done, mode)
                        for t in tabs:
                            if scen == 'boss' and t not in ('now',): continue
                            pg.click(f'[data-tab={t}]'); pg.wait_for_timeout(250)
                            if t == 'now' and scen == 'hints':
                                pg.click('.bulb[data-i="0"]'); pg.wait_for_timeout(100)
                            label = f'{bname}/{mode}/{t}/{scen}'
                            if bname == 'chromium':
                                axe(pg, label)
                                OUT.setdefault('targets', {})[label] = pg.evaluate(TARGETS_JS, mode == 'kid')
                                OUT.setdefault('names', {})[label] = pg.evaluate(NAMES_JS)
                                OUT.setdefault('headings', {})[label] = pg.evaluate(HEADINGS_JS)
                                OUT.setdefault('readbtn', {})[label] = pg.evaluate("""() => ({read: document.querySelectorAll('#main [data-act=say]').length,
                                    hinttexts: document.querySelectorAll('.hinttext').length, boss: !!document.querySelector('.boss'),
                                    bossRead: !!document.querySelector('.boss [data-act=say]'), areaInfoRead: !!document.querySelector('#areaInfo [data-act=say]'),
                                    tickRows: document.querySelectorAll('#main .listrow .tick').length, tickRowReads: document.querySelectorAll('#main .listrow [data-act=say]').length,
                                    counterRows: document.querySelectorAll('#main .pm').length})""")
                                pg.screenshot(path=os.path.join(SHOTS, f'{mode}-{t}-{scen}.png'), full_page=False)
                            if t in ('now', 'map', 'collect') and scen == 'hints':
                                OUT.setdefault('keyboard', {})[label] = keyboard(pg, 30)
                        pg.close()

                # ---- Focus after tick / counter / hint (focus loss on re-render)
                pg = fresh(ctx, ['c01'], 'parent')
                fl = {}
                pg.click('[data-tab=collect]'); pg.wait_for_timeout(200)
                pg.focus('.listrow .tick'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
                fl['afterTick'] = pg.evaluate('document.activeElement.tagName+"."+(document.activeElement.className||"")+" "+(document.activeElement.getAttribute("aria-label")||"")')
                pg.focus('.pm button[data-d="1"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
                fl['afterPlus'] = pg.evaluate('document.activeElement.tagName+"."+(document.activeElement.className||"")')
                pg.click('[data-tab=now]'); pg.wait_for_timeout(200)
                pg.focus('.bulb[data-i="0"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
                fl['afterHint'] = pg.evaluate('document.activeElement.tagName+"."+(document.activeElement.className||"")')
                pg.focus('.did'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
                fl['afterDid'] = pg.evaluate('document.activeElement.tagName+"#"+document.activeElement.id')
                fl['toast'] = pg.evaluate("""() => { const t=document.querySelector('.toast'); return t ? {role:t.getAttribute('role'), live:t.getAttribute('aria-live'), text:t.textContent.trim(), freshlyInserted:true} : null }""")
                pg.wait_for_timeout(7300)
                fl['toastGoneAfter7s'] = pg.evaluate('!document.querySelector(".toast")')
                OUT.setdefault('focusLoss', {})[bname] = fl

                # ---- Dialog behaviour (Add to Home Screen guide)
                pg.click('[data-tab=settings]'); pg.wait_for_timeout(200)
                opener = pg.locator('[data-act=homeguide]').first
                opener.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
                d = {}
                d['attrs'] = pg.evaluate("""() => { const o=document.querySelector('[role=dialog]'); return o ? {modal:o.getAttribute('aria-modal'), labelledby:o.getAttribute('aria-labelledby'), label:o.getAttribute('aria-label')} : null }""")
                d['focusOnOpen'] = pg.evaluate('document.activeElement.textContent.trim()')
                trapped = []
                for _ in range(4):
                    pg.keyboard.press('Tab'); trapped.append(pg.evaluate('!!document.activeElement.closest("[role=dialog]")'))
                d['focusStaysInDialogOnTab'] = trapped
                d['backgroundInert'] = pg.evaluate("document.querySelector('main').inert || document.querySelector('main').getAttribute('aria-hidden')")
                pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
                d['closedByEscape'] = pg.evaluate('!document.querySelector("[role=dialog]")')
                d['focusAfterClose'] = pg.evaluate('document.activeElement.tagName + " " + (document.activeElement.dataset.act||"")')
                OUT.setdefault('dialog', {})[bname] = d

                # ---- Map: what does the accessibility tree expose?
                pg.click('[data-tab=map]'); pg.wait_for_timeout(300)
                if bname == 'chromium':
                    cdp = ctx.new_cdp_session(pg)
                    tree = cdp.send('Accessibility.getFullAXTree')['nodes']
                    svgimg = [n for n in tree if n.get('role', {}).get('value') == 'image' and 'Hyrule' in str(n.get('name', {}).get('value', ''))]
                    places = [n for n in tree if n.get('role', {}).get('value') == 'button' and not n.get('ignored')]
                    OUT['mapAX'] = {'svgImgNode': len(svgimg), 'svgChildIds': (svgimg[0].get('childIds') if svgimg else None),
                                    'buttonsExposed': [n.get('name', {}).get('value') for n in places][:60]}
                    OUT['mapAX']['focusableNodes'] = pg.evaluate("document.querySelectorAll('.area-node[tabindex]').length")
                    pg.focus('.area-node'); pg.wait_for_timeout(100)
                    OUT['mapAX']['nodeFocusStyle'] = pg.evaluate("(()=>{const cs=getComputedStyle(document.activeElement);return cs.outlineStyle+' '+cs.outlineWidth+' '+cs.outlineColor})()")
                    pg.screenshot(path=os.path.join(SHOTS, 'map-node-focused.png'))
                pg.close()

                # ---- Reduced motion + 200% zoom (emulated as half-width viewport + text zoom)
                if bname == 'chromium':
                    rctx = browser.new_context(viewport={'width': 390, 'height': 844}, reduced_motion='reduce', service_workers='block')
                    pg = fresh(rctx, ['c01'], 'kid'); pg.click('[data-tab=map]'); pg.wait_for_timeout(300)
                    OUT['reducedMotion'] = {
                        'pulseAnimation': pg.evaluate("(()=>{const p=document.querySelector('.pulse');return p?getComputedStyle(p).animationName:'none-el'})()"),
                        'smoothScrollInCode': 'behavior:\'smooth\'' in open(os.path.join(ROOT, 'index.html')).read()}
                    rctx.close()
                    zoom = {}
                    for name, vp in (('iphone@200%', {'width': 195, 'height': 422}), ('ipad@200%', {'width': 410, 'height': 590})):
                        zctx = browser.new_context(viewport=vp, service_workers='block')
                        for mode in ('kid', 'parent'):
                            pg = fresh(zctx, ['c01'], mode)
                            for t in (['now', 'map', 'collect', 'settings'] if mode == 'kid' else ['now', 'journey', 'collect', 'tips', 'settings']):
                                inview = pg.evaluate(f"(()=>{{const b=document.querySelector('[data-tab={t}]').getBoundingClientRect();return b.left>=0&&b.right<=innerWidth}})()")
                                pg.evaluate(f"document.querySelector('[data-tab={t}]').click()"); pg.wait_for_timeout(200)
                                r = pg.evaluate("""() => ({hScroll: document.documentElement.scrollWidth > innerWidth+1, scrollW: document.documentElement.scrollWidth,
                                    tabsH: Math.round(document.querySelector('.tabs').getBoundingClientRect().height), topH: Math.round(document.querySelector('.top').getBoundingClientRect().height),
                                    vh: innerHeight, clippedTabLabels: [...document.querySelectorAll('.tabs span')].filter(s=>s.scrollWidth>s.clientWidth+1||s.getBoundingClientRect().right>innerWidth).map(s=>s.textContent),
                                    overflowEls: [...document.querySelectorAll('#main *')].filter(e=>{const b=e.getBoundingClientRect(); return b.right>innerWidth+2 && !e.closest('.mapwrap')}).slice(0,5).map(e=>e.tagName+'.'+(e.getAttribute('class')||''))})""")
                                r['tabButtonOnScreen'] = inview; r['tabRects'] = pg.evaluate("[...document.querySelectorAll('.tabs button')].map(b=>b.dataset.tab+':'+Math.round(b.getBoundingClientRect().left)+'-'+Math.round(b.getBoundingClientRect().right))"); zoom[f'{name}/{mode}/{t}'] = r
                                pg.screenshot(path=os.path.join(SHOTS, f'zoom-{name.split("@")[0]}-{mode}-{t}.png'))
                            pg.close()
                        zctx.close()
                    OUT['zoom'] = zoom
                ctx.close(); browser.close()
    finally:
        srv.terminate(); srv.wait()
    with open(os.path.join(HERE, 'results.json'), 'w') as f: json.dump(OUT, f, indent=1)
    print('done')

if __name__ == '__main__':
    main()
