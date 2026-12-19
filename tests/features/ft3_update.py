import json, os, re, sys, time, shutil, subprocess, tempfile
from playwright.sync_api import sync_playwright
SRC='/home/claude/zelda-guide'
D=tempfile.mkdtemp()+'/app'; shutil.copytree(SRC, D, ignore=shutil.ignore_patterns('tests'))
PORT=8772; URL=f'http://localhost:{PORT}/'
srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1'],cwd=D,stdout=open('/tmp/srv3.log','w'),stderr=subprocess.STDOUT); time.sleep(1)
def log(*a): print(*a, flush=True)
def loadG(p):
    t=open(p).read(); return json.loads(t[t.index('=')+1:].rstrip().rstrip(';'))
def writeG(p,G): open(p,'w').write('window.GUIDE = '+json.dumps(G,indent=1)+';\n')
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(); ctx=br.new_context(); pg=ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_selector('#nowTitle'); pg.evaluate("navigator.serviceWorker.ready"); pg.wait_for_timeout(1000)
    pg.reload(); pg.wait_for_selector('#nowTitle'); log('controlled', pg.evaluate("!!navigator.serviceWorker.controller"))
    for _ in range(4): pg.click('button.did'); pg.wait_for_timeout(150)
    with pg.expect_file_chooser() as fc: pg.click('.now [data-act=photo]')
    fc.value.set_files(SRC+'/tests/sample.jpg'); pg.wait_for_selector('.now .photos img')
    before=pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks"); cur0=pg.inner_text('#nowTitle')
    log('before: ticks', len(before), 'current', cur0)
    time.sleep(1.2)
    # --- publish new version: add a step BEFORE current, remove c03 (already ticked), bump VERSION
    G=loadG(D+'/data.js'); i=next(i for i,s in enumerate(G['steps']) if s['id']=='c02')
    new=dict(G['steps'][i]); new.update(id='c02b', kidTitle='NEW STEP inserted earlier', optional=False); G['steps'].insert(i+1,new)
    G['steps']=[s for s in G['steps'] if s['id']!='c03']; G['contentVersion']=2; writeG(D+'/data.js',G)
    sw=open(D+'/sw.js').read().replace("ootq-taner-v1","ootq-taner-v2"); open(D+'/sw.js','w').write(sw)
    # --- also test: data.js changed but VERSION not bumped (separate check later)
    pg.evaluate("swReg.update()"); pg.wait_for_timeout(2500)
    log('caches', pg.evaluate('caches.keys()')); log('reg state', pg.evaluate("({w:!!swReg.waiting, i:!!swReg.installing, a:swReg.active&&swReg.active.state, ur:updateReady, same: swReg===null})"))
    log('banner shown without reload:', pg.locator('[data-act=update]').count()>0)
    # still old content before update?
    log('old guide still showing:', pg.evaluate("GUIDE.contentVersion"))
    pg.click('[data-act=update]'); pg.wait_for_timeout(2500); pg.wait_for_selector('#nowTitle')
    log('after update contentVersion', pg.evaluate("GUIDE.contentVersion"), 'banner gone', pg.locator('[data-act=update]').count()==0)
    after=pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks")
    log('all old ticks kept', all(k in after and after[k]['v']==v['v'] for k,v in before.items()))
    log('current after update:', pg.inner_text('#nowTitle'), '(was', cur0, ')')
    log('photos after update', pg.evaluate("idb('photos','readonly',s=>s.count())"))
    log('caches', pg.evaluate("caches.keys()"))
    # offline after update
    ctx.set_offline(True); pg.reload(); pg.wait_for_selector('#nowTitle', timeout=8000); log('offline after update ok, cv', pg.evaluate("GUIDE.contentVersion"))
    # deep link offline with query string / other path
    try:
        pg.goto(URL+'index.html?x=1'); pg.wait_for_selector('#nowTitle', timeout=5000); log('offline ?query ok')
    except Exception as e: log('offline ?query FAIL', str(e)[:80])
    try:
        pg.goto(URL+'#settings'); pg.wait_for_selector('#nowTitle', timeout=5000); log('offline hash ok')
    except Exception as e: log('offline hash FAIL', str(e)[:80])
    ctx.set_offline(False)
    # --- data-only change without VERSION bump
    time.sleep(1.2); G=loadG(D+'/data.js'); G['contentVersion']=3; writeG(D+'/data.js',G)
    pg.goto(URL); pg.wait_for_selector('#nowTitle'); pg.evaluate("swReg.update()"); pg.wait_for_timeout(2000); pg.reload(); pg.wait_for_selector('#nowTitle')
    log('data.js changed w/o VERSION bump -> contentVersion seen:', pg.evaluate("GUIDE.contentVersion"), 'banner', pg.locator('[data-act=update]').count())
    # --- second tab open during update
    time.sleep(1.2); sw=open(D+'/sw.js').read().replace("ootq-taner-v2","ootq-taner-v3"); open(D+'/sw.js','w').write(sw)
    p2=ctx.new_page(); p2.goto(URL); p2.wait_for_selector('#nowTitle')
    pg.evaluate("swReg.update()"); pg.wait_for_timeout(2500)
    log('banner tab1', pg.locator('[data-act=update]').count(), 'tab2', p2.locator('[data-act=update]').count())
    pg.click('[data-act=update]'); pg.wait_for_timeout(2500)
    log('tab2 after tab1 updated: cv', p2.evaluate("GUIDE.contentVersion"), 'banner still', p2.locator('[data-act=update]').count())
    try:
        p2.click('[data-act=update]', timeout=2000); p2.wait_for_timeout(1500); log('tab2 update click -> reloaded', p2.evaluate("GUIDE.contentVersion"))
    except Exception as e: log('tab2 click fail', str(e)[:80])
    log('errors', errs); br.close()
finally:
    srv.terminate()
