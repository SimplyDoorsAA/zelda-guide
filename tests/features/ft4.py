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
with sync_playwright() as pw:
  for bname in ('chromium','webkit'):
    br=getattr(pw,bname).launch()
    ctx=br.new_context(viewport={'width':390,'height':844}, service_workers='block', has_touch=True); pg=ctx.new_page(); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_selector('#nowTitle')
    # gate: Enter key
    pg.click('[data-tab=settings]'); q=pg.inner_text('.card p[style*="1.4em"]'); a,b=map(int,re.findall(r'\d+',q)[:2])
    pg.fill('#gateIn', str(a*b)); pg.press('#gateIn','Enter'); pg.wait_for_timeout(150)
    log(bname,'gate Enter submits:', 'Grown-up' in pg.inner_text('#modeTag'))
    pg.fill('#gateIn', ' %d '%(a*b)) if pg.locator('#gateIn').count() else None
    # gate wrong answer then: does question change? (brute force)
    if pg.locator('#gateIn').count():
        q1=pg.inner_text('.card p[style*="1.4em"]'); pg.fill('#gateIn','5'); pg.click('[data-act=gate]'); q2=pg.inner_text('.card p[style*="1.4em"]')
        log(bname,'gate question same after wrong answer:', q1==q2)
        # leaving and coming back
        pg.click('[data-tab=now]'); pg.click('[data-tab=settings]'); log(bname,'gate same after leaving tab:', q1==pg.inner_text('.card p[style*="1.4em"]'))
    parent(pg)
    # parent settings toggles
    pg.locator('[data-set=big]').check(); log(bname,'big text class', pg.evaluate("document.body.classList.contains('big')"))
    pg.locator('[data-set=wake]').check(); pg.wait_for_timeout(100)
    log(bname,'autoRead toggle exists:', pg.locator('[data-set=autoRead]').count())
    # every button on every tab in parent mode: click all, look for errors
    for tb in ['now','journey','map','collect','tips','settings']:
        pg.click(f'[data-tab={tb}]'); pg.wait_for_timeout(50)
    # tick everything to the end
    pg.evaluate("""()=>{for(const x of GUIDE.steps){ if(!x.optional) S.ticks['step:'+x.id]={v:true,t:Date.now()} } save(); render();}""")
    pg.click('[data-tab=now]'); log(bname,'end screen:', pg.inner_text('.now h2'), '|', pg.inner_text('.progtxt'))
    banner=pg.locator('[data-act=backup]').count(); log(bname,'backup nudge on end screen (parent):', banner)
    pg.click('.now [data-act=tab]'); log(bname,'Go collecting -> tab', pg.evaluate('tab'))
    pg.click('[data-tab=map]'); log(bname,'map at end: pin', pg.locator('.pulse').count(), 'NaN', 'NaN' in pg.inner_html('.mapwrap'), 'aria', pg.get_attribute('.mapwrap svg','aria-label'))
    pg.click('[data-tab=journey]'); log(bname,'journey at end opened chapters', pg.evaluate("[...document.querySelectorAll('.chapter')].filter(d=>d.open).length"))
    # kid mode end screen + say
    pg.click('[data-tab=settings]'); pg.click('[data-act=kid]'); log(bname,'kid end:', pg.inner_text('.now h2'))
    # every kid tab
    for tb in ['now','map','collect','settings']: pg.click(f'[data-tab={tb}]')
    pg.click('[data-tab=collect]'); n=pg.locator('[data-act=tick]').count(); log(bname,'kid collect tick buttons', n, 'say buttons', pg.locator('[data-act=say]').count())
    # tap all jump counters
    for i in range(pg.locator('.counter').count()): pg.locator('.counter').nth(i).click()
    # map: tap every area node (kid)
    pg.click('[data-tab=map]'); nodes=pg.locator('.area-node'); cnt=nodes.count(); bad=[]
    for i in range(cnt):
        nd=pg.locator('.area-node').nth(i); aid=nd.get_attribute('data-area')
        try: nd.click(timeout=2000, force=True)
        except Exception as e: bad.append(aid); continue
        if aid not in ' '.join([pg.inner_text('#areaInfo')]) and not pg.inner_text('#areaInfo'): bad.append(aid)
    log(bname,'map nodes', cnt, 'failed taps', bad)
    # dungeon buttons inside area info
    pg.locator('g[data-area=zorasfountain]').click(force=True); log(bname,'fountain dungeon btns', pg.locator('#areaInfo [data-act=area]').all_inner_texts())
    pg.locator('#areaInfo [data-act=area]').first.click(); log(bname,'-> shows', pg.inner_text('#areaInfo h3'))
    # map nodes overlapping? check bbox overlap of dungeon diamonds with labels
    ov=pg.evaluate("""()=>{const n=[...document.querySelectorAll('.area-node')].map(g=>({id:g.dataset.area,r:g.getBoundingClientRect()}));const o=[];for(let i=0;i<n.length;i++)for(let j=i+1;j<n.length;j++){const a=n[i].r,b=n[j].r;const x=Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left)),y=Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));if(x*y>0.3*Math.min(a.width*a.height,b.width*b.height))o.push(n[i].id+'/'+n[j].id)}return o}""")
    log(bname,'overlapping tap targets on map', ov)
    # elementFromPoint at dungeon diamond centres -> which node gets the tap?
    hit=pg.evaluate("""()=>[...document.querySelectorAll('g.area-node')].filter(g=>g.querySelector('rect')).map(g=>{const r=g.querySelector('rect').getBoundingClientRect();const el=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);const gg=el&&el.closest('.area-node');return [g.dataset.area, gg?gg.dataset.area:null, Math.round(r.width)]}).filter(x=>x[0]!==x[1])""")
    log(bname,'dungeon diamonds whose centre is covered by something else', hit)
    sz=pg.evaluate("""()=>{const g=document.querySelector('g[data-area=dodongo] rect').getBoundingClientRect();return [Math.round(g.width),Math.round(g.height)]}""")
    log(bname,'dungeon diamond tap size px on iPhone', sz)
    log(bname,'errors', errs)
    ctx.close()
    # special characters via routed data
    G2=json.loads(json.dumps(G)); s=G2['steps'][0]
    s['kidTitle']='Tom & "Jerry" <b>bold</b> it\'s </script>'; s['kidSay']='Say ${x} `tick` <img src=x onerror="window.__x=1">'; s['hints']=["a'b","c\"d","<i>e</i> & f"]
    G2['areas']['kokiri']['name']='Kokiri <Forest> & "Co"'
    body='window.GUIDE = '+json.dumps(G2)+';'
    ctx=br.new_context(service_workers='block'); pg=ctx.new_page(); e5=[]; pg.on('pageerror', lambda e: e5.append(str(e)))
    pg.route('**/data.js', lambda r: r.fulfill(body=body, content_type='application/javascript'))
    pg.goto(URL); pg.wait_for_selector('#nowTitle')
    log(bname,'special title renders literally:', pg.inner_text('#nowTitle')==s['kidTitle'], '| xss fired:', pg.evaluate('window.__x||0'))
    for i in range(3):
        pg.locator('.now .bulb').nth(i).click()
    pg.locator('.now .bulb').nth(2).click()
    log(bname,'hints literal:', [x.split(':',1)[1].strip() for x in pg.locator('.now .hinttext').all_inner_texts()])
    log(bname,'say data-text decoded:', pg.evaluate("document.querySelector('.now [data-act=say]') && document.querySelector('.now [data-act=say]').dataset.text"))
    parent(pg); pg.click('[data-tab=journey]'); pg.click('[data-tab=map]'); pg.click('[data-tab=collect]')
    log(bname,'special errors', e5)
    ctx.close(); br.close()
