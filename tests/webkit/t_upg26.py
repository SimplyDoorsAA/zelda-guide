from common import *
import shutil
B = 'http://localhost:8768/'
xvfb(); d = driver(1000, 1000); d.get(B); time.sleep(2)
fr = lambda: None
fr(); wait(d, '#nowTitle'); time.sleep(2)
for i in range(5): js(d, 'document.querySelector("#main button.did").click()'); time.sleep(0.9)
js(d, 'S.counts["skull:kokiri"]={v:2,t:Date.now()}; setSetting("hero", {skin:3, hair:2, style:5, outfit:4, hat:7, shield:3, pet:5, eyes:3, clothes:2, back:2, weapon:2, name:"Zap"}); S.games["echo:hard"]={v:3,t:Date.now()}; save()')
n0 = js(d, 'return Object.values(S.ticks).filter(v=>v.v).length'); print('old ticks', n0, js(d,'return APP_VERSION'))
ok('old version controlled by sw', js(d, 'return !!navigator.serviceWorker.controller'))
# deploy new version
for f in ['index.html','data.js','sw.js']: shutil.copy('/home/user/zelda-guide/'+f, '/tmp/upg/'+f)
d.get(B); time.sleep(4); wait(d, '#nowTitle')
print('after reload', js(d, 'return APP_VERSION'))
ok('update banner shows', wait(d, '[data-act=update]', 8))
js(d, 'document.querySelector("[data-act=update]").click()'); time.sleep(4)
wait(d, '#nowTitle')
ok('now running 2.5', js(d, 'return APP_VERSION') == '2.6.0', js(d, 'return APP_VERSION'))
n1 = js(d, 'return Object.values(S.ticks).filter(v=>v.v).length')
ok('ticks kept across update', n1 == n0, (n0, n1)); ok('counts kept', js(d, 'return getCount("skull:kokiri")') == 2)
ok('2.5 hero kept as is', js(d, 'const h = heroOf(); return h.hat===7 && h.pet===5 && h.back===2 && h.weapon===2 && h.name==="Zap"'))
ok('scores kept and coins worked out', js(d, 'return gameBest("echo:hard")') == 3 and js(d, 'return coins()') > 0)
ok('no coin pop on start', not js(d, 'return !!document.querySelector(".fxcoin")'))
ok('kid tabs incl stickers', js(d, 'return !!document.querySelector("[data-tab=stickers]")'))
ok('sticker for finished chapter shown as earned, no popup on start', js(d, 'return earnedKeys().size') >= 1 and not js(d, 'return !!document.querySelector(".overlay.celebrate")'))
d.quit(); summary()
import subprocess
d = driver(1000, 1000); d.get(B); time.sleep(3); wait(d, '#nowTitle')
subprocess.run(['pkill', '-f', 'http.server 876[8]'])
time.sleep(1); d.get(B); time.sleep(2)
ok('offline: app loads from saved copy', wait(d, '#nowTitle', 5) and js(d, 'return APP_VERSION') == '2.6.0')
d.get(B + 'README.md'); time.sleep(1)
ok('offline: other files not answered with the app', not js(d, 'return !!document.querySelector("#nowTitle")'))
d.quit(); summary()
