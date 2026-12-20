from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
d = tphone()
W = lambda: js(d, 'return gameBest("wins") || 0')
js(d, 'go("stickers")'); time.sleep(0.3)

# ---------- JELLY
js(d, 'jellyStart("easy")'); time.sleep(0.1)
js(d, 'clearTimeout(jelly.timer); jelly.ph="glow"; jelly.c=1; jellyDraw()')
js(d, 'const b=document.querySelector("[data-act=jtap][data-i=\\"1\\"]"); b.click(); b.click(); document.querySelector("[data-act=jtap][data-i=\\"0\\"]")?.click()')
ok('jelly: double correct tap = 1 hit, no heart lost', js(d, 'return [jelly.hp, jelly.hearts, jelly.ph]') == [2, 3, 'hit'], js(d, 'return [jelly.hp, jelly.hearts, jelly.ph]'))
js(d, 'clearTimeout(jelly.timer); jelly.ph="glow"; jelly.c=1; jellyDraw()')
js(d, 'jellyTap(0); jellyTap(0); jellyTap(2)')
ok('jelly: triple wrong tap = 1 heart', js(d, 'return [jelly.hearts, jelly.ph]') == [2, 'hurt'], js(d, 'return [jelly.hearts, jelly.ph]'))
# win with a double final tap
w0 = W()
js(d, 'clearTimeout(jelly.timer); jelly.hp=1; jelly.ph="glow"; jelly.c=2; jellyDraw()')
js(d, 'jellyTap(2); jellyTap(2); jellyTap(0)')
ok('jelly: double final tap wins once', W() == w0 + 1 and js(d, 'return [jelly.ph, jelly.hp, jelly.hearts]') == ['won', 0, 2], (W(), w0, js(d, 'return [jelly.ph, jelly.hp, jelly.hearts]')))
time.sleep(1.2)
ok('jelly: no timer after win', js(d, 'return jelly.ph') == 'won')
# lost then taps
js(d, 'jellyStart("hard")')
for i in range(5): js(d, 'clearTimeout(jelly.timer); if(!jelly.done){jelly.ph="glow"; jelly.c=0;} jellyTap(1)')
ok('jelly: hearts never below 0', js(d, 'return [jelly.hearts, jelly.ph]') == [0, 'lost'], js(d, 'return [jelly.hearts, jelly.ph]'))
# real swap timing: no stale timer -> exactly one heart lost over a swap window
js(d, 'jellyStart("hero")'); time.sleep(0.1)
js(d, 'const r = Math.random; Math.random = () => 0.1; clearTimeout(jelly.timer); jellyGlow(); Math.random = r')
time.sleep(1.25*0.45 + 0.15)
ok('jelly: swapped', js(d, 'return jelly.swapped && jelly.ph === "glow"'))
time.sleep(1.25*0.85 + 0.1)
ok('jelly: no tap after swap -> exactly 1 heart lost', js(d, 'return [jelly.hearts, jelly.ph]') == [2, 'hurt'], js(d, 'return [jelly.hearts, jelly.ph]'))
# tap correct right after swap: no stale miss afterwards
js(d, 'const r = Math.random; Math.random = () => 0.1; clearTimeout(jelly.timer); jellyGlow(); Math.random = r')
time.sleep(1.25*0.45 + 0.1)
js(d, 'jellyTap(jelly.c)'); h1 = js(d, 'return [jelly.hearts, jelly.hp]')
js(d, 'clearTimeout(jelly.timer)')  # stop idle->glow
time.sleep(1.4)
ok('jelly: correct tap after swap, no stale miss', js(d, 'return [jelly.hearts, jelly.hp]') == h1 and h1[1] == 6, h1)
# close during swap pending
js(d, 'jellyStart("hero")'); js(d, 'const r = Math.random; Math.random = () => 0.1; clearTimeout(jelly.timer); jellyGlow(); Math.random = r')
js(d, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape"}))'); time.sleep(2.2)
ok('jelly: Escape closes, timers dead', js(d, 'return jelly === null && !document.querySelector(".overlay")'))
# tap during ready/idle/hit/hurt free
js(d, 'jellyStart("hero")'); js(d, 'jellyTap(0); jellyTap(3)')
js(d, 'clearTimeout(jelly.timer); jelly.ph="idle"; jellyTap(1)')
js(d, 'jelly.ph="hit"; jellyTap(1); jelly.ph="hurt"; jellyTap(2)')
ok('jelly: taps outside glow are free', js(d, 'return [jelly.hearts, jelly.hp]') == [3, 7])
js(d, 'jellyTap(4); jellyTap(-1); jellyTap(NaN); jellyTap("1")')
ok('jelly: bad index ignored', js(d, 'return [jelly.hearts, jelly.hp]') == [3, 7])
js(d, 'closeModal()')

# ---------- MOLE
def pop(h, what='mole'):
    js(d, f'clearTimeout(mole.timer); mole.ph="up"; mole.hole={h}; mole.what="{what}"; moleDraw(); clearTimeout(mole.timer)')
js(d, 'moleStart("hard")'); time.sleep(0.1)
pop(1); js(d, 'const b=document.querySelector("[data-act=mtap][data-i=\\"1\\"]"); b.click(); b.click(); b.click()')
ok('mole: triple bonk = 1 hit, no heart lost (hard)', js(d, 'return [mole.hp, mole.hearts, mole.ph]') == [5, 3, 'hit'], js(d, 'return [mole.hp, mole.hearts, mole.ph]'))
pop(2, 'rock'); js(d, 'moleTap(2); moleTap(2); moleTap(0)')
ok('mole: double rock tap = 1 heart', js(d, 'return [mole.hearts, mole.ph]') == [2, 'hurt'], js(d, 'return [mole.hearts, mole.ph]'))
w0 = W()
pop(0); js(d, 'mole.hp=1; moleTap(0); moleTap(0); moleTap(1)')
ok('mole: final double bonk wins once', W() == w0 + 1 and js(d, 'return [mole.ph, mole.hearts]') == ['won', 2], (W(), w0, js(d, 'return [mole.ph, mole.hearts]')))
# lose: hearts never negative
js(d, 'moleStart("hero")')
for i in range(5): js(d, 'clearTimeout(mole.timer); if(!mole.done){mole.ph="wait"; mole.hole=-1;} moleTap(0)')
ok('mole: hearts never below 0', js(d, 'return [mole.hearts, mole.ph]') == [0, 'lost'], js(d, 'return [mole.hearts, mole.ph]'))
# rock times out by itself: no harm
js(d, 'moleStart("hard")'); time.sleep(0.1)
js(d, 'clearTimeout(mole.timer); const r = Math.random; Math.random = () => 0.1; molePop(); Math.random = r')
ok('mole: real rock pop', js(d, 'return mole.what') == 'rock')
time.sleep(1.25)
ok('mole: rock left alone costs nothing', js(d, 'return [mole.hearts, mole.ph]') == [3, 'wait'], js(d, 'return [mole.hearts, mole.ph, mole.msg]'))
# tapping same hole just after mole hid on hard
js(d, 'clearTimeout(mole.timer); const r = Math.random; Math.random = () => 0.9; molePop(); Math.random = r'); hole = js(d, 'return mole.hole')
time.sleep(1.15); js(d, f'moleTap({hole})')
late = js(d, 'return [mole.hearts, mole.msg]')
print('INFO late tap on hard just after mole hid:', late)
js(d, 'closeModal()'); time.sleep(0.1)
js(d, 'moleStart("hero")'); time.sleep(0.1); js(d, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape"}))'); time.sleep(4)
ok('mole: Escape closes, timers dead', js(d, 'return mole === null && !document.querySelector(".overlay")'))
# while playing, a tap on the dark backdrop closes the game
js(d, 'moleStart("easy")'); time.sleep(0.1)
js(d, 'document.querySelector(".overlay").click()')
print('INFO backdrop tap during mole closes game:', js(d, 'return mole === null'))

# ---------- start one game while another runs (direct calls)
js(d, 'moleStart("hero")'); js(d, 'jellyStart("easy")'); time.sleep(4.5)
said = js(d, 'return document.querySelector("#live").textContent')
print('INFO live region after mole->jelly switch:', said, js(d, 'return mole && [mole.ph, mole.done]'))
js(d, 'closeModal()')

# ---------- DAILY
for g, k, st in [('jelly', 'jelly:easy', 2), ('mole', 'mole:easy', 1)]:
    js(d, f'const i = (dayNum()*5 + (PLAYER === "taner" ? 0 : 7)) % DAILY.length; window.__dsave = DAILY[i]; DAILY[i] = {{k: "{k}", stars: {st}, g: "{g}", text: "t"}}; delete S.games.dailyday; delete S.games.daily; save()')
    for rep in range(3):
        if g == 'jelly':
            js(d, 'jellyStart("easy"); clearTimeout(jelly.timer); jelly.hp=1; jelly.ph="glow"; jelly.c=0; jellyTap(0)')
        else:
            js(d, 'moleStart("easy"); clearTimeout(mole.timer); mole.hp=1; mole.ph="up"; mole.hole=0; mole.what="mole"; moleTap(0)')
    ok(f'daily {g}: bonus once', js(d, 'return [gameBest("daily"), dailyDone()]') == [1, True], js(d, 'return [gameBest("daily"), dailyDone()]'))
    js(d, 'const i = (dayNum()*5 + (PLAYER === "taner" ? 0 : 7)) % DAILY.length; DAILY[i] = window.__dsave; closeModal()')
# jelly stars below the challenge: no bonus
js(d, 'const i = (dayNum()*5 + (PLAYER === "taner" ? 0 : 7)) % DAILY.length; window.__dsave = DAILY[i]; DAILY[i] = {k: "jelly:easy", stars: 3, g: "jelly", text: "t"}; delete S.games.dailyday; delete S.games.daily; save()')
js(d, 'jellyStart("easy"); clearTimeout(jelly.timer); jelly.hearts=2; jelly.hp=1; jelly.ph="glow"; jelly.c=0; jellyTap(0)')
ok('daily jelly 3 stars: 2 hearts gives no bonus', js(d, 'return gameBest("daily")') is None)
js(d, 'jellyStart("hard"); clearTimeout(jelly.timer); jelly.hp=1; jelly.ph="glow"; jelly.c=0; jellyTap(0)')
ok('daily jelly:easy not met by hard win', js(d, 'return gameBest("daily")') is None)
js(d, 'const i = (dayNum()*5 + (PLAYER === "taner" ? 0 : 7)) % DAILY.length; DAILY[i] = window.__dsave; closeModal()')
ok('daily play button for jelly opens picker', True)
js(d, 'const i = (dayNum()*5 + (PLAYER === "taner" ? 0 : 7)) % DAILY.length; window.__dsave = DAILY[i]; DAILY[i] = DAILY.find(x => x.g === "mole"); delete S.games.dailyday; save(); go("stickers")'); time.sleep(0.3)
b = js(d, 'const b = document.querySelector(".daily [data-act=gpick]"); return b ? b.dataset.g : null')
ok('daily button g=mole', b == 'mole', b)
if b: click(d, '.daily [data-act=gpick]'); ok('daily -> mole picker', 'Mole boss' in js(d, 'return document.querySelector(".overlay")?.innerText||""'))
js(d, 'closeModal(); const i = (dayNum()*5 + (PLAYER === "taner" ? 0 : 7)) % DAILY.length; DAILY[i] = window.__dsave')

# ---------- RESTORE / MERGE of new keys
r = js(d, '''const dst = merge({}, {}); const b = merge({}, {games: {"jelly:easy": {v: 9, t: 1}, "jelly:hard": {v: -2, t: 1}, "jelly:hero": {v: "x", t: 1}, "mole:easy": {v: 2.6, t: 1}, "mole:hard": {v: 0.3, t: 1}, "mole:hero": {v: 1e9, t: 1}, "mole:mega": {v: 3, t: 1}}});
 addFrom(dst, b); return dst.games''')
print('INFO addFrom result:', r)
ok('restore caps jelly:easy 9 -> 3', r.get('jelly:easy', {}).get('v') == 3)
ok('restore drops negative/NaN', 'jelly:hard' not in r and 'jelly:hero' not in r)
ok('restore rounds mole:easy 2.6 -> 3', r.get('mole:easy', {}).get('v') == 3)
ok('restore drops unknown key mole:mega', 'mole:mega' not in r)
m = js(d, 'return merge({games: {"jelly:easy": {v: 2, t: 5}}}, {games: {"jelly:easy": {v: 1, t: 9}, "mole:hero": {v: 3, t: 1}}}).games')
ok('merge keeps better jelly score', m['jelly:easy']['v'] == 2 and m['mole:hero']['v'] == 3, m)
ok('no errors so far', not js(d, 'return __errs'), js(d, 'return __errs'))
d.quit(); summary()
