# Capturas del portal para la presentación Taukar
import threading,functools
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
D='/home/claude/deck-de-avistamiento';O='/home/claude/work/ppt/img/'
class Q(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',8795),functools.partial(Q,directory=D));threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_page(viewport={'width':1000,'height':1000},device_scale_factor=3)
  pg.goto('http://127.0.0.1:8795/index.html',wait_until='networkidle');pg.wait_for_timeout(1000)
  pg.add_style_tag(content='.iso .opciones{display:none}.dibujo{background:#fff!important}')
  d=pg.query_selector_all('.dibujo svg');d[0].screenshot(path=O+'planta.png');d[1].screenshot(path=O+'corte.png')
  pg.evaluate("window.dispatchEvent(new Event('resize'))");pg.wait_for_timeout(300)
  pg.query_selector('.iso-cuerpo').screenshot(path=O+'iso_sin.png')
  pg.evaluate("isoPon(1)");pg.wait_for_timeout(800)
  pg.query_selector('.iso-cuerpo').screenshot(path=O+'iso_bar.png')
  b.close()
