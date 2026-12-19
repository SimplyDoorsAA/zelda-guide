import json, os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'shots')
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
def st(mode,big=False): return {'schema':1,'updated':1,'ticks':{},'counts':{},'settings':{'mode':mode,'voice':'','big':big,'autoRead':False,'wake':False,'t':1},'lastBackup':1,'homeSeen':1,'backupNudge':{}}
with sync_playwright() as pw:
    br=pw.webkit.launch()
    def page(w,h,s):
        c=br.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=UA,service_workers='block')
        c.add_init_script('localStorage.setItem("ootq-taner:state",'+json.dumps(json.dumps(s))+')')
        p=c.new_page(); p.goto('http://127.0.0.1:8772/'); p.wait_for_selector('#main .card'); return p
    p=page(375,667,st('parent'))
    p.click('[data-tab=journey]'); p.wait_for_timeout(200)
    p.locator('.step').nth(1).scroll_into_view_if_needed(); p.evaluate('scrollBy(0,-120)'); p.screenshot(path=OUT+'/x-se-parent-journey-step.png')
    p.locator('.step details summary').first.click(); p.locator('.step details').first.scroll_into_view_if_needed(); p.evaluate('scrollBy(0,-250)'); p.wait_for_timeout(100); p.screenshot(path=OUT+'/x-se-parent-journey-sources.png')
    p.evaluate('scrollTo(0, document.querySelectorAll(".chapter")[1].getBoundingClientRect().top+scrollY-100)'); p.screenshot(path=OUT+'/x-se-parent-journey-closedchapters.png')
    p.click('[data-tab=tips]'); p.wait_for_timeout(200); p.screenshot(path=OUT+'/x-se-parent-tips-top.png')
    p.evaluate('document.querySelectorAll("h2.sec")[1].scrollIntoView()'); p.screenshot(path=OUT+'/x-se-parent-tips-boss.png')
    p.evaluate('document.querySelectorAll("h2.sec")[2].scrollIntoView()'); p.screenshot(path=OUT+'/x-se-parent-tips-changes.png')
    p.click('[data-tab=collect]'); p.wait_for_timeout(200)
    for i in ['c-hp','c-sk','c-song','c-gf']:
        p.evaluate(f'document.getElementById("{i}").scrollIntoView()'); p.screenshot(path=OUT+f'/x-se-parent-collect-{i}.png')
    p.click('[data-tab=settings]'); p.wait_for_timeout(200); p.screenshot(path=OUT+'/x-se-parent-settings-full.png', full_page=True)
    p.click('[data-tab=map]'); p.wait_for_timeout(300); p.evaluate('document.getElementById("areaInfo").scrollIntoView()'); p.screenshot(path=OUT+'/x-se-parent-map-areainfo.png')
    p.evaluate('document.querySelector(".legend").scrollIntoView()'); p.evaluate('scrollBy(0,-80)'); p.screenshot(path=OUT+'/x-se-parent-map-legend.png')
    k=page(375,667,st('kid'))
    k.click('[data-tab=collect]'); k.wait_for_timeout(200)
    for i in ['c-hp','c-sk','c-song','c-hc']:
        k.evaluate(f'document.getElementById("{i}").scrollIntoView()'); k.screenshot(path=OUT+f'/x-se-kid-collect-{i}.png')
    k.click('[data-tab=map]'); k.wait_for_timeout(300); k.evaluate('document.getElementById("areaInfo").scrollIntoView()'); k.screenshot(path=OUT+'/x-se-kid-map-areainfo.png')
    # whole map at full res for label review
    m=page(1180,820,st('kid')); m.click('[data-tab=map]'); m.wait_for_timeout(300); m.locator('.mapwrap svg').screenshot(path=OUT+'/x-map-whole.png')
    br.close()
