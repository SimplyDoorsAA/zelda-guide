"""Check what overflows/clips in Journey at iPhone 200% zoom (195px CSS viewport)."""
import os, subprocess, sys, time, json, re
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
srv=subprocess.Popen([sys.executable,'-m','http.server','8773','--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={'width':195,'height':422}); pg.goto('http://127.0.0.1:8773/'); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('[data-tab=settings]').click()")
    q=pg.inner_text('.card p[style*="1.4em"]'); a,c=map(int,re.findall(r'\d+',q)[:2]); pg.fill('#gateIn',str(a*c)); pg.click('[data-act=gate]')
    pg.evaluate("document.querySelector('[data-tab=journey]').click()"); pg.wait_for_timeout(300)
    print(json.dumps(pg.evaluate("""()=>{const d=document.querySelector('details[open]'); const dr=d.getBoundingClientRect();
      return {detailsRight:Math.round(dr.right), items:[...d.querySelectorAll('.step > div > *')].filter(e=>e.getBoundingClientRect().right>dr.right+1).slice(0,6).map(e=>({tag:e.tagName,cls:e.className,right:Math.round(e.getBoundingClientRect().right),text:e.textContent.trim().slice(0,40)}))}}"""),indent=1))
    pg.screenshot(path=os.path.join(HERE,'shots','zoom-iphone-parent-journey-open.png'))
    b.close()
finally: srv.terminate()
