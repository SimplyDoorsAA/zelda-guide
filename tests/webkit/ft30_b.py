from common import *
def tphone(w=390, h=844, extra=''):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
ov = lambda d: js(d, 'return document.querySelector(".overlay")?.innerText || ""')
d = tphone()
# ---------- fresh player book
js(d, 'S = merge({}, {}); save(); STICKERS = null; go("stickers")'); time.sleep(0.3)
click(d, '[data-act=book]'); time.sleep(0.3)
kinds = js(d, 'return book.pages.map(p => p.kind)')
ok('fresh book: cover + end only', kinds == ['cover', 'end'], kinds)
cov = js(d, 'return book.pages[0].say'); print('INFO fresh cover say:', cov)
ok('fresh cover text', '0 stickers, 0 trophies' in cov, cov)
js(d, 'bookGo(1)'); time.sleep(0.2)
print('INFO fresh end say:', js(d, 'return book.pages[1].say'))
shot(d, 'ft30-book-fresh-end')
ok('fresh: next disabled on end', js(d, 'return document.querySelector("[data-act=bnext]").disabled'))
ok('fresh: focus not lost on end', js(d, 'return document.activeElement && document.activeElement.dataset.act') == 'bprev', js(d, 'return document.activeElement && document.activeElement.outerHTML.slice(0,80)'))
js(d, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "ArrowRight"}))'); ok('arrow right on end stays', js(d, 'return book.i') == 1)
js(d, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "ArrowLeft"})); document.dispatchEvent(new KeyboardEvent("keydown", {key: "ArrowLeft"}))'); ok('arrow left to cover, not below', js(d, 'return book.i') == 0)
js(d, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape"}))'); time.sleep(0.2)
ok('Escape closes book', js(d, 'return book === null && !document.querySelector(".overlay")'))
ok('focus back on book button', js(d, 'return document.activeElement && document.activeElement.dataset.act') == 'book', js(d, 'return document.activeElement && document.activeElement.outerHTML.slice(0,80)'))
# arrow keys with book closed do nothing bad
js(d, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "ArrowRight"}))')
ok('arrow with book closed: no error', not js(d, 'return __errs'), js(d, 'return __errs'))

# ---------- everything earned
js(d, '''stickerDefs().forEach(x => x.got = () => true);
 for (const k of GAME_KEYS){ if (k.startsWith('shop:')) S.games[k] = {v:1,t:now()}; else if (/:(easy|hard|hero)$/.test(k) && !k.startsWith('sling') && !k.startsWith('dash')) S.games[k] = {v:3,t:now()}; }
 for (const l of ['easy','hard','hero']){ S.games['sling:'+l] = {v: SLING_CFG[l].stars[2], t: now()}; S.games['dash:'+l] = {v: l==='hero'?100:1, t: now()}; }
 S.games['push:rooms'] = {v: ROOMS.length, t: now()}; S.games.quiz = {v:3,t:now()}; for (let i=1;i<=SCENES.length;i++) S.games['spot:'+i] = {v:3,t:now()}; save();''')
ok('all trophies gold', js(d, 'return TROPHY_GAMES.every(x => trophyTier(x[0]) === 3)'), js(d, 'return TROPHY_GAMES.map(x => [x[0], trophyTier(x[0])])'))
js(d, 'bookOpen()'); time.sleep(0.3)
kinds = js(d, 'return book.pages.map(p => p.kind)')
print('INFO full book pages:', len(kinds), {k: kinds.count(k) for k in set(kinds)})
errs0 = []
for i in range(len(kinds)):
    js(d, f'book.i = {i}; bookModal()'); time.sleep(0.05)
    e = js(d, 'return __errs.slice()')
    if e and not errs0: errs0 = (i, kinds[i], e)
ok('full book: every page renders without error', not errs0, errs0)
ok('full book: end says found everything', 'everything' in js(d, 'return book.pages[book.pages.length-1].say'), js(d, 'return book.pages[book.pages.length-1].say'))
js(d, 'book.i = book.pages.findIndex(p => p.kind === "shop"); bookModal()'); time.sleep(0.3); shot(d, 'ft30-book-shop-all')
fit = js(d, 'const c = document.querySelector("#dlgCard"), r = c.getBoundingClientRect(); return [r.height, innerHeight, c.scrollHeight, c.clientHeight]')
print('INFO shop page with all items: card h, viewport h, scrollH, clientH =', fit)
nav = js(d, 'const r = document.querySelector(".bknav").getBoundingClientRect(); return [r.top, r.bottom, innerHeight]')
print('INFO book nav position on full shop page:', nav)
ok('shop page: all 21 things shown', js(d, 'return document.querySelectorAll(".bkshop > span").length') == js(d, 'return SHOP.length'))
js(d, 'book.i = 0; bookModal()'); time.sleep(0.2); shot(d, 'ft30-book-cover-all')
cv = js(d, 'return document.querySelector(".bkstats").innerText'); print('INFO full cover stats:', cv)
# say for each page escaped into data-text with quotes?
js(d, 'for (let i = 0; i < book.pages.length; i++){ book.i = i; bookModal(); const t = document.querySelector("#dlgCard [data-act=say]"); if (t && t.dataset.text !== book.pages[i].say) window.__badsay = [i, t.dataset.text, book.pages[i].say]; }')
ok('Read it text matches page for every page', js(d, 'return !window.__badsay'), js(d, 'return window.__badsay'))
# swipe
js(d, 'book.i = 1; bookModal()')
sw = js(d, '''try { const pg = document.querySelector("#bkPage"); const mk = (type, x) => { const t = new Touch({identifier: 1, target: pg, clientX: x, clientY: 100}); return new TouchEvent(type, {touches: type==="touchend"?[]:[t], changedTouches: [t], bubbles: true}); };
 pg.dispatchEvent(mk("touchstart", 300)); pg.dispatchEvent(mk("touchend", 150)); return book.i; } catch(e){ return "no touch: " + e.message; }''')
print('INFO swipe left result (book.i, from 1):', sw)
# autoRead + kid mode speaks on turn
js(d, 'S.settings.autoRead = true; __said.length = 0; bookGo(1)'); time.sleep(0.2)
print('INFO autoRead turn said:', js(d, 'return __said.slice(-2)'), 'kidMode:', js(d, 'return kidMode()'))
js(d, 'closeModal()')
# book saves nothing
s0 = json.dumps(js(d, 'return S'), sort_keys=True); js(d, 'bookOpen(); bookGo(1); bookGo(1); bookGo(-1); closeModal()')
ok('book changes no saved data', json.dumps(js(d, 'return S'), sort_keys=True) == s0)
# trophy shelf info for new games
js(d, 'go("stickers")'); time.sleep(0.3)
ok('trophy buttons for jelly and mole', js(d, 'return !!document.querySelector("[data-act=trophy][data-g=jelly]") && !!document.querySelector("[data-act=trophy][data-g=mole]")'))
click(d, '[data-act=trophy][data-g=mole]'); time.sleep(0.2)
ok('mole trophy toast gold', 'Gold' in js(d, 'return document.querySelector(".toast")?.innerText || ""'))
# picker shows best stars
click(d, '[data-act=gpick][data-g=jelly]'); time.sleep(0.2)
ok('jelly picker shows Best', ov(d).count('Best') == 3, ov(d)); js(d, 'closeModal()')
ok('no errors', not js(d, 'return __errs'), js(d, 'return __errs'))
d.quit()

# ---------- Ela gets her own book (switch reloads page)
d = tphone()
js(d, 'S.games["jelly:hero"] = {v: 3, t: now()}; save()')
js(d, 'go("settings")'); time.sleep(0.3)
has = js(d, 'return !!document.querySelector("[data-act=player][data-p=ela]")')
print('INFO player button found:', has)
if has:
    js(d, 'document.querySelector("[data-act=player][data-p=ela]").click()'); time.sleep(2.5)
    wait(d, '#nowTitle'); js(d, 'closeModal()')
    ok('now Ela', js(d, 'return PLAYER') == 'ela')
    js(d, 'bookOpen()'); time.sleep(0.2)
    cov = js(d, 'return book.pages[0].say'); print('INFO Ela cover:', cov)
    ok("Ela's book is Ela's", cov.startswith("This is Ela's") and js(d, 'return book.pages.filter(p => p.kind === "trophy" && p.g === "jelly").length') == 0, cov)
    js(d, 'closeModal()')
    # back to taner
    js(d, 'localStorage.setItem(PLAYER_KEY, "taner")')
ok('no errors (ela)', not js(d, 'return __errs'), js(d, 'return __errs'))
d.quit(); summary()
