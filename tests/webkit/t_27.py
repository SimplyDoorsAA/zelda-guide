from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
ov = lambda d: js(d, 'return document.querySelector(".overlay")?.innerText || ""')
d = tphone()
ok('version 2.7+', js(d, 'return APP_VERSION') >= '2.7.0')
# every maze: S reaches K, K reaches D, D not on the way to K
bad = js(d, '''const all = [...MAZES, ...MAZES_B, ...BIG_MAZES], out = [];
for (const m of all){ const at = c => { for (let r = 0; r < m.length; r++){ const x = m[r].indexOf(c); if (x >= 0) return [r, x]; } };
  const bfs = (s, block) => { const seen = new Set([s + '']), q = [s]; while (q.length){ const [r, c] = q.shift(); for (const [a, b] of [[1,0],[-1,0],[0,1],[0,-1]]){ const n = [r + a, c + b]; if (m[n[0]][n[1]] !== '#' && !seen.has(n + '') && n + '' !== block){ seen.add(n + ''); q.push(n); } } } return seen; };
  const S = at('S'), K = at('K'), D = at('D'); if (!S || !K || !D || !bfs(S, D + '').has(K + '') || !bfs(K).has(D + '')) out.push(m.join('/')); }
return [all.length, out];''')
ok('12 mazes, all fair', bad[0] == 12 and not bad[1], bad)
# play easy and hard a few times: always 3 levels, sometimes new mazes
seen = set()
for i in range(8):
    js(d, 'dashStart(0, "hard")'); seen.add(js(d, 'return dash.m.join("")')); ok_l = js(d, 'return DASH_SETS.hard.length') == 3
ok('hard picks vary, 3 levels', len(seen) >= 2 and ok_l, len(seen))
js(d, 'closeModal()')
ok('9 temple rooms', js(d, 'return ROOMS.length') == 9)
ok('rooms have equal blocks and switches', js(d, 'return ROOMS.every(L => { const t = L.join(""); return (t.match(/[B*]/g) || []).length === (t.match(/[o*+]/g) || []).length && (t.match(/[P+]/g) || []).length === 1; })'))
ok('5 spot pictures, 5 changes each, apart', js(d, '''return SCENES.length === 5 && SCENES.every(sc => { const h = sc.items.filter(it => it.hit).map(it => it.hit); return h.length === 5 && h.every((a, i) => h.every((b, j) => i === j || Math.hypot(a[0] - b[0], a[1] - b[1]) >= 36)); })'''))
ok('each change really changes', js(d, 'return SCENES.every(sc => sc.items.filter(it => it.hit).every(it => it.l !== it.r))'))
# hero shows in games
js(d, 'setSetting("hero", {skin:2, hair:3, style:2, outfit:1, hat:5, shield:3, pet:2})'); 
js(d, 'bossStart("easy")'); time.sleep(0.3)
ok('hero in boss battle', js(d, 'return !!document.querySelector(".bossstage .bhero svg")'))
shot(d, 't27-boss'); js(d, 'closeModal()')
js(d, 'slingStart && slingStart("easy")'); time.sleep(0.3)
ok('hero in slingshot', js(d, 'return document.querySelectorAll(".slingmap svg").length') >= 1)
shot(d, 't27-sling'); js(d, 'closeModal()')
js(d, 'fishStart && fishStart("easy")'); time.sleep(0.3)
ok('hero in fishing', js(d, 'return document.querySelectorAll(".fishmap svg").length') >= 1)
shot(d, 't27-fish'); js(d, 'closeModal()')
# daily challenge
js(d, 'go("stickers")'); time.sleep(0.3)
ok('daily card shows', 'challenge' in js(d, 'return document.querySelector(".daily").innerText'))
c = js(d, 'return dailyToday()')
ok('daily is the same all day', js(d, 'return JSON.stringify(dailyToday()) === JSON.stringify(dailyToday())'))
shot(d, 't27-daily')
c0 = js(d, 'return coins()')
js(d, f'gameDone("{c["k"]}", 0)'); time.sleep(1.2)
ok('too few stars: no bonus', not js(d, 'return dailyDone()'))
js(d, f'gameDone("{c["k"]}", {c["stars"]})'); time.sleep(1.2)
ok('daily done', js(d, 'return dailyDone()'))
ok('daily bonus coins', js(d, 'return coins()') - c0 >= 25 + 4, (c0, js(d, 'return coins()')))
ok('daily toast', 'Daily challenge' in js(d, 'return document.body.innerText'))
c1 = js(d, 'return coins()'); js(d, f'gameDone("{c["k"]}", 3)'); time.sleep(1.2)
ok('only once a day', js(d, 'return gameBest("daily")') == 1 and js(d, 'return coins()') - c1 == 2)
js(d, 'render()'); time.sleep(0.2)
ok('card says done', 'Done' in js(d, 'return document.querySelector(".daily").innerText'))
ok('restore caps daily', js(d, '''const dst = {ticks:{}, counts:{}, settings:{}, games:{}}; addFrom(dst, {ticks:{}, counts:{}, settings:{}, games:{"daily":{v:1e9,t:1}, "spot:5":{v:3,t:1}}}); return dst.games.daily.v === 3650 && dst.games["spot:5"].v === 3'''))
ok('spot trophy: gold at 3 pictures', js(d, 'setBest("spot:4", 2); setBest("spot:5", 2); setBest("spot:1", 1); return trophyTier("spot")') == 3)
ok('no errors', not js(d, 'return __errs'), js(d, 'return __errs'))
d.quit()
for (w, h) in [(320, 568), (844, 390)]:
    d = tphone(w, h); js(d, 'bossStart("easy")'); time.sleep(0.3)
    ok(f'{w}x{h} boss fits', js(d, 'const c = document.querySelector("#dlgCard"); return c.scrollWidth <= c.clientWidth + 1'))
    shot(d, f't27-boss-{w}'); js(d, 'closeModal(); go("stickers")'); time.sleep(0.2)
    ok(f'{w}x{h} daily fits', js(d, 'return document.documentElement.scrollWidth <= innerWidth + 1'))
    d.quit()
summary()
