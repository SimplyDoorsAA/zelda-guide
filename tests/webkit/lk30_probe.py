from common import *
def tphone(w, h):
    xvfb(); d = driver(max(1000, w + 60), max(1000, h + 60)); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
for w, h in [(320, 568), (390, 844), (844, 390)]:
    d = tphone(w, h)
    js(d, 'go("stickers"); jellyStart("hero"); clearTimeout(jelly.timer)')
    print(w, h, js(d, '''const b=document.querySelector('.jbtn'), cs=getComputedStyle(b), c=getComputedStyle(document.querySelector('#dlgCard'));
      return {bw:b.getBoundingClientRect().width, pad:cs.padding, fs:cs.fontSize, wb:cs.wordBreak, ow:cs.overflowWrap, cardMax:c.maxWidth, cardPad:c.padding, cardFs:c.fontSize,
       bold: getComputedStyle(b.querySelector('b')).fontSize, bW: b.querySelector('b').getBoundingClientRect().width, dlgTop: document.querySelector('#dlgCard').scrollTop}'''))
    js(d, 'closeModal(); moleStart("hero"); clearTimeout(mole.timer); mole.ph="up"; mole.hole=0; mole.what="rock"; moleDraw()')
    print(' mole', js(d, '''return [...document.querySelectorAll('.mhole')].map(b=>{const r=b.getBoundingClientRect(); return [Math.round(r.width),Math.round(r.height)]})'''))
    print(' hp', js(d, '''const r=document.querySelector('.hpbar').getBoundingClientRect(); return [r.width, r.height, getComputedStyle(document.querySelector('.hpwrap small')).fontSize]'''))
    js(d, 'closeModal(); bookOpen()')
    print(' book', js(d, '''return [...document.querySelectorAll('.bknav .btn')].map(b=>{const r=b.getBoundingClientRect(); return [b.dataset.act, Math.round(r.width),Math.round(r.height), b.scrollWidth>b.clientWidth]})'''), js(d, 'return getComputedStyle(document.querySelector(".bknum")).color'))
    d.quit()
