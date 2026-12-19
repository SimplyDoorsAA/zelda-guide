from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
ov = lambda d: js(d, 'return document.querySelector(".overlay")?.innerText || ""')
d = tphone()
ok('version 2.1', js(d, 'return APP_VERSION') == '2.1.0')
js(d, 'go("stickers")'); time.sleep(0.3)
ok('hero card', 'Make your very own adventurer' in js(d, 'return document.querySelector("#main").innerText'))
ok('menu has Games', js(d, 'return [...document.querySelectorAll(".stuffmenu .btn")].map(b=>b.dataset.to).join()') == 'stickers-top,bag,games,diary')
click(d, '[data-act=heromake]'); ok('hero maker opens', 'Make my hero' in ov(d))
click(d, '[data-act=heropick][data-k=hat][data-i="3"]'); click(d, '[data-act=heropick][data-k=outfit][data-i="4"]')
ok('focus kept on pick', js(d, 'return document.activeElement.dataset.k') == 'outfit')
ok('preview updates', 'Helmet' in js(d, 'return document.querySelector(".heroprev").getAttribute("aria-label")'))
shot(d, 'hero-maker')
click(d, '[data-act=herorandom]'); click(d, '[data-act=heropick][data-k=hat][data-i="2"]')
click(d, '[data-act=herosave]'); time.sleep(0.2)
ok('hero saved', js(d, 'return S.settings.hero.hat') == 2 and 'Bandana' in js(d, 'return document.querySelector(".herocard").innerText'))
click(d, '[data-act=heromake]'); click(d, '[data-act=heropick][data-k=hat][data-i="0"]'); click(d, '.overlay [data-act=close]')
ok('cancel keeps hero', js(d, 'return S.settings.hero.hat') == 2)
shot(d, 'hero-card')
# echo game
click(d, '.stuffmenu [data-to=games]'); time.sleep(0.5)
ok('games section', js(d, 'return document.querySelectorAll(".gamebtn").length') == 3)
click(d, '[data-act=echo]'); time.sleep(0.3)
ok('echo opens', 'Ocarina echo' in ov(d) and 'Tune 1 of 6' in ov(d))
for rnd in range(6):
    seq = js(d, 'return echo.seq.slice()')
    if rnd == 1:
        wrong = [c for c in 'ADRLU' if c != seq[0]][0]
        js(d, f'document.querySelector("[data-act=enote][data-n=\\"{wrong}\\"]").click()'); time.sleep(0.1)
        ok('echo wrong resets', js(d, 'return echo.i') == 0 and js(d, 'return echo.miss') == 1)
    for c in seq: js(d, f'document.querySelector("[data-act=enote][data-n=\\"{c}\\"]").click()')
    time.sleep(0.15)
    if rnd == 0: ok('round 2 is longer', js(d, 'return echo.seq.length') == 3 and js(d, 'return echo.round') == 2)
ok('echo done 3 stars', 'You copied all 6 tunes' in ov(d) and js(d, 'return document.querySelector(".overlay .stars").getAttribute("aria-label")') == '3 of 3 stars', ov(d)[:150])
shot(d, 'echo-done'); click(d, '.overlay [data-act=close]')
ok('closing clears echo', js(d, 'return echo') is None)
# dash
click(d, '[data-act=dash]'); time.sleep(0.2)
ok('dash opens', 'Dungeon dash' in ov(d) and js(d, 'return !!document.querySelector(".dashmap")'))
click(d, '[data-act=move][data-d=up]'); ok('wall bump', 'Bump' in ov(d) and js(d, 'return document.activeElement.dataset.d') == 'up')
# solve all levels with BFS in page
solve = '''const d=dash, m=d.m; function path(a,b){ const q=[a], prev={}; const key=p=>p.join(","); const seen=new Set([key(a)]); while(q.length){ const p=q.shift(); if(p[0]===b[0]&&p[1]===b[1]) break; for (const [dir,dr,dc] of [["up",-1,0],["down",1,0],["left",0,-1],["right",0,1]]){ const n=[p[0]+dr,p[1]+dc]; if(m[n[0]][n[1]]==="#"||seen.has(key(n))) continue; seen.add(key(n)); prev[key(n)]=[p,dir]; q.push(n);} } const out=[]; let c=b; while(key(c)!==key(a)){ const [p,dir]=prev[key(c)]; out.unshift(dir); c=p;} return out; } return path(d.pos,d.key).concat(path(d.key,d.door));'''
for lvl in range(3):
    moves = js(d, solve)
    for mv in moves: js(d, f'dashMove("{mv}")')
    ok(f'level {lvl+1} solved', js(d, 'return dash.won'))
    if lvl < 2: click(d, '[data-act=dashnext]'); time.sleep(0.1)
ok('final message', 'beat every maze' in ov(d))
shot(d, 'dash-done')
click(d, '[data-act=dash]'); js(d, 'dash.pos = dash.door.slice(); dash.pos[1]--; '); 
js(d, 'dash.m[dash.pos[0]][dash.pos[1]]'); 
js(d, 'dash.pos = [dash.door[0], dash.door[1]-1]'); 
if js(d, 'return dash.m[dash.door[0]][dash.door[1]-1]') != '#':
    js(d, 'dashMove("right")'); ok('locked door without key', 'locked' in ov(d))
shot(d, 'dash')
click(d, '.overlay [data-act=close]')
# Ela doesn't inherit hero
js(d, 'localStorage.removeItem("ootq-taner:state:ela"); localStorage.setItem("ootq-taner:player","ela"); location.reload()'); time.sleep(2); wait(d, '#nowTitle')
ok('Ela has no hero yet', not js(d, 'return heroMade()'))
js(d, 'localStorage.setItem("ootq-taner:player","taner")')
ok('no errors', not js(d, 'return __errs'), js(d, 'return __errs')); ok('no sideways scroll', not js(d, 'return document.documentElement.scrollWidth > innerWidth'))
d.quit(); summary()
