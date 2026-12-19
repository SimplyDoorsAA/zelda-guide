import json, os, re, sys, time
from playwright.sync_api import sync_playwright
URL='http://localhost:8771/'
ROOT='/home/claude/zelda-guide'
t=open(ROOT+'/data.js').read(); G=json.loads(t[t.index('=')+1:].rstrip().rstrip(';'))
MAIN=[s for s in G['steps'] if not s.get('optional')]
def log(*a): print(*a, flush=True)
def parent(pg):
    pg.click('[data-tab=settings]')
    if 'Kid mode' in pg.inner_text('#modeTag'):
        q = pg.inner_text('.card p[style*="1.4em"]'); a, b = map(int, re.findall(r'\d+', q)[:2])
        pg.fill('#gateIn', str(a*b)); pg.click('[data-act=gate]')
def tick_until(pg, stepid):
    pg.evaluate("""id=>{const s=JSON.parse(localStorage.getItem('ootq-taner:state'));for(const x of GUIDE.steps){if(x.id===id)break;if(!x.optional)s.ticks['step:'+x.id]={v:true,t:Date.now()}}s.updated=Date.now();localStorage.setItem('ootq-taner:state',JSON.stringify(s));}""", stepid)
    pg.evaluate("dbp.then(d=>d.close())")
    pg.evaluate("new Promise(r=>{const q=indexedDB.deleteDatabase('ootq-taner');q.onsuccess=r;q.onblocked=r;q.onerror=r})")
    pg.reload(); pg.wait_for_selector('#main .card')
with sync_playwright() as pw:
    br=pw.chromium.launch()
    ctx=br.new_context(viewport={'width':390,'height':844}, service_workers='block', has_touch=True)
    pg=ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_selector('#nowTitle')
    # 1. map pin in a dungeon
    tick_until(pg,'c06')  # c05.. Deku Tree chapter
    log('cur title', pg.inner_text('#nowTitle'))
    pg.click('[data-tab=map]'); pg.wait_for_selector('.mapwrap svg')
    html=pg.inner_html('.mapwrap')
    log('NaN in map svg (dungeon step):', 'NaN' in html, 'pulse' in html)
    log('pin attrs', pg.evaluate("(()=>{const p=document.querySelector('.pulse');return p&&[p.getAttribute('cx'),p.getAttribute('cy')]})()"))
    # area info on map for dungeon
    log('areaInfo', pg.inner_text('#areaInfo')[:120].replace('\n',' | '))
    # dungeon tap
    pg.locator('[data-area=dodongo]').click(); log('dodongo info', pg.inner_text('#areaInfo')[:80].replace('\n',' | '))
    # castle area tap: two castle spider rows?
    pg.locator('g[data-area=castle]').click(); log('castle info', pg.inner_text('#areaInfo').replace('\n',' | ')[:300])
    # 2. castle spiders duplicate
    pg.click('[data-tab=collect]')
    # 3. fast double taps on I did it
    pg.click('[data-tab=now]'); pg.wait_for_timeout(300); t0=pg.inner_text('#nowTitle')
    pg.evaluate("()=>{const b=document.querySelector('button.did'); b.click(); b.click();}")
    pg.wait_for_timeout(200); log('double click (same element) ->', t0, '=>', pg.inner_text('#nowTitle'))
    t1=pg.inner_text('#nowTitle')
    pg.dblclick('button.did'); pg.wait_for_timeout(200); t2=pg.inner_text('#nowTitle')
    idx=lambda title: next(i for i,s in enumerate(MAIN) if s['kidTitle']==title)
    log('real dblclick advanced by', idx(t2)-idx(t1))
    pg.tap('button.did'); pg.tap('button.did'); pg.wait_for_timeout(200); t3=pg.inner_text('#nowTitle'); log('two taps advanced by', idx(t3)-idx(t2))
    # undo after double: toast undo only for last
    # 4. hints: Now vs Journey shared state
    hs=next(s for s in MAIN if s.get('hints') and idx(s['kidTitle'])>idx(t3))
    tick_until(pg, hs['id'])
    pg.locator('.now .bulb').nth(0).click()
    parent(pg); pg.click('[data-tab=journey]'); pg.wait_for_selector('.chapter')
    n=pg.locator('.step.cur .hinttext').count(); log('journey shows hint opened on Now:', n)
    # journey: hint on non-current step
    other=next(s for s in MAIN if s.get('hints') and s['id']!=hs['id'])
    log('journey hints for future steps are rendered too (bulbs total):', pg.locator('.step .bulb').count())
    # answerArmed cross: arm on step A then click hint on step B
    # journey chapter counts
    cnts=pg.locator('.chapter > summary .cnt').all_inner_texts(); names=[x.split('\n')[0] for x in pg.locator('.chapter > summary').all_inner_texts()]
    log('chapters', list(zip(names,cnts)))
    # tick in journey: open details closes after re-render?
    pg.locator('.chapter').nth(1).locator('> summary').click()  # toggle first
    opened_before=pg.evaluate("[...document.querySelectorAll('.chapter')].map(d=>d.open)")
    pg.locator('.chapter').nth(1).locator('.tick').first.click(); pg.wait_for_timeout(100)
    opened_after=pg.evaluate("[...document.querySelectorAll('.chapter')].map(d=>d.open)")
    log('open state before/after tick', opened_before[:3], opened_after[:3])
    # 5. where are we picker: pick Kokiri Forest (index 0)
    pg.evaluate("dbp.then(d=>d.close())"); pg.evaluate("localStorage.clear()"); pg.evaluate("new Promise(r=>{const q=indexedDB.deleteDatabase('ootq-taner');q.onsuccess=r;q.onblocked=r;q.onerror=r})")
    pg.reload(); pg.wait_for_selector('#nowTitle'); parent(pg)
    pg.select_option('#chapSel','0'); pg.once('dialog', lambda d:d.accept()); pg.click('[data-act=upto]'); pg.wait_for_timeout(200)
    st=pg.evaluate("JSON.parse(localStorage.getItem('ootq-taner:state')).ticks"); log('upto Kokiri ticked', sorted(st))
    pg.click('[data-tab=now]'); log('now after upto kokiri:', pg.inner_text('#nowTitle'))
    log('errors', errs)
    br.close()
