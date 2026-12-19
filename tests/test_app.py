"""Automated checks for Taner's Quest Guide. Run: python3 tests/test_app.py"""
import json, os, re, subprocess, sys, time, socket
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, 'tests', 'shots'); os.makedirs(SHOTS, exist_ok=True)
PORT = 8765
URL = f'http://localhost:{PORT}/'
results = []

def ok(name, cond, info=''):
    results.append((name, bool(cond), info)); print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(info) if info and not cond else ''))

def serve():
    s = socket.socket();
    if s.connect_ex(('localhost', PORT)) == 0: s.close(); return None
    s.close()
    p = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1); return p

def data():
    t = open(os.path.join(ROOT, 'data.js')).read()
    return json.loads(t[t.index('=') + 1:].rstrip().rstrip(';'))

def parent(pg):
    pg.click('[data-tab=settings]')
    if 'Kid mode' in pg.inner_text('#modeTag'):
        q = pg.inner_text('.card p[style*="1.4em"]'); a, b = map(int, re.findall(r'\d+', q)[:2])
        pg.fill('#gateIn', str(a * b)); pg.click('[data-act=gate]')

def main():
    srv = serve(); G = data()
    main_steps = [s for s in G['steps'] if not s.get('optional')]
    errors = []
    with sync_playwright() as pw:
        for bname, btype in (('chromium', pw.chromium), ('webkit', pw.webkit)):
            browser = btype.launch()
            for dev, vp in (('iphone', {'width': 390, 'height': 844}), ('ipad', {'width': 820, 'height': 1180}), ('ipad-land', {'width': 1180, 'height': 820})):
                ctx = browser.new_context(viewport=vp, device_scale_factor=2, has_touch=True, service_workers='block')
                pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(f'{bname}/{dev}: {e}'))
                pg.goto(URL); pg.wait_for_selector('#nowTitle')
                pg.screenshot(path=f'{SHOTS}/{bname}-{dev}-now.png', full_page=False)
                if dev == 'iphone':
                    t0 = pg.inner_text('#nowTitle')
                    ok(f'{bname}: first card is first story step', t0 == main_steps[0]['kidTitle'], t0)
                    pg.click('button.did'); pg.wait_for_timeout(200)
                    ok(f'{bname}: I did it advances', pg.inner_text('#nowTitle') == main_steps[1]['kidTitle'])
                    pg.wait_for_timeout(900); pg.click('.toast [data-act=undo]'); pg.wait_for_timeout(200)
                    ok(f'{bname}: undo works', pg.inner_text('#nowTitle') == main_steps[0]['kidTitle'])
                    pg.click('button.did'); pg.wait_for_timeout(900); pg.click('button.did'); pg.wait_for_timeout(200)
                    pg.reload(); pg.wait_for_selector('#nowTitle')
                    ok(f'{bname}: progress survives reload', pg.inner_text('#nowTitle') == main_steps[2]['kidTitle'])
                    # hints in order
                    hs = next(s for s in main_steps[3:] if s.get('hints') and len(s['hints']) >= 3)
                    pg.evaluate("""id=>{const s=JSON.parse(localStorage.getItem('ootq-taner:state'))||{ticks:{},counts:{},settings:{}};const G=window.GUIDE;for(const x of G.steps){if(x.id===id)break;if(!x.optional)s.ticks['step:'+x.id]={v:true,t:Date.now()}}s.updated=Date.now();localStorage.setItem('ootq-taner:state',JSON.stringify(s));}""", hs['id'])
                    pg.evaluate("indexedDB.deleteDatabase('ootq-taner')"); pg.reload(); pg.wait_for_selector('#nowTitle')
                    ok(f'{bname}: card jumps to hint step', pg.inner_text('#nowTitle') == hs['kidTitle'], pg.inner_text('#nowTitle'))
                    b = pg.locator('.now .bulb')
                    ok(f'{bname}: hint 2 locked before hint 1', b.nth(1).is_disabled())
                    b.nth(0).click(); b = pg.locator('.now .bulb'); b.nth(1).click(); b = pg.locator('.now .bulb'); b.nth(2).click()
                    ok(f'{bname}: answer needs second tap', pg.locator('.now .hinttext').count() == 3 and hs['hints'][2] not in pg.inner_text('.now'))
                    pg.locator('.now .bulb').nth(2).click()
                    ok(f'{bname}: answer shows after second tap', hs['hints'][2] in pg.inner_text('.now'))
                    # parent gate
                    pg.click('[data-tab=settings]'); pg.fill('#gateIn', '1'); pg.click('[data-act=gate]')
                    ok(f'{bname}: wrong gate answer stays kid', 'Kid mode' in pg.inner_text('#modeTag'))
                    q = pg.inner_text('.card p[style*="1.4em"]'); a, bb = map(int, re.findall(r'\d+', q)[:2])
                    pg.fill('#gateIn', str(a * bb)); pg.click('[data-act=gate]')
                    ok(f'{bname}: right gate answer opens grown-up mode', 'Grown-up' in pg.inner_text('#modeTag'))
                    pg.click('[data-tab=journey]'); pg.wait_for_selector('.chapter')
                    pg.screenshot(path=f'{SHOTS}/{bname}-{dev}-journey.png')
                    pg.click('[data-tab=map]'); pg.wait_for_selector('.mapwrap svg')
                    ok(f'{bname}: map shows You are here', 'You are here' in pg.inner_html('.mapwrap'))
                    pg.screenshot(path=f'{SHOTS}/{bname}-{dev}-map.png', full_page=True)
                    pg.click('[data-tab=collect]'); pg.wait_for_selector('.counter')
                    plus = pg.locator('[data-act=cnt][data-d="1"]').first; mx = int(plus.get_attribute('data-max'))
                    for _ in range(mx + 3): pg.locator('[data-act=cnt][data-d="1"]').first.click()
                    ok(f'{bname}: spider counter stops at max', f'{mx}/{mx}' in pg.locator('.pm b').first.inner_text())
                    pg.screenshot(path=f'{SHOTS}/{bname}-{dev}-collect.png')
                    pg.click('[data-tab=tips]'); pg.wait_for_selector('.sec'); pg.screenshot(path=f'{SHOTS}/{bname}-{dev}-tips.png')
                    pg.click('[data-tab=settings]'); pg.screenshot(path=f'{SHOTS}/{bname}-{dev}-settings.png', full_page=True)
                    # photo
                    pg.click('[data-tab=now]'); pg.set_input_files('#photoIn', os.path.join(ROOT, 'tests', 'sample.jpg')) if False else None
                    with pg.expect_file_chooser() as fc: pg.click('.now [data-act=photo]')
                    fc.value.set_files(os.path.join(ROOT, 'tests', 'sample.jpg')); pg.wait_for_selector('.now .photos img', timeout=5000)
                    dims = pg.evaluate("async()=>{const r=await new Promise(res=>{const q=indexedDB.open('ootq-taner');q.onsuccess=()=>{const t=q.result.transaction('photos').objectStore('photos').getAll();t.onsuccess=()=>res(t.result)}});const b=await createImageBitmap(new Blob([r[0].buf],{type:r[0].type}));return [b.width,b.height]}")
                    ok(f'{bname}: photo saved and shrunk to 1280', max(dims) == 1280, dims)
                    pg.reload(); pg.wait_for_selector('.now .photos img', timeout=5000); ok(f'{bname}: photo survives reload', True)
                    # backup -> wipe -> restore
                    pg.click('[data-tab=settings]')
                    with pg.expect_download() as dl: pg.click('[data-act=backup]')
                    path = os.path.join(SHOTS, f'backup-{bname}.json'); dl.value.save_as(path)
                    before = pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks")
                    pg.evaluate("localStorage.setItem('poe2-other-app','keep me')")
                    pg.evaluate("dbp.then(d=>d.close())"); pg.evaluate("localStorage.removeItem('ootq-taner:state')"); pg.evaluate("new Promise(r=>{const q=indexedDB.deleteDatabase('ootq-taner');q.onsuccess=r;q.onblocked=r;q.onerror=r})")
                    pg.reload(); pg.wait_for_selector('#main')
                    ok(f'{bname}: wipe really wiped (test setup)', pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('ootq-taner:state')||'{\"ticks\":{}}').ticks).length") == 0)
                    parent(pg)
                    with pg.expect_file_chooser() as fc: pg.click('[data-act=restore]')
                    fc.value.set_files(path); pg.wait_for_timeout(400)
                    after = pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks")
                    ok(f'{bname}: restore brings back every tick', all(after.get(k, {}).get('v') == v['v'] for k, v in before.items()), (len(before), len(after)))
                    ok(f'{bname}: other apps\' data untouched', pg.evaluate("localStorage.getItem('poe2-other-app')") == 'keep me')
                    # reset needs typed RESET and keeps other apps
                    pg.click('[data-act=reset]'); pg.fill('#askIn','nope'); pg.click('[data-act=askyes]'); pg.wait_for_timeout(200); pg.click('[data-act=askno]')
                    ok(f'{bname}: reset refuses without RESET', len(pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks")) > 0)
                ctx.close()
            browser.close()

        # --- saved-data safety: old v1 fixture + changed guide, and copy-merge ---
        browser = pw.chromium.launch(); ctx = browser.new_context(service_workers='block'); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(f'fixture: {e}'))
        fixture = json.load(open(os.path.join(ROOT, 'tests', 'fixture_v1.json')))
        pg.goto(URL); pg.wait_for_selector('#nowTitle'); pg.wait_for_timeout(500); pg.evaluate("s=>localStorage.setItem('ootq-taner:state',JSON.stringify(s))", fixture)
        pg.reload(); pg.wait_for_selector('#nowTitle'); pg.wait_for_timeout(600)
        st = pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state'))")
        ok('fixture: every old tick kept (incl. ids no longer in guide)', all(k in st['ticks'] for k in fixture['ticks']))
        ok('fixture: old settings kept', st['settings']['mode'] == fixture['settings']['mode'])
        ok('fixture: unknown future fields kept', st.get('futureField') == fixture.get('futureField'))
        # merge: idb newer for c03, ls newer for c04
        pg.evaluate("dbp.then(d=>d.close())")
        pg.evaluate("""()=>new Promise(res=>{const T=Date.now();const ls={schema:1,ticks:{'step:c03':{v:false,t:T-5000},'step:c04':{v:true,t:T}},counts:{},settings:{mode:'kid',t:1}};
           localStorage.setItem('ootq-taner:state',JSON.stringify(ls));const q=indexedDB.open('ootq-taner',1);q.onupgradeneeded=()=>{q.result.createObjectStore('kv');q.result.createObjectStore('photos',{keyPath:'id'})};
           q.onsuccess=()=>{const tx=q.result.transaction('kv','readwrite');tx.objectStore('kv').put({schema:1,ticks:{'step:c03':{v:true,t:T},'step:c04':{v:false,t:T-5000}},counts:{},settings:{mode:'kid',t:1}},'state');tx.oncomplete=()=>{q.result.close();res()}}})""")
        pg.reload(); pg.wait_for_selector('#nowTitle'); pg.wait_for_timeout(600)
        t = pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks")
        ok('merge: newest change wins per item (both directions)', t['step:c03']['v'] is True and t['step:c04']['v'] is True)
        ctx.close()


        # --- fixes from the features tester ---
        ctx = browser.new_context(service_workers='block', viewport={'width':390,'height':844}); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(f'extra: {e}'))
        pg.goto(URL); pg.wait_for_selector('#nowTitle')
        first_dungeon = next(s for s in main_steps if s['area'] in ('dekutree',))
        pg.evaluate("id=>{for(const x of GUIDE.steps){if(x.id===id)break;if(!x.optional)S.ticks['step:'+x.id]={v:true,t:Date.now()}}save();setSetting('mode','parent');render()}", first_dungeon['id'])
        pg.click('[data-tab=map]'); pg.wait_for_selector('.mapwrap svg')
        ok('map pin shows inside a dungeon (no NaN)', 'NaN' not in pg.inner_html('.mapwrap') and pg.locator('.mapwrap .pulse').count() == 1)
        pg.click('[data-tab=now]'); t0 = pg.inner_text('#nowTitle')
        pg.dblclick('button.did'); pg.wait_for_timeout(300)
        idx = [s['kidTitle'] for s in main_steps].index(t0)
        ok('double tap ticks only one step', pg.inner_text('#nowTitle') == main_steps[idx+1]['kidTitle'], pg.inner_text('#nowTitle'))
        pg.wait_for_timeout(100); pg.locator('.toast [data-act=undo]').click()
        ok('undo ignored in first moment after toast', pg.inner_text('#nowTitle') == main_steps[idx+1]['kidTitle'])
        # two tabs
        pg2 = ctx.new_page(); pg2.goto(URL); pg2.wait_for_selector('#nowTitle')
        pg.evaluate("setTick('step:zzA', true)"); pg2.evaluate("setTick('hp:zzB', true)")
        pg.wait_for_timeout(300)
        t = pg2.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks")
        ok('two tabs: both tabs\' ticks kept', 'step:zzA' in t and 'hp:zzB' in t)
        pg2.close(); ctx.close()
        # IndexedDB that never answers
        ctx = browser.new_context(service_workers='block'); pg = ctx.new_page()
        pg.add_init_script("indexedDB.open = () => ({})")
        pg.goto(URL)
        try: pg.wait_for_selector('#nowTitle', timeout=4000); hung_ok = True
        except Exception: hung_ok = False
        ok('app still opens if the database never answers', hung_ok)
        ctx.close()


        # journey keeps chapters you opened; photo backup in two taps; where-are-we by order
        ctx = browser.new_context(service_workers='block', viewport={'width':820,'height':1180}); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(f'extra2: {e}'))
        pg.goto(URL); pg.wait_for_selector('#nowTitle'); pg.evaluate("setSetting('mode','parent');render()")
        pg.click('[data-tab=journey]'); pg.wait_for_selector('.chapter')
        pg.locator('.chapter').nth(4).locator('> summary').click()
        pg.locator('.chapter').nth(4).locator('.tick').first.click(); pg.wait_for_timeout(200)
        ok('journey: opened chapter stays open after a tick', pg.evaluate("document.querySelectorAll('.chapter')[4].open"))
        pg.click('[data-tab=now]')
        with pg.expect_file_chooser() as fc: pg.click('.now [data-act=photo]')
        fc.value.set_files(os.path.join(ROOT, 'tests', 'sample.jpg')); pg.wait_for_selector('.now .photos img')
        pg.click('[data-tab=settings]'); pg.click('[data-act=backupphotos]'); pg.wait_for_selector('text=Share photos backup')
        with pg.expect_download() as dl: pg.click('[data-act=backupphotos]')
        pp = os.path.join(SHOTS, 'photos-backup.json'); dl.value.save_as(pp); d = json.load(open(pp))
        ok('photo backup works in two taps', d['kind'] == 'ootq-taner-photos' and len(d['photos']) == 1)
        pre = set(pg.evaluate("Object.entries(S.ticks).filter(([k,v])=>v.v&&k.startsWith('step:')).map(([k])=>k.slice(5))"))
        pg.select_option('#chapSel', '0'); pg.click('[data-act=upto]'); pg.click('[data-act=askyes]'); pg.wait_for_timeout(200)
        ticked = pg.evaluate("Object.entries(S.ticks).filter(([k,v])=>v.v&&k.startsWith('step:')).map(([k])=>k.slice(5))")
        first_ch = [s['id'] for s in G['steps'] if s['chapter'] == G['steps'][0]['chapter']]
        later = [x for x in ticked if x not in first_ch[:len([1 for s in G['steps'][:len(first_ch)]])] ]
        ok('where-are-we ticks only the first chapter run', set(ticked) - pre <= set(s['id'] for s in G['steps'][:next(i for i,s in enumerate(G['steps']) if s['chapter'] != G['steps'][0]['chapter'])]), ticked)
        ctx.close()

        # --- offline with the service worker (chromium) ---
        ctx = browser.new_context(); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(f'offline: {e}'))
        pg.goto(URL); pg.wait_for_selector('#nowTitle')
        pg.evaluate("caches.open('poe2-cache-v1')")
        pg.evaluate("navigator.serviceWorker.ready"); pg.wait_for_timeout(1500)
        pg.reload(); pg.wait_for_timeout(800)
        ctx.set_offline(True)
        pg.reload(); pg.wait_for_selector('#nowTitle', timeout=8000)
        ok('offline: app opens with no internet', 'Taner' in pg.title())
        ok('offline: guide data available offline', pg.evaluate("window.GUIDE.steps.length") == len(G['steps']))
        ok('offline: other apps\' caches untouched', 'poe2-cache-v1' in pg.evaluate("caches.keys()"))
        ctx.close(); browser.close()
    if srv: srv.terminate()
    for e in errors: print('PAGE ERROR', e)
    ok('no JavaScript errors on any page', not errors, errors[:3])
    bad = [r for r in results if not r[1]]
    print(f'\n{len(results) - len(bad)}/{len(results)} passed')
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
