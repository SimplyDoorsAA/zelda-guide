import os, subprocess, time, socket, sys
from selenium import webdriver
from selenium.webdriver.webkitgtk.options import Options
from selenium.webdriver.webkitgtk.service import Service
ROOT = os.environ.get('APPROOT', '/home/user/snap-main')
PORT = int(os.environ.get('PORT', '8765'))
def serve():
    s = socket.socket()
    if s.connect_ex(('127.0.0.1', PORT)) == 0: s.close(); return None
    s.close()
    p = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1); return p
def xvfb():
    if os.environ.get('DISPLAY'): return None
    if os.path.exists('/tmp/.X11-unix/X99'): os.environ['DISPLAY']=':99'; return None
    p = subprocess.Popen(['Xvfb', ':99', '-screen', '0', '2000x1600x24'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.environ['DISPLAY'] = ':99'; time.sleep(1); return p
def driver(w=390, h=844):
    o = Options(); o.binary_location = '/usr/bin/MiniBrowser' if os.path.exists('/usr/bin/MiniBrowser') else None
    o = Options()
    d = webdriver.WebKitGTK(options=o, service=Service('/usr/bin/WebKitWebDriver'))
    d.set_window_size(w, h)
    return d
URL = f'http://localhost:{PORT}/'
