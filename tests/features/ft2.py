import json, os, re, sys, time, tempfile
from playwright.sync_api import sync_playwright
URL='http://localhost:8771/'
ROOT='/home/claude/zelda-guide'
t=open(ROOT+'/data.js').read(); G=json.loads(t[t.index('=')+1:].rstrip().rstrip(';'))
MAIN=[s for s in G['steps'] if not s.get('optional')]
TMP=tempfile.mkdtemp()
def log(*a): print(*a, flush=True)
def parent(pg):
    pg.click('[data-tab=settings]')
    if 'Kid mode' in pg.inner_text('#modeTag'):
        q = pg.inner_text('.card p[style*="1.4em"]'); a, b = map(int, re.findall(r'\d+', q)[:2])
        pg.fill('#gateIn', str(a*b)); pg.click('[data-act=gate]')
def ticks(pg): return pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks")
def restore_file(pg, obj_or_text, name='r.json'):
    p=os.path.join(TMP,name); open(p,'w').write(obj_or_text if isinstance(obj_or_text,str) else json.dumps(obj_or_text))
    with pg.expect_file_chooser() as fc: pg.click('[data-act=restore]')
    fc.value.set_files(p); pg.wait_for_timeout(500)
    tt=pg.locator('.toast'); return tt.inner_text() if tt.count() else None
with sync_playwright() as pw:
    br=pw.chromium.launch()
    # ---------- two tabs ----------
    ctx=br.new_context(service_workers='block'); errs=[]
    a=ctx.new_page(); a.on('pageerror', lambda e: errs.append(str(e))); a.goto(URL); a.wait_for_selector('#nowTitle')
    b=ctx.new_page(); b.on('pageerror', lambda e: errs.append(str(e))); b.goto(URL); b.wait_for_selector('#nowTitle')
    a.click('button.did'); a.click('button.did'); a.wait_for_timeout(200)
    log('tab A ticked', sorted(ticks(a)))
    b.click('[data-tab=collect]'); b.locator('[data-act=tick]').first.click(); b.wait_for_timeout(300)
    log('after tab B ticks a heart piece:', sorted(ticks(b)))
    b.reload(); b.wait_for_selector('#main .card'); b.wait_for_timeout(300)
    log('after reload B:', sorted(ticks(b)))
    # reset in A then tick in B
    parent(a); a.once('dialog', lambda d:d.accept('RESET')); a.click('[data-act=reset]'); a.wait_for_timeout(300)
    log('after reset in A:', sorted(ticks(a)))
    b.click('[data-tab=now]'); b.click('button.did'); b.wait_for_timeout(300)
    a.reload(); a.wait_for_selector('#main .card'); a.wait_for_timeout(300)
    log('after B taps did post-reset, A reload ticks:', sorted(ticks(a)))
    ctx.close()
    # ---------- restore edge cases ----------
    ctx=br.new_context(service_workers='block', accept_downloads=True); pg=ctx.new_page(); errs2=[]; pg.on('pageerror', lambda e: errs2.append(str(e)))
    pg.on('console', lambda m: errs2.append('console:'+m.text) if m.type=='error' else None)
    pg.goto(URL); pg.wait_for_selector('#nowTitle'); pg.click('button.did'); parent(pg)
    log('corrupt text:', restore_file(pg,'{not json'))
    log('empty file:', restore_file(pg,''))
    log('raw old state (no kind):', restore_file(pg, {'schema':1,'ticks':{'step:c05':{'v':True,'t':1}}}))
    log('state is string:', restore_file(pg, {'kind':'ootq-taner-progress','state':'hello'}))
    st=pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state'))"); log('  junk keys added to state:', [k for k in st if k.isdigit()][:6])
    log('ticks is array:', restore_file(pg, {'kind':'ootq-taner-progress','state':{'ticks':[{'v':True}], 'counts':{'skull:kokiri':{'v':999,'t':9e15}}}}))
    pg.click('[data-tab=collect]'); log('  kokiri spiders after counts=999 restore:', pg.locator('.listrow:has([data-id="skull:kokiri"]) .pm b').inner_text(), '| total:', pg.locator('.counter').nth(1).inner_text().replace('\n',' '))
    parent(pg)
    log('boolean ticks (old format):', restore_file(pg, {'kind':'ootq-taner-progress','state':{'ticks':{'step:c09':True}}}))
    log('  c09 done?', pg.evaluate("isDone('step:c09')"))
    log('proto file:', restore_file(pg, '{"kind":"ootq-taner-progress","state":{"ticks":{"__proto__":{"v":true,"t":1}}}}'))
    log('  random id appears done?', pg.evaluate("isDone('step:a70')"), '| current step:', pg.evaluate("currentStep() && currentStep().id"))
    pg.reload(); pg.wait_for_selector('#main .card'); log('  after reload a70 done?', pg.evaluate("isDone('step:a70')"))
    # future-dated tick t=9e15 cannot be unticked
    pg.evaluate("localStorage.clear()"); pg.evaluate("dbp.then(d=>d.close())"); pg.evaluate("new Promise(r=>{const q=indexedDB.deleteDatabase('ootq-taner');q.onsuccess=r;q.onblocked=r;q.onerror=r})")
    pg.reload(); pg.wait_for_selector('#nowTitle'); parent(pg)
    restore_file(pg, {'kind':'ootq-taner-progress','state':{'ticks':{'step:c01':{'v':True,'t':9e15}}}})
    pg.evaluate("setTick('step:c01', false)"); log('future-dated tick restored then unticked; restore again ->'); restore_file(pg, {'kind':'ootq-taner-progress','state':{'ticks':{'step:c01':{'v':True,'t':9e15}}}})
    pg.reload(); pg.wait_for_selector('#main .card'); log('  c01 after reload:', pg.evaluate("isDone('step:c01')"))
    # photos backup round trip & restore twice
    pg.click('[data-tab=now]')
    with pg.expect_file_chooser() as fc: pg.click('.now [data-act=photo]')
    fc.value.set_files(ROOT+'/tests/sample.jpg'); pg.wait_for_selector('.now .photos img')
    parent(pg)
    with pg.expect_download() as dl: pg.click('[data-act=backupphotos]')
    pp=os.path.join(TMP,'photos.json'); dl.value.save_as(pp); d=json.load(open(pp)); log('photo backup kind', d['kind'], len(d['photos']))
    with pg.expect_file_chooser() as fc: pg.click('[data-act=restore]')
    fc.value.set_files(pp); pg.wait_for_timeout(600); log('restore photos #1 toast', pg.inner_text('.toast'))
    with pg.expect_file_chooser() as fc: pg.click('[data-act=restore]')
    fc.value.set_files(pp); pg.wait_for_timeout(600)
    log('restore photos twice -> count in db', pg.evaluate("idb('photos','readonly',s=>s.count())"))
    log('photos file with bad entry:', restore_file(pg, {'kind':'ootq-taner-photos','photos':[{'id':'x1','stepId':'c01','created':1,'data':'data:image/jpeg;base64,AAAA'},{'id':'x2','stepId':'c01'}]}))
    log('  count now', pg.evaluate("idb('photos','readonly',s=>s.count())"))
    log('photos file with 0 photos:', restore_file(pg, {'kind':'ootq-taner-photos','photos':[]}))
    # progress backup -> restore twice idempotent
    with pg.expect_download() as dl: pg.click('[data-act=backup]')
    bp=os.path.join(TMP,'prog.json'); dl.value.save_as(bp)
    before=ticks(pg); restore_file(pg, open(bp).read(),'p1.json'); restore_file(pg, open(bp).read(),'p2.json'); log('restore twice idempotent', ticks(pg)==before)
    # restore backup made in parent mode while now in kid mode -> mode?
    pg.click('[data-act=kid]'); pg.wait_for_timeout(100)
    log('errors', errs, errs2)
    ctx.close()
    # ---------- IDB unavailable / hanging ----------
    for name, script in [('no indexedDB', "delete window.indexedDB; Object.defineProperty(window,'indexedDB',{value:undefined,configurable:true});"),
                         ('idb open errors', "const o=indexedDB.open.bind(indexedDB); indexedDB.open=function(){const r={}; setTimeout(()=>{r.error=new Error('x'); r.onerror&&r.onerror()},10); return r};"),
                         ('idb open hangs (iOS bug)', "indexedDB.open=function(){return {}};"),
                         ('localStorage throws', "Object.defineProperty(window,'localStorage',{get(){throw new DOMException('denied','SecurityError')}});"),
                         ('quota full', "Storage.prototype.setItem=function(){throw new DOMException('full','QuotaExceededError')}; IDBObjectStore.prototype.put=function(){throw new DOMException('full','QuotaExceededError')};"),
                         ('no speech', "delete window.speechSynthesis; delete window.SpeechSynthesisUtterance;"),
                         ('speech throws', "Object.defineProperty(window,'speechSynthesis',{get(){return {getVoices(){throw new Error('v')},speak(){throw new Error('s')},cancel(){throw new Error('c')}}}});")]:
        ctx=br.new_context(service_workers='block'); ctx.add_init_script(script); pg=ctx.new_page(); e3=[]; pg.on('pageerror', lambda e: e3.append(str(e)))
        pg.goto(URL)
        try:
            pg.wait_for_selector('#nowTitle', timeout=4000); okk=True
        except Exception: okk=False
        res=[name, 'renders' if okk else 'BLANK (never renders)']
        if okk:
            try:
                pg.click('button.did'); pg.wait_for_timeout(200); res.append('did ok:'+pg.inner_text('#nowTitle'))
                tt=pg.locator('.toast'); res.append('toast:'+ (tt.inner_text().split('\n')[0] if tt.count() else ''))
                if pg.locator('[data-act=say]').count(): pg.locator('[data-act=say]').first.click()
                res.append('say buttons:%d'%pg.locator('[data-act=say]').count())
                # photo
                with pg.expect_file_chooser() as fc: pg.click('.now [data-act=photo]')
                fc.value.set_files(ROOT+'/tests/sample.jpg'); pg.wait_for_timeout(800)
                tt=pg.locator('.toast'); res.append('photo toast:'+(tt.inner_text().split('\n')[0] if tt.count() else ''))
                parent(pg); pg.click('[data-act=backupphotos]'); pg.wait_for_timeout(300)
                tt=pg.locator('.toast'); res.append('photobackup toast:'+(tt.inner_text().split('\n')[0] if tt.count() else ''))
                # hint armed speak in kid mode
                pg.click('[data-act=kid]')
            except Exception as ex: res.append('EXC '+str(ex)[:120])
        res.append('errors:'+str(e3[:3])); log(*res)
        ctx.close()
    br.close()
