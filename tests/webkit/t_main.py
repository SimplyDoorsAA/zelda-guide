from common import *
import common
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); time.sleep(0.3); return d
G = json.loads(open('/home/user/zelda-guide/data.js').read().split('=',1)[1].strip().rstrip(';'))
main = [s for s in G['steps'] if not s.get('optional')]
d = tphone()
# voice choice
v = js(d, 'return pickVoice().name'); ok('auto voice = Ava Enhanced', v == 'Ava (Enhanced)', v)
# did / undo
click(d, '#main button.did'); time.sleep(0.3)
ok('did advances', js(d,'return document.querySelector("#nowTitle").textContent') == main[1]['kidTitle'])
ok('undo toast is before main in page order', js(d,'return !!document.querySelector(".toast") && document.querySelector(".toast").nextElementSibling === document.querySelector("#main")'))
time.sleep(0.8); click(d, '.toast [data-act=undo]')
ok('undo', js(d,'return document.querySelector("#nowTitle").textContent') == main[0]['kidTitle'])
# read-along highlight
click(d, '[data-act=say][data-hl]'); js(d, '__boundary(0)'); ok('first word lit', js(d,'return document.querySelector("#nowTitle .w.hl")?.textContent') == main[0]['kidTitle'].split()[0])
t = js(d, 'return __lastU.text'); idx = t.index(main[0]['kidSay'].split()[1])
js(d, '__boundary(arguments[0])', idx); ok('later word lit', js(d,'return document.querySelector(".say .w.hl")?.textContent') == main[0]['kidSay'].split()[1], js(d,'return document.querySelector(".w.hl")?.textContent'))
js(d, '__end()'); ok('highlight cleared at end', js(d,'return document.querySelectorAll(".w.hl").length') == 0)
# finish chapter 1 -> sticker
ch1 = [s for s in main if s['chapter'] == main[0]['chapter']]
for i in range(len(ch1)):
    click(d, '#main button.did')
    if i < len(ch1) - 1: time.sleep(0.9)
ok('celebration shows', wait(d, '.overlay.celebrate', 3))
js(d, 'closeModal(); celebrate(["ch1"])'); click(d, '[data-act=yay]'); ok('yay ignored in first second', wait(d, '.overlay.celebrate', 0.2))
ok('sticker read aloud', 'sticker' in js(d, 'return JSON.stringify(__said)'), js(d, 'return JSON.stringify(__said.slice(-3))'))
shot(d, 'celebrate')
time.sleep(1.1); click(d, '[data-act=yay]'); time.sleep(0.3)
ok('yay closes', not js(d, 'return !!document.querySelector(".overlay")'))
ok('undo toast after yay', js(d, 'return !!document.querySelector(".toast [data-act=undo]")'))
click(d, '[data-tab=stickers]'); ok('stickers 1 earned', js(d, 'return document.querySelectorAll(".sticker.got").length') == 1); shot(d, 'stickers1')
# Grown-up gate & journey search
click(d, '[data-tab=settings]'); a, b = js(d, 'return [parentGate.a, parentGate.b]')
js(d, 'document.querySelector("#gateIn").value=arguments[0]', str(a*b)); click(d, '[data-act=gate]')
ok('grown-up mode', 'Grown-up' in js(d, 'return document.querySelector("#modeTag").textContent'))
ok('focus on heading after gate', js(d, 'return document.activeElement.tagName') == 'H2', js(d,'return document.activeElement.outerHTML.slice(0,80)'))
click(d, '[data-tab=journey]')
js(d, 'const i=document.querySelector("#jsearch"); i.value="boomerang"; i.dispatchEvent(new Event("input"))')
cnt = js(d, 'return document.querySelector("#jcount").textContent'); vis = js(d, 'return [...document.querySelectorAll(".step")].filter(e=>!e.classList.contains("hide")).length')
exp = sum(1 for s in G['steps'] if 'boomerang' in json.dumps(s).lower())
ok('search finds boomerang steps', vis > 0 and str(vis) in cnt, (cnt, vis, exp)); shot(d, 'search')
# tick in search keeps filter
js(d, '[...document.querySelectorAll(".step:not(.hide) .tick")][0].click()'); time.sleep(0.3)
ok('filter kept after tick', js(d, 'return [...document.querySelectorAll(".step")].filter(e=>!e.classList.contains("hide")).length') == vis)
js(d, '[...document.querySelectorAll(".step:not(.hide) .tick")][0].click()'); time.sleep(0.3)
click(d, '[data-act=jclear]'); ok('clear search', js(d, 'return document.querySelectorAll(".step.hide").length') == 0)
# timer
click(d, '[data-tab=settings]'); click(d, '[data-act=timer][data-m="15"]')
ok('timer chip shows', js(d, 'return document.querySelector("#timerChip").textContent') == '15 min')
js(d, 'const t=timerGet(); t.end=Date.now()+4*60000; t.warned=false; timerPut(t); checkTimer()')
ok('5 min warning', 'Five minutes' in js(d, 'return document.querySelector(".toast")?.textContent || ""'))
js(d, 'const t=timerGet(); t.end=Date.now()-1000; timerPut(t); checkTimer()')
ok('time up overlay', 'take a break' in js(d, 'return document.querySelector(".overlay")?.textContent || ""')); shot(d, 'timeup')
click(d, '[data-act=timerok]'); ok('timer gone', not js(d, 'return !!timerGet()') and js(d, 'return document.querySelector("#timerChip").classList.contains("hide")'))
js(d, 'timerPut({end: Date.now() - 30*60000}); checkTimer()'); ok('stale timer dropped quietly', not js(d, 'return !!timerGet() || !!document.querySelector(".overlay")'))
# restore after reset
n0 = js(d, 'return Object.values(S.ticks).filter(v=>v.v).length')
backup = js(d, 'return JSON.stringify({kind:"ootq-taner-progress", state: S})')
js(d, 'S.counts["skull:kokiri"]={v:2,t:Date.now()}; save()'); backup = js(d, 'return JSON.stringify({kind:"ootq-taner-progress", state: S})')
js(d, 'const t=Date.now(); for (const k of Object.keys(S.ticks)) S.ticks[k]={v:false,t}; for (const k of Object.keys(S.counts)) S.counts[k]={v:0,t}; save(); render()')
js(d, 'restore(new File([arguments[0]], "b.json"))', backup); time.sleep(0.8)
n1 = js(d, 'return Object.values(S.ticks).filter(v=>v.v).length')
ok('restore after start-over brings ticks back', n1 == n0 and n0 > 0, (n0, n1))
ok('restore brings counts back', js(d, 'return getCount("skull:kokiri")') == 2)
# clock set back: future stamps kept
js(d, 'const s=JSON.parse(localStorage.getItem("ootq-taner:state")); for (const k in s.ticks) s.ticks[k].t = Date.now()+10*864e5; s.updated=Date.now()+10*864e5; localStorage.setItem("ootq-taner:state", JSON.stringify(s)); indexedDB.deleteDatabase("ootq-taner")')
js(d,'location.reload()'); time.sleep(2); wait(d, '#nowTitle')
n2 = js(d, 'return Object.values(S.ticks).filter(v=>v.v).length'); ok('clock-back keeps ticks', n2 == n1, (n1, n2))
ok('clock-back stamps repaired', js(d, 'return Object.values(S.ticks).every(v=>v.t<=Date.now())'), js(d, 'return [Date.now(), JSON.stringify(Object.entries(S.ticks).filter(([k,v])=>v.t>Date.now())).slice(0,300), JSON.stringify(S.settings)]'))
js(d, 'document.querySelector("[data-tab=now]").click()'); time.sleep(0.3)
cur = js(d, 'return document.querySelector("#nowTitle").textContent')
click(d, '#main button.did'); time.sleep(0.3); click(d, '.toast [data-act=undo]') if False else None
ok('new tap still works after clock repair', js(d, 'return document.querySelector("#nowTitle").textContent') != cur)
ok('pre-1.1 safety copy exists', js(d, 'return !!localStorage.getItem("ootq-taner:state:pre-1.1")'))
ok('no JS errors', not js(d, 'return __errs'), js(d, 'return __errs'))
d.quit()
# fixture v1
d = tphone()
fx = open('/home/user/zelda-guide/tests/fixture_v1.json').read()
js(d, 'localStorage.clear(); indexedDB.deleteDatabase("ootq-taner"); localStorage.setItem("ootq-taner:state", arguments[0])', fx if fx.strip().startswith('{"schema') or '"ticks"' in fx[:300] else json.dumps(json.loads(fx).get('state', json.loads(fx))))
js(d,'location.reload()'); time.sleep(2); wait(d, '#nowTitle')
F = json.loads(fx); F = F.get('state', F)
want = [k for k, v in F['ticks'].items() if v.get('v')]
ok('fixture ticks all kept', js(d, 'return arguments[0].every(k => S.ticks[k] && S.ticks[k].v)', want), len(want))
ok('fixture extra field kept', all(js(d, 'return arguments[0] in S', k) for k in F if k not in ('ticks','counts','settings')) )
d.quit(); summary()
