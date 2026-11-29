import asyncio,threading,functools
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
class Q(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',8772),functools.partial(Q,directory='/home/claude/deck-de-avistamiento'))
threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        pg=await b.new_page(viewport={"width":390,"height":844})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("http://localhost:8772/index.html",wait_until="networkidle");await pg.wait_for_timeout(3000)
        await pg.click('button[data-opc="1"]');await pg.wait_for_timeout(1500)
        print('errores',errs,'ancho',await pg.evaluate("document.documentElement.scrollWidth"))
        await pg.screenshot(path="full.png",full_page=True)
        await b.close()
asyncio.run(main())
