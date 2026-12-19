from common import *
d = phone()
js(d, "window.__errs=[]; window.addEventListener('error', e => __errs.push(e.message))")
ok('loads', js(d, 'return !!document.querySelector("#nowTitle")'))
ok('kid tabs 5', js(d, 'return document.querySelectorAll("#tabs button").length') == 5)
ok('title words spanned', js(d, 'return document.querySelectorAll("#nowTitle .w").length') > 0)
shot(d, 'kid-now')
for t in ['map','stickers','collect','settings']:
    click(d, f'[data-tab={t}]'); time.sleep(0.4); shot(d, 'kid-'+t)
    ok('tab '+t+' renders', js(d, 'return document.querySelector("#main").innerHTML.length') > 200)
ok('no errors', not errs(d), errs(d)); d.quit(); summary()
