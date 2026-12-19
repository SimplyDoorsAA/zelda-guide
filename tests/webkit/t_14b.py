from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
txt = lambda d: js(d, 'return document.querySelector("#main").innerText')
d = tphone()
# restore keeps dates
js(d, '''const base=Date.now()-20*864e5; let i=0; for (const s of G.steps){ if(s.optional) continue; S.ticks["step:"+s.id]={v:true,t:base+Math.floor(i/3)*864e5}; if(++i>=30) break; } save()''')
bk = js(d, 'return JSON.stringify({kind:"ootq-taner-progress", state:S})')
js(d, 'S.ticks={}; save()'); js(d, 'restore(new File([arguments[0]],"b.json"))', bk); time.sleep(0.8)
ok('restore keeps old days', js(d, 'return diaryDays().length') >= 9, js(d, 'return diaryDays().length'))
# future times in a backup are clamped
js(d, 'S.ticks={}; save()'); fut = js(d, 'const s=JSON.parse(arguments[0]); for (const k in s.state.ticks) s.state.ticks[k].t = Date.now()+9e9; return JSON.stringify(s)', bk)
js(d, 'restore(new File([arguments[0]],"b.json"))', fut); time.sleep(0.8)
ok('future times clamped', js(d, 'return Object.values(S.ticks).every(v => v.t <= Date.now())'))
# key items + great fairies in the bag
js(d, 'S.ticks={}; for (const x of G.collect.keyItems) S.ticks["item:"+x.id]={v:true,t:Date.now()}; for (const x of G.collect.greatFairies) S.ticks["gf:"+x.id]={v:true,t:Date.now()}; save()')
names = js(d, 'return bagItems().items')
ok('all key items in bag', all(n in names for n in ["Goron Tunic","Zora Tunic","Lenses of Truth","Biggoron's Sword","Giant's Wallet","Bigger Quiver","Magic Meter","Din's Fire","Nayru's Love","Farore's Wind","Double Magic"]), [n for n in ["Goron Tunic","Zora Tunic","Lenses of Truth","Biggoron's Sword","Giant's Wallet","Bigger Quiver","Magic Meter","Din's Fire","Nayru's Love","Farore's Wind","Double Magic"] if n not in names])
ok('great fairies grouped in diary', any('Met 6 Great Fairies' in x['text'] for day in js(d,'return diaryDays()') for x in day['list']))
ok('All Great Fairies sticker in diary', 'All Great Fairies' in js(d, 'return JSON.stringify(diaryDays())'))
# upto -> one line
js(d, 'S.ticks={}; save(); setSetting("mode","parent"); go("settings")'); time.sleep(0.3)
js(d, 'document.querySelector("#chapSel").value="6"'); click(d, '[data-act=upto]'); time.sleep(0.3)
click(d, '[data-act=askyes]'); time.sleep(0.5)
lines = [x for day in js(d,'return diaryDays()') for x in day['list'] if x['kind'] in ('step','jump')]
ok('tick up to here = one line', len(lines) == 1 and 'Caught up' in lines[0]['text'], lines[:3])
# grown-up diary: headings dark, focus kept
js(d, 'go("journey")'); time.sleep(0.3)
js(d, 'const s=document.querySelector("details.gdiary summary"); s.focus(); s.click()'); time.sleep(0.5)
ok('focus stays on diary toggle', js(d, 'return document.activeElement.matches("details.gdiary summary")'))
ok('journey diary uses h3 headings', js(d, 'return document.querySelector("#bag").tagName') == 'H3')
col = js(d, 'return getComputedStyle(document.querySelector("#bag")).color')
ok('journey bag heading is dark ink', col.startswith('rgb(30, 42, 51)'), col)
# more help focus
js(d, 'setSetting("mode","kid"); S.ticks={}; save()')
sid = js(d, 'const s=G.steps.find(s=>!s.optional && !(s.hints&&s.hints.length) && s.detail); return s.id')
js(d, 'const target=arguments[0]; for (const s of G.steps){ if (s.id===target) break; if(!s.optional) S.ticks["step:"+s.id]={v:true,t:Date.now()}; } save(); go("now")', sid); time.sleep(0.3)
js(d, 'document.querySelector(".now [data-act=morehelp]").focus()'); click(d, '.now [data-act=morehelp]')
ok('focus on more help box', js(d, 'return document.activeElement.id') == 'moreHelp')
js(d, 'S.ticks["step:"+arguments[0]]={v:true,t:Date.now()}; save(); go("stickers")', sid); time.sleep(0.4); print("DBG", js(d, 'return document.querySelector("#main").innerText.slice(0,300) + " | overlay=" + !!document.querySelector(".overlay")'))
said = js(d, 'document.querySelector("#diary ~ .diary [data-act=say]").click(); return __said.slice(-1)[0].text')
ok('no "!." in read aloud', '!.' not in said and '..' not in said, said[:120])
ok('treasures one label', js(d, 'return document.querySelector(".treasures").getAttribute("aria-label")').startswith('No treasures') or 'treasures found' in js(d, 'return document.querySelector(".treasures").getAttribute("aria-label")'))
js(d, 'setSetting("night","on"); applyNight()'); ok('html gets night too', js(d, 'return document.documentElement.classList.contains("night")'))
ok('speaker icon uses button color', 'currentcolor' in js(d, 'return document.querySelector("[data-act=say] svg").innerHTML').lower())
ok('no errors', not js(d, 'return __errs'), js(d, 'return __errs'))
d.quit(); summary()
