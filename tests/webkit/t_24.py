from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
ov = lambda d: js(d, 'return document.querySelector(".overlay")?.innerText || ""')
d = tphone()
ok('version 2.4', js(d, 'return APP_VERSION') >= '2.4.0')
# an old 2.1-style hero keeps working
js(d, 'setSetting("hero", {skin:2, hair:3, style:2, outfit:1, hat:3, shield:1, pet:2}); go("stickers")'); time.sleep(0.3)
ok('old hero loads with new defaults', js(d, 'const h = heroOf(); return h.skin===2 && h.hat===3 && h.pet===2 && h.eyes===0 && h.clothes===0 && h.back===0 && h.weapon===0 && h.name===""'))
ok('old hero draws', js(d, 'return document.querySelectorAll(".herocard svg ellipse").length') > 3)
js(d, 'SHOP.forEach(x => setBest("shop:" + x.id, 1)); render()')
click(d, '[data-act=heromake]'); time.sleep(0.2)
ok('maker opens on Face tab', js(d, 'return document.querySelector(".htab.on").dataset.t') == 'face' and js(d, 'return document.activeElement.dataset.t') == 'face')
ok('6 tabs', js(d, 'return document.querySelectorAll(".htab").length') == 6)
ok('preview fits in top half', js(d, 'return document.querySelector(".hstage").getBoundingClientRect().bottom < innerHeight * 0.55'))
total = 0
for t, keys in [('face', ['skin', 'eyes']), ('hair', ['hair', 'style']), ('clothes', ['outfit', 'clothes', 'back']), ('hat', ['hat']), ('gear', ['weapon', 'shield']), ('buddy', ['pet'])]:
    click(d, f'[data-act=herotab][data-t={t}]'); time.sleep(0.1)
    for k in keys:
        n = js(d, f'return HERO.{k}.length'); c = js(d, f'return document.querySelectorAll("[data-act=heropick][data-k={k}]").length')
        ok(f'{t}: all {k} choices shown', n == c, (n, c)); total += c
        click(d, f'[data-act=heropick][data-k={k}][data-i="{n-1}"]')
        ok(f'{t}: picked last {k}', js(d, f'return heroDraft.{k}') == n - 1)
    shot(d, f't24-{t}')
ok('lots of choices', total >= 50, total)
ok('tiles >= 44px', js(d, 'return [...document.querySelectorAll(".htile,.swatch,.htab,.hicon")].every(b => { const r = b.getBoundingClientRect(); return r.width >= 44 && r.height >= 44; })'))
click(d, '[data-act=heroundo]'); ok('undo', js(d, 'return heroDraft.pet') == js(d, 'return heroOf().pet'))
js(d, 'const i=document.getElementById("heroName"); i.value="Sir <b>Zap</b> the Brave and Bold"; i.dispatchEvent(new Event("input"))')
click(d, '[data-act=herosave]'); time.sleep(0.4)
nm = js(d, 'return S.settings.hero.name')
ok('name cleaned and short', nm and '<' not in nm and len(nm) <= 16, nm)
ok('reveal says name', 'Meet ' + nm in ov(d)); ok('reveal said aloud', any(isinstance(x, dict) and 'Meet' in (x.get('text') or '') for x in js(d, 'return __said || []')))
shot(d, 't24-reveal')
click(d, '.overlay [data-act=close]'); time.sleep(0.2)
ok('card shows name', nm in js(d, 'return document.querySelector(".herocard").innerText'))
ok('focus back on maker button', js(d, 'return document.activeElement.dataset.act') == 'heromake')
# cancel keeps saved hero
before = js(d, 'return JSON.stringify(S.settings.hero)')
click(d, '[data-act=heromake]'); click(d, '[data-act=herorandom]'); click(d, '[data-act=herorandom]'); js(d, 'closeModal()')
ok('cancel keeps hero', js(d, 'return JSON.stringify(S.settings.hero)') == before)
# backup restore of a named hero into an empty player
ok('restore hero with bad name', js(d, '''const dst = {ticks:{}, counts:{}, settings:{}, games:{}}; addFrom(dst, {ticks:{}, counts:{}, settings:{hero:{skin:1, name:"<img src=x onerror=alert(1)>Bob"}}, games:{}}); return dst.settings.hero.name === "img src=x onerror=alert(1)Bob".slice(0,16)'''))
# every random hero draws without errors
ok('200 random heroes draw', js(d, 'for (let n = 0; n < 200; n++){ const h = {}; for (const k of Object.keys(HERO)) h[k] = Math.floor(Math.random() * HERO[k].length); heroSVG(h, 100); heroSVG(h, 30, true); } return true'))
ok('badge and maze use face', js(d, 'return heroSVG(heroOf(), 10, true).includes("viewBox=\\"24 0 74 72\\"")'))
ok('no errors', not js(d, 'return __errs'), js(d, 'return __errs'))
d.quit()
for (w, h) in [(844, 390), (320, 568), (375, 667), (1024, 1366)]:
    d = tphone(w, h); js(d, 'go("stickers")'); time.sleep(0.2); click(d, '[data-act=heromake]'); time.sleep(0.3)
    ok(f'{w}x{h} no sideways', not js(d, 'return document.querySelector("#dlgCard").scrollWidth <= document.querySelector("#dlgCard").clientWidth + 1 ? false : true'))
    ok(f'{w}x{h} save visible', js(d, 'const r = document.querySelector("[data-act=herosave]").getBoundingClientRect(); return r.bottom <= innerHeight && r.top >= 0'))
    shot(d, f't24-{w}'); d.quit()
summary()
