from playwright.sync_api import sync_playwright
URL='http://localhost:8771/'
def log(*a): print(*a, flush=True)
with sync_playwright() as pw:
    br=pw.chromium.launch()
    # castle "+" lowers the count
    ctx=br.new_context(service_workers='block'); pg=ctx.new_page(); pg.goto(URL); pg.wait_for_selector('#nowTitle')
    pg.click('[data-tab=collect]')
    dup=pg.evaluate("(()=>{const ids=[...document.querySelectorAll('[data-act=cnt][data-d=\"1\"]')].map(b=>b.dataset.id);return ids.filter((x,i)=>ids.indexOf(x)!==i)})()")
    log('duplicate spider counter ids', dup)
    ctx.close()
    # quota: is the warning visible?
    ctx=br.new_context(service_workers='block'); ctx.add_init_script("Storage.prototype.setItem=function(){throw new DOMException('full','QuotaExceededError')};")
    pg=ctx.new_page(); toasts=[]
    pg.expose_function('rec', lambda t: toasts.append(t))
    pg.add_init_script("new MutationObserver(m=>{for(const r of m)for(const n of r.addedNodes)if(n.className==='toast')window.rec(n.innerText)}).observe(document.documentElement,{childList:true,subtree:true})")
    pg.goto(URL); pg.wait_for_selector('#nowTitle'); pg.wait_for_timeout(300)
    log('toasts on load (quota full):', toasts)
    toasts.clear(); pg.click('button.did'); pg.wait_for_timeout(300); log('toasts after did:', toasts, '| visible now:', pg.inner_text('.toast').split('\n')[0])
    ctx.close()
    # Journey: open a chapter, tick an extra in it -> stays open?
    import re
    ctx=br.new_context(service_workers='block'); pg=ctx.new_page(); pg.goto(URL); pg.wait_for_selector('#nowTitle')
    pg.click('[data-tab=settings]'); q=pg.inner_text('.card p[style*="1.4em"]'); a,b=map(int,re.findall(r'\d+',q)[:2]); pg.fill('#gateIn',str(a*b)); pg.click('[data-act=gate]')
    pg.click('[data-tab=journey]'); ch=pg.locator('details.chapter').nth(3); ch.locator('> summary').click()
    pg.evaluate("window.scrollTo(0, document.querySelectorAll('details.chapter')[3].offsetTop)"); y0=pg.evaluate('scrollY')
    ch.locator('.tick').first.click(); pg.wait_for_timeout(100)
    log('Lon Lon chapter still open after ticking inside it:', pg.evaluate("document.querySelectorAll('details.chapter')[3].open"), 'scrollY', y0, '->', pg.evaluate('scrollY'))
    # Journey hint arm on step A then Now
    ctx.close(); br.close()
