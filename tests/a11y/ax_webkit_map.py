"""Dump WebKit's accessibility snapshot of the Map view to see whether map places are exposed (VoiceOver proxy)."""
import json, os, subprocess, sys, time
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
srv=subprocess.Popen([sys.executable,'-m','http.server','8773','--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as pw:
    for bt in (pw.webkit, pw.chromium):
      b=bt.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.goto('http://127.0.0.1:8773/'); pg.wait_for_timeout(500)
      pg.click('[data-tab=map]'); pg.wait_for_timeout(300)
      lines=pg.locator('#mapwrap').aria_snapshot().splitlines()
      print(bt.name, len(lines)); print('\n'.join(lines[:12]))
      b.close()
finally: srv.terminate()
