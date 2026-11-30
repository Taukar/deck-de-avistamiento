# Genera propuesta.pdf (carta) a partir del portal, con la versión sin baranda en el isométrico
import asyncio,threading,functools
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
D='/home/claude/deck-de-avistamiento'
class Q(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',8793),functools.partial(Q,directory=D));threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    pg=await b.new_page(viewport={"width":816,"height":1056})
    await pg.goto("http://127.0.0.1:8793/index.html",wait_until="networkidle");await pg.wait_for_timeout(1500)
    await pg.emulate_media(media="print");await pg.wait_for_timeout(500)
    await pg.evaluate("window.dispatchEvent(new Event('resize'))");await pg.wait_for_timeout(500)
    await pg.pdf(path=D+'/propuesta.pdf',format='Letter',print_background=True,margin={'top':'12mm','bottom':'12mm','left':'12mm','right':'12mm'})
    await b.close()
asyncio.run(main())
