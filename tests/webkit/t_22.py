from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
ov = lambda d: js(d, 'return document.querySelector(".overlay")?.innerText || ""')
d = tphone()
ok('version 2.2', js(d, 'return APP_VERSION') >= '2.2.0')
js(d, 'go("stickers")'); time.sleep(0.3)
ok('5 game tiles', js(d, 'return document.querySelectorAll(".gamebtn").length') >= 5)
# picker
click(d, '[data-act=gpick][data-g=echo]'); ok('picker opens', 'How hard?' in ov(d) and js(d, 'return document.activeElement.dataset.l') == 'easy')
shot(d, 'pick')
click(d, '[data-act=gstart][data-l=hero]'); time.sleep(0.2)
ok('echo hero 4 notes', js(d, 'return echo.lvl') == 'hero' and js(d, 'return echo.seq.length') == 4 and 'Hero level' in ov(d))
for rnd in range(6):
    js(d, 'stopTones(); echo.busy=false; echo.i=0')
    for c in js(d, 'return echo.seq.slice()'): js(d, f'echoNote("{c}")')
    time.sleep(0.05)
ok('echo hero done + best saved', 'You copied all' in ov(d) and js(d, 'return S.games["echo:hero"].v') == 3 and 'New best' in ov(d))
click(d, '.overlay [data-act=close]'); time.sleep(0.2)
ok('medal on tile', 'Hero' in js(d, 'return document.querySelector("[data-g=echo] .medal")?.innerText || ""'))
# dash hard and hero
solve = '''const d=dash, m=d.m; function path(a,b){ const q=[a], prev={}; const key=p=>p.join(","); const seen=new Set([key(a)]); while(q.length){ const p=q.shift(); if(p[0]===b[0]&&p[1]===b[1]) break; for (const [dir,dr,dc] of [["up",-1,0],["down",1,0],["left",0,-1],["right",0,1]]){ const n=[p[0]+dr,p[1]+dc]; if(m[n[0]][n[1]]==="#"||seen.has(key(n))||(key(n)===key(d.door)&&!(b[0]===d.door[0]&&b[1]===d.door[1]))) continue; seen.add(key(n)); prev[key(n)]=[p,dir]; q.push(n);} } const out=[]; let c=b; while(key(c)!==key(a)){ const [p,dir]=prev[key(c)]; out.unshift(dir); c=p;} return out; } return path(d.pos,d.key).concat(path(d.key,d.door));'''
click(d, '[data-act=gpick][data-g=dash]'); click(d, '[data-act=gstart][data-l=hero]'); time.sleep(0.2)
ok('dash hero big maze + timer', js(d, 'return dash.m.length') == 13 and 'Time' in ov(d))
shot(d, 'dash-hero')
for lvl in range(3):
    for mv in js(d, solve): js(d, f'dashMove("{mv}")')
    ok(f'hero level {lvl+1}', js(d, 'return dash.won'))
    if lvl < 2: click(d, '[data-act=dashnext]'); time.sleep(0.1)
ok('hero time saved', js(d, 'return S.games["dash:hero"].v') >= 1 and 'escaped' in ov(d))
click(d, '.overlay [data-act=close]')
ok('dash timer cleared', js(d, 'return dash') is None)
# boss
click(d, '[data-act=gpick][data-g=boss]'); click(d, '[data-act=gstart][data-l=easy]'); time.sleep(0.2)
ok('boss opens', 'Grumble' in ov(d) and js(d, 'return boss.hp') == 3)
shot(d, 'boss-ready')
click(d, '[data-act=bsword]'); ok('early press no harm', js(d, 'return boss.hearts') == 3 and 'Wait' in ov(d))
js(d, 'bossWindup()'); shot(d, 'boss-windup')
click(d, '[data-act=bsword]'); ok('wrong button in windup hurts', js(d, 'return boss.hearts') == 2)
for i in range(3):
    js(d, 'boss.again=true; bossWindup()'); js(d, 'boss.again=false'); 
    js(d, 'BOSS_CFG.easy.dbl=0'); click(d, '[data-act=bshield]')
    if i == 0: shot(d, 'boss-open')
    ok(f'open after block {i}', js(d, 'return boss.ph') == 'open')
    click(d, '[data-act=bsword]')
ok('boss won', js(d, 'return boss.ph') == 'won' and js(d, 'return S.games["boss:easy"].v') == 2, ov(d)[:100])
shot(d, 'boss-won')
click(d, '.overlay [data-act=close]')
# windup timeout
click(d, '[data-act=gpick][data-g=boss]'); click(d, '[data-act=gstart][data-l=hero]'); js(d, 'bossWindup()'); time.sleep(1.2)
ok('too slow hurts', js(d, 'return boss.hearts') == 2)
js(d, 'boss.hearts=1; bossWindup()'); time.sleep(1.0)
ok('lost', js(d, 'return boss.ph') == 'lost' and 'Try again' in ov(d))
click(d, '.overlay [data-act=close]'); time.sleep(0.5)
ok('boss closed', js(d, 'return boss') is None)
# push
click(d, '[data-act=push]'); time.sleep(0.2)
ok('rooms: 1 open 5 locked', js(d, 'return document.querySelectorAll("[data-act=proom]").length') == 1)
click(d, '[data-act=proom][data-i="0"]')
for mv in ['right', 'right', 'right']: click(d, f'[data-act=pmove][data-d={mv}]')
ok('room 1 solved', js(d, 'return push.won') and js(d, 'return S.games["push:rooms"].v') == 1)
wait(d, '[data-act=pnext]'); click(d, '[data-act=pnext]'); ok('room 2', js(d, 'return push.room') == 1)
click(d, '[data-act=pmove][data-d=up]'); ok('bump', 'Bump' in ov(d))
click(d, '[data-act=pmove][data-d=down]'); click(d, '[data-act=pmove][data-d=right]'); ok('pushed block', js(d, 'return push.boxes.includes("2,3")'))
click(d, '[data-act=pundo]'); ok('undo', js(d, 'return push.boxes.includes("2,2") && push.moves') == 1)
shot(d, 'push')
# solve all rooms with in-page BFS
psolve = '''const P=push; const W=P.walls, G=P.goals; const enc=(p,b)=>p+'|'+b.slice().sort().join(';'); const start=[P.pos.join(','),P.boxes.slice()]; const seen=new Map([[enc(...start),null]]); const q=[start]; const D={up:[-1,0],down:[1,0],left:[0,-1],right:[0,1]}; while(q.length){ const [p,b]=q.shift(); if(b.every(x=>G.has(x))){ const out=[]; let k=enc(p,b); while(seen.get(k)){ const [pk,dir]=seen.get(k); out.unshift(dir); k=pk;} return out;} const [r,c]=p.split(',').map(Number); for(const [dir,[dr,dc]] of Object.entries(D)){ const n1=(r+dr)+','+(c+dc); if(W.has(n1)) continue; let nb=b; if(b.includes(n1)){ const n2=(r+2*dr)+','+(c+2*dc); if(W.has(n2)||b.includes(n2)) continue; nb=b.map(x=>x===n1?n2:x);} const k=enc(n1,nb); if(!seen.has(k)){ seen.set(k,[enc(p,b),dir]); q.push([n1,nb]); } } } return null;'''
for room in range(1, 6):
    js(d, f'pushStart({room})'); mv = js(d, psolve)
    ok(f'room {room+1} solvable', mv is not None)
    for m in mv: js(d, f'pushMove("{m}")')
    ok(f'room {room+1} solved', js(d, 'return push.won'))
ok('all rooms saved', js(d, 'return S.games["push:rooms"].v') == 6)
click(d, '.overlay [data-act=close]')
# saved data survives reload and backup restore is add-only
js(d, 'location.reload()'); time.sleep(2); wait(d, '#nowTitle')
ok('games survive reload', js(d, 'return S.games["push:rooms"].v') == 6 and js(d, 'return S.games["boss:easy"].v') == 2)
ok('merge keeps games', js(d, 'return merge(S, defaultState()).games["echo:hero"].v') == 3)
ok('restore only better', js(d, '''const dst = JSON.parse(JSON.stringify(S)); addFrom(dst, {ticks:{}, counts:{}, settings:{}, games:{"boss:easy":{v:1,t:1}, "boss:hard":{v:3,t:1}, "dash:hero":{v:9999,t:1}, "bad":{v:5,t:1}}}); return dst.games["boss:easy"].v===2 && dst.games["boss:hard"].v===3 && dst.games["dash:hero"].v===S.games["dash:hero"].v && !dst.games.bad'''))
# Ela separate
js(d, 'localStorage.removeItem("ootq-taner:state:ela"); localStorage.setItem("ootq-taner:player","ela"); location.reload()'); time.sleep(2); wait(d, '#nowTitle')
ok('Ela has no scores', not js(d, 'return Object.keys(S.games||{}).length'))
js(d, 'localStorage.setItem("ootq-taner:player","taner")')
ok('no errors', not js(d, 'return __errs'), js(d, 'return __errs'))
d.quit(); summary()
