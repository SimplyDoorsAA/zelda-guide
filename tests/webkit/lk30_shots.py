from common import *
import sys
SH2 = SH + '/lk30'
def tphone(w, h):
    xvfb(); d = driver(max(1000, w + 60), max(1000, h + 60)); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
METRIC = r'''
const c = document.querySelector('#dlgCard'); if (!c) return {none:1};
const W = innerWidth, H = innerHeight, out = {W, H, card:[...Object.values(c.getBoundingClientRect().toJSON())].map(Math.round), scroll:[c.scrollHeight, c.clientHeight], small:[], off:[], tiny:[], below:[]};
for (const b of c.querySelectorAll('button')) { const r = b.getBoundingClientRect(); if (r.width && (r.width < 44 || r.height < 44)) out.small.push([b.dataset.act + (b.dataset.i||''), Math.round(r.width), Math.round(r.height)]);
  if (r.bottom > H + 1) out.below.push([b.dataset.act + (b.dataset.i||''), Math.round(r.top), Math.round(r.bottom)]); }
for (const e of c.querySelectorAll('*')) { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + 1 || r.left < -1)) out.off.push([e.tagName + '.' + (e.className.baseVal ?? e.className), Math.round(r.left), Math.round(r.right)]); }
const walker = document.createTreeWalker(c, NodeFilter.SHOW_TEXT); let n; while ((n = walker.nextNode())) { const t = n.textContent.trim(); if (!t) continue; const fs = parseFloat(getComputedStyle(n.parentElement).fontSize); if (fs < 14) out.tiny.push([t.slice(0,20), fs]); }
out.off = out.off.slice(0, 6); return out;'''
def S(d, name):
    time.sleep(0.45); shot(d, 'lk30/' + name); m = js(d, METRIC); print(name, json.dumps(m), flush=True)
def jl(d, lvl, ph, c):
    js(d, f'if(!jelly||jelly.lvl!=="{lvl}"||jelly.done) jellyStart("{lvl}"); clearTimeout(jelly.timer); jelly.ph="{ph}"; jelly.c={c}; const C=JELLY_COLS[{c}]; if(C && "{ph}"==="glow") jelly.msg=C[1]+" "+C[3]+"! Tap "+C[1].toLowerCase()+"!"; jellyDraw(); clearTimeout(jelly.timer)')
def ml(d, lvl, ph, hole, what):
    js(d, f'if(!mole||mole.lvl!=="{lvl}"||mole.done) moleStart("{lvl}"); clearTimeout(mole.timer); mole.ph="{ph}"; mole.hole={hole}; mole.what="{what}"; mole.bonked={hole if ph=="hit" else -1}; mole.msg="Snuffle is up in hole {hole+1}! Bonk!"; moleDraw(); clearTimeout(mole.timer)')
def run(w, h, night=False):
    d = tphone(w, h); tag = f'{w}x{h}' + ('-n' if night else '')
    js(d, 'for (const c of STORY_CH().slice(0, 2)) for (const s of c.steps) S.ticks["step:" + s.id] = {v: true, t: now()}; S.games["shop:wings"] = {v: 1, t: now()}; S.games["shop:penguin"] = {v: 1, t: now()}; S.games["jelly:easy"]={v:3,t:now()}; S.games["mole:hard"]={v:2,t:now()}; S.games["boss:easy"]={v:1,t:now()}; save(); STICKERS = null; render()')
    if night: js(d, "setSetting('night','on'); applyNight()")
    js(d, 'go("stickers")'); time.sleep(0.3)
    # picker
    click(d, '[data-act=gpick][data-g=jelly]'); S(d, f'{tag}-jelly-pick')
    for lvl, cs in [('easy', [0]), ('hard', [2]), ('hero', [1, 2, 3])]:
        if night and lvl != 'hero': continue
        js(d, f'jellyStart("{lvl}"); clearTimeout(jelly.timer)'); S(d, f'{tag}-jelly-{lvl}-ready')
        for c in cs: jl(d, lvl, 'glow', c); S(d, f'{tag}-jelly-{lvl}-glow{c}')
    js(d, 'jelly.hp=1; jelly.ph="glow"; jelly.c=0; jellyTap(0)'); time.sleep(0.6); S(d, f'{tag}-jelly-won')
    js(d, 'jellyStart("hard"); for (let i=0;i<3;i++){clearTimeout(jelly.timer); jelly.ph="glow"; jelly.c=0; jellyTap(1)}'); S(d, f'{tag}-jelly-lost')
    js(d, 'closeModal()')
    for lvl, n in [('easy', 3), ('hard', 4), ('hero', 5)]:
        if night and lvl == 'easy': continue
        js(d, f'moleStart("{lvl}"); clearTimeout(mole.timer)'); S(d, f'{tag}-mole-{lvl}-ready')
        ml(d, lvl, 'up', n - 1, 'mole'); S(d, f'{tag}-mole-{lvl}-up')
        if lvl != 'easy': ml(d, lvl, 'up', 0, 'rock'); S(d, f'{tag}-mole-{lvl}-rock')
    ml(d, 'hero', 'hit', 2, 'mole'); S(d, f'{tag}-mole-bonk')
    js(d, 'mole.hp=1; mole.ph="up"; mole.hole=0; mole.what="mole"; moleTap(0)'); time.sleep(0.6); S(d, f'{tag}-mole-won')
    js(d, 'moleStart("hard"); for (let i=0;i<3;i++){clearTimeout(mole.timer); mole.ph="up"; mole.hole=0; mole.what="rock"; moleTap(0)}'); S(d, f'{tag}-mole-lost')
    js(d, 'closeModal(); bookOpen()'); S(d, f'{tag}-book-cover')
    for k in ['sticker', 'trophy', 'shop', 'end']:
        js(d, f'book.i = book.pages.findIndex(p => p.kind === "{k}"); book.dir=""; bookModal()'); S(d, f'{tag}-book-{k}')
    js(d, 'closeModal()'); print(tag, 'errs', js(d, 'return __errs'))
    d.quit()
sizes = [(320, 568), (390, 844), (844, 390), (820, 1180), (1180, 820)]
for a in sys.argv[1:] or ['all']:
    pass
for w, h in sizes: run(w, h)
for w, h in [(390, 844), (844, 390), (1180, 820)]: run(w, h, night=True)
