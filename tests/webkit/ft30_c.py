from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
SETALL = '''for (const it of SHOP) S.games['shop:'+it.id] = {v:1,t:now()}; for (const g of ['jelly','mole','boss','echo']) for (const l of ['easy','hard','hero']) S.games[g+':'+l] = {v:3,t:now()}; stickerDefs().forEach(x => x.got = () => true); save();'''
for (w, h) in [(1024, 1366), (768, 1024), (1180, 820), (390, 844)]:
    d = tphone(w, h); js(d, SETALL); js(d, 'go("stickers")'); time.sleep(0.3)
    js(d, 'document.querySelector("[data-act=book]").focus()'); click(d, '[data-act=book]'); time.sleep(0.2)
    res = {}
    for kind in ['cover', 'sticker', 'trophy', 'shop', 'end']:
        js(d, f'book.i = book.pages.findIndex(p => p.kind === "{kind}"); bookModal()'); time.sleep(0.15)
        res[kind] = js(d, 'const r = document.querySelector(".bknav").getBoundingClientRect(), c = document.querySelector("#dlgCard"); return [Math.round(r.bottom), innerHeight, c.scrollHeight > c.clientHeight + 2]')
    off = [k for k, v in res.items() if v[0] > v[1]]
    print(f'INFO {w}x{h} nav bottom/viewport/scrolls:', res)
    ok(f'{w}x{h}: Back/Next visible on every page kind', not off, off)
    js(d, 'book.i = book.pages.findIndex(p => p.kind === "shop"); bookModal()'); time.sleep(0.3); shot(d, f'ft30-shop-{w}x{h}')
    js(d, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape"}))'); time.sleep(0.2)
    ok(f'{w}x{h}: focus returns to book button', js(d, 'return document.activeElement && document.activeElement.dataset.act') == 'book')
    d.quit()

# Ela
d = tphone()
js(d, 'S.games["jelly:hero"] = {v: 3, t: now()}; save(); localStorage.setItem(PLAYER_KEY, "ela"); location.reload()'); time.sleep(2.5)
wait(d, '#nowTitle'); js(d, 'closeModal()')
ok('now Ela', js(d, 'return PLAYER') == 'ela')
js(d, 'bookOpen()'); time.sleep(0.2)
cov = js(d, 'return book.pages[0].say'); print('INFO Ela cover:', cov)
ok("Ela's book has no Taner trophies", cov.startswith("This is Ela's") and js(d, 'return book.pages.filter(p => p.kind === "trophy").length') == 0, cov)
js(d, 'closeModal()')
# Ela: jelly win saves to Ela only
js(d, 'jellyStart("easy"); clearTimeout(jelly.timer); jelly.hp=1; jelly.ph="glow"; jelly.c=0; jellyTap(0); closeModal()')
ok('Ela jelly saved for Ela', js(d, 'return gameBest("jelly:easy")') == 3)
tan = js(d, 'return JSON.parse(localStorage.getItem(lsKeyOf("taner"))).games')
ok('Taner untouched by Ela win', 'jelly:easy' not in tan and tan.get('jelly:hero', {}).get('v') == 3, tan)
ok('no errors', not js(d, 'return __errs'), js(d, 'return __errs'))
js(d, 'localStorage.setItem(PLAYER_KEY, "taner")')
d.quit(); summary()
