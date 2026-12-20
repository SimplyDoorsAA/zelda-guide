from common import *
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
d = tphone(320, 568)
js(d, 'window.__live=[]; new MutationObserver(()=>{const t=document.querySelector("#live").textContent; if(t) __live.push(t)}).observe(document.querySelector("#live"),{childList:true,characterData:true,subtree:true})')
# give a few wins so the book has trophy pages
js(d, 'setBest("boss:easy", 3); setBest("jelly:easy", 2); setBest("mole:hard", 1)')
js(d, 'go("stickers")'); time.sleep(0.3)
print('book button:', js(d, 'const b=document.querySelector("[data-act=book]"); return b && [b.innerText, b.getAttribute("aria-label"), Math.round(b.getBoundingClientRect().height)]'))
js(d, '__said=[]; __live=[]')
click(d, '[data-act=book]'); time.sleep(0.3)
print('pages:', js(d, 'return book.pages.map(p=>p.kind)'))
print('on open: focus', js(d, 'return document.activeElement.getAttribute("aria-label")'), 'live', js(d, 'return __live'), 'said', js(d, 'return __said'))
print('headings:', js(d, 'return [...document.querySelectorAll("#dlgCard h1,#dlgCard h2,#dlgCard h3")].map(h=>h.tagName+": "+h.textContent.trim())'))
print('cover stats text:', js(d, 'return document.querySelector(".bkstats").textContent.replace(/\\s+/g," ")'), '| svg labels:', js(d, 'return [...document.querySelectorAll(".bkstats svg")].map(s=>s.getAttribute("aria-hidden")+"/"+s.getAttribute("aria-label")+"/"+s.getAttribute("role"))'))
print('cover hero svg:', js(d, 'const s=document.querySelector(".bkhero svg"); return s && [s.getAttribute("aria-hidden"), s.getAttribute("role"), s.getAttribute("aria-label")]'))
print('nav:', js(d, 'return [...document.querySelectorAll(".bknav .btn")].map(b=>{const r=b.getBoundingClientRect(); return [b.dataset.act, b.innerText.trim(), b.getAttribute("aria-label"), b.disabled, Math.round(r.width), Math.round(r.height), b.scrollWidth > b.clientWidth]})'))
print('disabled back contrast-ish:', js(d, 'const b=document.querySelector("[data-act=bprev]"); const s=getComputedStyle(b); return [s.opacity, s.color, s.backgroundColor]'))
# keyboard: Enter repeatedly on focused Next
n = js(d, 'return book.pages.length'); seen = []
for i in range(n + 2):
    ActionChains(d).send_keys(Keys.ENTER).perform(); time.sleep(0.15)
    seen.append((js(d, 'return book.i'), js(d, 'return document.activeElement.dataset.act')))
print('Enter x%d -> (page, focus):' % (n + 2), seen)
# arrows
js(d, 'bookOpen()'); time.sleep(0.1)
ActionChains(d).send_keys(Keys.ARROW_RIGHT).perform(); time.sleep(0.1)
ActionChains(d).send_keys(Keys.ARROW_RIGHT).perform(); time.sleep(0.1)
print('ArrowRight x2 -> page', js(d, 'return book.i'), 'focus', js(d, 'return document.activeElement.dataset.act'))
ActionChains(d).send_keys(Keys.ARROW_LEFT).perform(); time.sleep(0.1)
print('ArrowLeft -> page', js(d, 'return book.i'))
time.sleep(0.2); print('live after turns:', js(d, 'return __live.slice(-2)'))
# per page content as text for a screen reader
for i in range(n):
    js(d, f'book.i={i}; book.dir=""; bookModal()'); time.sleep(0.05)
    print('page', i + 1, js(d, 'return book.pages[book.i].kind'), '| text:', js(d, 'return document.querySelector("#bkPage").innerText.replace(/\\s+/g," ").trim()'), '| imgs labelled:', js(d, 'return [...document.querySelectorAll("#bkPage svg")].filter(s=>s.getAttribute("aria-hidden")!=="true").length'))
# autoRead in kid mode
print('autoRead/kid:', js(d, 'return [S.settings.autoRead, kidMode()]'))
js(d, 'S.settings.autoRead=true; __said=[]; book.i=0; bookGo(1)'); time.sleep(0.1)
print('said with autoRead:', js(d, 'return __said'))
js(d, '__said=[]; closeModal(); go("stickers")'); time.sleep(0.2); click(d, '[data-act=book]'); time.sleep(0.2)
print('said on open with autoRead:', js(d, 'return __said'))
# whole modal replaced on each turn?
js(d, 'window.__card=document.querySelector("#dlgCard"); bookGo(1)')
print('dialog node replaced on turn:', js(d, 'return window.__card !== document.querySelector("#dlgCard")'))
shot(d, 'ax30-book-320')
js(d, 'closeModal()')
# landscape phone
d2 = tphone(568, 320)
js(d2, 'go("stickers")'); time.sleep(0.2)
js(d2, 'jellyStart("hero")'); time.sleep(0.2)
print('landscape jelly btns:', js(d2, 'return [...document.querySelectorAll(".jbtn")].map(b=>{const r=b.getBoundingClientRect(); return [Math.round(r.width),Math.round(r.height), Math.round(r.bottom)]})'), 'card visible h', js(d2, 'return innerHeight'))
js(d2, 'closeModal(); moleStart("hero")'); time.sleep(0.2)
print('landscape mole holes:', js(d2, 'return [...document.querySelectorAll(".mhole")].map(b=>{const r=b.getBoundingClientRect(); return [Math.round(r.width),Math.round(r.height), Math.round(r.bottom)]})'))
shot(d2, 'ax30-mole-land')
print('errs', errs(d), errs(d2))
