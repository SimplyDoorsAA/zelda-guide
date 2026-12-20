from common import *
def tphone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + f'_frame.html?w={w}&h={h}&src=_t.html'); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle'); js(d, 'closeModal()'); return d
CONTRAST = '''
function lum(c){ const m=c.match(/\\d+(\\.\\d+)?/g).map(Number).slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)}); return .2126*m[0]+.7152*m[1]+.0722*m[2]; }
window.__cr=(a,b)=>{const x=lum(a),y=lum(b);return +((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(2)};
'''
d = tphone(320, 568)
js(d, CONTRAST)
# live region log
js(d, 'window.__live=[]; new MutationObserver(()=>{const t=document.querySelector("#live").textContent; if(t) __live.push(t)}).observe(document.querySelector("#live"),{childList:true,characterData:true,subtree:true})')
js(d, 'go("stickers")'); time.sleep(0.3)
click(d, '[data-act=gpick][data-g=jelly]'); click(d, '[data-act=gstart][data-g=jelly][data-l=hero]'); time.sleep(0.3)
print('JELLY buttons:', js(d, '''return [...document.querySelectorAll(".jbtn")].map(b=>{const r=b.getBoundingClientRect(), s=getComputedStyle(b), t=b.querySelector("b"), ts=getComputedStyle(t);
 return {label:b.getAttribute("aria-label"), w:Math.round(r.width), h:Math.round(r.height), fg:s.color, bg:s.backgroundColor, cr:__cr(s.color,s.backgroundColor), font:ts.fontSize, weight:ts.fontWeight}})'''))
print('focus at start:', js(d, 'return document.activeElement.outerHTML.slice(0,80)'))
# keyboard focus on button 2, then redraw
js(d, 'document.querySelector("[data-act=jtap][data-i=\\"2\\"]").focus()')
js(d, 'clearTimeout(jelly.timer); jellyGlow(); clearTimeout(jelly.timer); jellyDraw()')
print('focus after jellyDraw:', js(d, 'return document.activeElement.dataset.act + " " + document.activeElement.dataset.i'))
time.sleep(0.2); print('live:', js(d, 'return __live.slice(-3)'))
# keyboard keys for jelly?
before = js(d, 'return [jelly.hp, jelly.hearts]')
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
js(d, 'clearTimeout(jelly.timer); jelly.ph="glow"; jelly.c=0; jellyDraw()')
ActionChains(d).send_keys('1').perform(); time.sleep(0.1)
print('digit 1 key does anything:', before, js(d, 'return [jelly.hp, jelly.hearts]'))
ActionChains(d).send_keys(Keys.ARROW_LEFT).perform(); time.sleep(0.1)
print('ArrowLeft in jelly:', js(d, 'return [jelly.hp, jelly.hearts, jelly.ph]'))
# Enter on focused button works?
js(d, 'clearTimeout(jelly.timer); jelly.ph="glow"; jelly.c=2; jellyDraw(); document.querySelector("[data-act=jtap][data-i=\\"2\\"]").focus()')
ActionChains(d).send_keys(Keys.ENTER).perform(); time.sleep(0.1)
print('Enter on focused right button:', js(d, 'return [jelly.hp, jelly.hearts, jelly.ph]'), 'focus:', js(d, 'return document.activeElement.dataset.i'))
# early tap msg announced?
js(d, 'clearTimeout(jelly.timer); jelly.ph="idle"; __live=[]; jellyTap(0)'); time.sleep(0.2)
print('idle tap msg:', js(d, 'return document.querySelector("#jellyMsg").textContent'), 'live:', js(d, 'return __live'))
# speak log during play
js(d, '__said=[]; clearTimeout(jelly.timer); jellyGlow(); clearTimeout(jelly.timer); jellyTap((jelly.c+1)%4)'); time.sleep(0.2)
print('said on glow+hurt:', js(d, 'return __said'), 'live:', js(d, 'return __live.slice(-2)'))
shot(d, 'ax30-jelly-320')
js(d, 'closeModal()')

# ---- Mole
js(d, 'go("stickers")'); time.sleep(0.2)
click(d, '[data-act=gpick][data-g=mole]'); click(d, '[data-act=gstart][data-g=mole][data-l=hero]'); time.sleep(0.3)
print('MOLE holes:', js(d, 'return [...document.querySelectorAll(".mhole")].map(b=>{const r=b.getBoundingClientRect(); return [Math.round(r.width),Math.round(r.height)]})'))
print('focus at start:', js(d, 'return document.activeElement.getAttribute("aria-label")'))
js(d, 'document.querySelector("[data-act=mtap][data-i=\\"3\\"]").focus(); window.__el = document.activeElement')
js(d, 'clearTimeout(mole.timer); mole.ph="up"; mole.hole=1; mole.what="mole"; moleDraw(); clearTimeout(mole.timer)')
print('focus after moleDraw:', js(d, 'return document.activeElement.getAttribute("aria-label")'), 'same node?', js(d, 'return document.activeElement === __el'))
js(d, 'clearTimeout(mole.timer); mole.ph="up"; mole.hole=3; mole.what="mole"; moleDraw(); clearTimeout(mole.timer); document.querySelector("[data-act=mtap][data-i=\\"3\\"]").focus()')
ActionChains(d).send_keys(Keys.SPACE).perform(); time.sleep(0.15)
print('Space on focused hole:', js(d, 'return [mole.hp, mole.ph]'), 'focus:', js(d, 'return document.activeElement.getAttribute("aria-label")'))
js(d, 'clearTimeout(mole.timer); mole.ph="wait"; mole.hole=-1; moleDraw(); clearTimeout(mole.timer)')
ActionChains(d).send_keys('2').perform(); time.sleep(0.1)
print('digit key in mole:', js(d, 'return [mole.hp, mole.hearts]'))
js(d, 'document.body.classList.add("night")')
print('night hole border vs stage:', js(d, 'const h=getComputedStyle(document.querySelector(".mhole")), s=getComputedStyle(document.querySelector(".mstage")); return [h.borderTopColor, h.backgroundColor, s.backgroundColor, __cr(h.borderTopColor, s.backgroundColor), __cr(h.backgroundColor, s.backgroundColor)]'))
print('day hole vs stage:', js(d, 'document.body.classList.remove("night"); const h=getComputedStyle(document.querySelector(".mhole")), s=getComputedStyle(document.querySelector(".mstage")); return [__cr(h.borderTopColor, s.backgroundColor), __cr(h.backgroundColor, s.backgroundColor)]'))
shot(d, 'ax30-mole-320')
js(d, 'closeModal()')
print('errs', errs(d))
