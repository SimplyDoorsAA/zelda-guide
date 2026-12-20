from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
for w, h in [(320, 568), (375, 667), (390, 844)]:
    d = tphone(w, h)
    js(d, 'go("stickers")'); time.sleep(0.2); js(d, 'jellyStart("hero")'); time.sleep(0.3)
    print(w, 'word lines per btn:', js(d, 'return [...document.querySelectorAll(".jbtn b")].map(b=>Math.round(b.getBoundingClientRect().height/parseFloat(getComputedStyle(b).lineHeight||20)) + ":" + Math.round(b.getBoundingClientRect().height))'),
      'pad right vs card right:', js(d, 'const p=document.querySelector(".jpad").getBoundingClientRect(), c=document.querySelector("#dlgCard"), cr=c.getBoundingClientRect(); return [Math.round(p.right), Math.round(cr.right), c.scrollWidth > c.clientWidth, Math.round(document.querySelector(".jbtn:last-child").getBoundingClientRect().right)]'))
    shot(d, f'ax30-jelly-{w}')
    js(d, 'closeModal()'); d.quit()
