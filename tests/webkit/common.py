import sys, os, json, time
sys.path.insert(0, '/home/user/harness')
os.environ['PORT'] = '8767'
from wk import *
from selenium.webdriver.common.by import By
U = 'http://localhost:8767/'
SH = '/home/user/harness/mine/shots'; os.makedirs(SH, exist_ok=True)
results = []
def ok(name, cond, info=''):
    results.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(info)), flush=True)
def phone(w=390, h=844):
    xvfb(); d = driver(1000, 1000); d.get(U + '_frame.html?w=%d&h=%d' % (w, h)); time.sleep(1.5)
    d.switch_to.frame(d.find_element(By.TAG_NAME, 'iframe')); wait(d, '#nowTitle, .now h2'); return d
def big(w=1180, h=820):
    xvfb(); d = driver(w, h); d.get(U); time.sleep(1.5); wait(d, '#nowTitle, .now h2'); return d
def wait(d, sel, t=8):
    end = time.time() + t
    while time.time() < end:
        if d.execute_script('return !!document.querySelector(arguments[0])', sel): return True
        time.sleep(0.15)
    return False
def js(d, code, *a): return d.execute_script(code, *a)
def click(d, sel): js(d, 'const e=document.querySelector(arguments[0]); if(!e) throw new Error("no "+arguments[0]); e.click()', sel); time.sleep(0.25)
def shot(d, name):
    try:
        d.switch_to.default_content(); fr = d.find_elements(By.TAG_NAME, 'iframe')
        d.save_screenshot(f'{SH}/{name}.png')
        if fr:
            r = js(d, 'const r=arguments[0].getBoundingClientRect(); return [r.left,r.top,r.width,r.height]', fr[0])
            from PIL import Image
            im = Image.open(f'{SH}/{name}.png'); im.crop((int(r[0]), int(r[1]), int(r[0]+r[2]), int(r[1]+r[3]))).save(f'{SH}/{name}.png')
            d.switch_to.frame(fr[0])
    except Exception as e: print('shot fail', e)
def errs(d): return js(d, 'return window.__errs || []')
def summary():
    f = [n for n, c in results if not c]; print(f'\n{len(results)-len(f)}/{len(results)} passed'); [print(' FAIL', x) for x in f]
