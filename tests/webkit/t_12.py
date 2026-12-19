from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
d = tphone()
ok('version 1.2', js(d, 'return APP_VERSION') == '1.2.0')
click(d, '[data-tab=map]'); click(d, '[data-act=hpfind]'); time.sleep(0.3)
t = js(d, 'return document.querySelector("#hpFind").innerText')
ok('finder shows a heart piece', 'away' in t or 'Right where' in t, t[:200])
ok('finder read aloud in kid mode', 'Heart piece in' in js(d, 'return JSON.stringify(__said)'))
first = js(d, 'return document.querySelector("[data-act=hpgot]").dataset.id')
age = js(d, 'return currentStep().age'); hpage = js(d, 'return G.collect.heartPieces.find(h=>h.id===arguments[0]).age', first)
ok('matches kid age', hpage in ('either', age), (age, hpage))
shot(d, 'hpfind')
click(d, '[data-act=hpnext]'); ok('another one gives a different piece', js(d, 'return document.querySelector("[data-act=hpgot]").dataset.id') != first)
gid = js(d, 'return document.querySelector("[data-act=hpgot]").dataset.id'); click(d, '[data-act=hpgot]')
ok('got it ticks', js(d, 'return isDone("hp:"+arguments[0])', gid))
ok('ticked piece not offered again', js(d, 'return heartCandidates().every(c=>c.h.id!==arguments[0])', gid))
# closest first: distance sorted
ds = js(d, 'return heartCandidates().map(c=>c.dist)'); ok('sorted closest first', ds == sorted(ds), ds[:10])
# all done case
js(d, 'G.collect.heartPieces.forEach(h=>S.ticks["hp:"+h.id]={v:true,t:Date.now()}); save(); showHeartFind(true)')
ok('all found message', 'No more heart pieces' in js(d, 'return document.querySelector("#hpFind").innerText'))
# songs
click(d, '[data-tab=collect]'); js(d, 'document.getElementById("c-song").scrollIntoView()'); time.sleep(0.3); shot(d, 'songs-kid')
ok('song buttons drawn', js(d, 'return document.querySelectorAll(".notes svg").length') >= 70)
ok('zelda lullaby = Y X A Y X A', js(d, 'return document.querySelector(".notes").getAttribute("aria-label")') == 'Press Y, X, A, Y, X, A')
ok('scarecrow note', 'make up this song' in js(d, 'return document.querySelector("#c-song").nextElementSibling.innerText'))
js(d, 'setSetting("mode","parent"); render()'); click(d, '[data-tab=collect]'); js(d, 'document.getElementById("c-song").scrollIntoView()'); time.sleep(0.3); shot(d, 'songs-parent')
ok('grown-up controls note', 'Classic' in js(d, 'return document.querySelector("#c-song").nextElementSibling.innerText'))
ok('no JS errors', not js(d, 'return __errs'), js(d, 'return __errs'))
ok('no sideways scroll', not js(d, 'return document.documentElement.scrollWidth > innerWidth'))
d.quit(); summary()
