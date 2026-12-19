"""Checks map labels and markers don't overlap or fall outside the map."""
import subprocess, sys, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8766','--bind','127.0.0.1'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width':1100,'height':900})
    pg.goto('http://localhost:8766/'); pg.wait_for_selector('#nowTitle')
    pg.evaluate("setSetting('mode','parent')"); pg.click('[data-tab=map]'); pg.wait_for_selector('.mapwrap svg')
    res = pg.evaluate("""()=>{const svg=document.querySelector('.mapwrap svg');const vb=svg.viewBox.baseVal;
      const items=[];svg.querySelectorAll('.area-node').forEach(g=>{g.querySelectorAll('text,circle,rect').forEach(el=>{const bb=el.getBBox();let x=bb.x,y=bb.y,w=bb.width,h=bb.height;
        if(el.tagName==='rect'){const cx=x+w/2,cy=y+h/2,r=w*0.72;x=cx-r;y=cy-r;w=h=2*r;}
        items.push({id:g.dataset.area,kind:el.tagName,x,y,w,h})})});
      const hits=[];for(let i=0;i<items.length;i++)for(let j=i+1;j<items.length;j++){const a=items[i],b=items[j];if(a.id===b.id)continue;
        if(a.kind!=='text'&&b.kind!=='text')continue;
        if(a.x<b.x+b.w-2&&b.x<a.x+a.w-2&&a.y<b.y+b.h-2&&b.y<a.y+a.h-2)hits.push(a.id+':'+a.kind+' x '+b.id+':'+b.kind)}
      const out=items.filter(a=>a.x<vb.x||a.y<vb.y||a.x+a.w>vb.x+vb.width||a.y+a.h>vb.y+vb.height).map(a=>a.id+':'+a.kind);
      return {hits,out}}""")
    print('overlaps:', res['hits']); print('outside:', res['out'])
    pg.screenshot(path='tests/shots/map-desktop.png', full_page=True)
srv.terminate()
