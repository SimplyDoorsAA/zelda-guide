# Does the "Great job! / Undo" toast sit on top of the next "I did it!" button?
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
  for bn in ('chromium','webkit'):
    br=getattr(pw,bn).launch()
    for dev,vp in (('iphone',{'width':390,'height':844}),('iphone-se',{'width':375,'height':667}),('ipad',{'width':820,'height':1180}),('ipad-land',{'width':1180,'height':820})):
        pg=br.new_context(viewport=vp,service_workers='block',has_touch=True).new_page(); pg.goto('http://localhost:8771/'); pg.wait_for_selector('#nowTitle')
        hits=0; undone=0; n=12
        for i in range(n):
            pg.locator('button.did').click(); pg.wait_for_timeout(700)  # after smooth scroll
            r=pg.evaluate("""()=>{const b=document.querySelector('button.did');if(!b)return null;const r=b.getBoundingClientRect();const t=document.querySelector('.toast');const tr=t&&t.getBoundingClientRect();
              const vis=r.bottom>0&&r.top<innerHeight; const ov=tr&&!(tr.bottom<r.top||tr.top>r.bottom||tr.right<r.left||tr.left>r.right);
              const el=document.elementFromPoint(r.left+r.width/2, Math.min(r.top+r.height/2, innerHeight-1)); return {vis, ov, centreHits: el&&el.closest('.toast')?'TOAST':'ok'}}""")
            if r and r['vis'] and r['ov']: hits+=1
        print(bn, dev, f'"I did it!" visible and overlapped by toast after {hits}/{n} taps')
    br.close()
