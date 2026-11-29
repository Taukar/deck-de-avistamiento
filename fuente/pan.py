import asyncio,threading,functools
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
class Q(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',8774),functools.partial(Q,directory='/home/claude/deck-de-avistamiento'));threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        pg=await b.new_page(viewport={"width":900,"height":800});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("http://localhost:8774/index.html",wait_until="networkidle");await pg.wait_for_timeout(2500)
        cv=await pg.query_selector('#modelo');await cv.scroll_into_view_if_needed();bb=await cv.bounding_box()
        cx,cy=bb['x']+bb['width']*0.75,bb['y']+bb['height']*0.4
        await pg.mouse.move(cx,cy)
        for i in range(8): await pg.mouse.wheel(0,-200);await pg.wait_for_timeout(100)
        await pg.wait_for_timeout(800);await cv.screenshot(path='pan1.png')
        await pg.mouse.move(bb['x']+bb['width']/2,bb['y']+bb['height']/2);await pg.mouse.down(button='middle');await pg.mouse.move(bb['x']+bb['width']/2+150,bb['y']+bb['height']/2,steps=10);await pg.mouse.up(button='middle')
        await pg.wait_for_timeout(800);await cv.screenshot(path='pan2.png');print(errs)
        await b.close()
asyncio.run(main())
