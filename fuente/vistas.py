import asyncio,threading,functools,shutil,sys
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
B='/home/claude/work/vis/'
shutil.rmtree(B,ignore_errors=True);shutil.copytree('/home/claude/deck-de-avistamiento',B,ignore=shutil.ignore_patterns('.git'))
html=open(B+'index.html').read()
VS={'iso':("{az:-0.70,el:0.42,dist:9.5,t:[1.25,0.4,1.0]}",0),'lat':("{az:-1.5708,el:0.08,dist:6.5,t:[1.25,0.6,1.0]}",0),'lot':("{az:-0.62,el:0.50,dist:20,t:[1.25,-0.3,0.5]}",1),'bajo':("{az:-2.3,el:0.25,dist:4.0,t:[1.25,0.6,1.0]}",0)}
for k,(v,o) in VS.items(): open(B+k+'.html','w').write(html.replace("var C={az:-0.70,el:0.42,dist:9.5,t:[1.25,0.4,1.0]}","var C="+v))
class Q(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',8773),functools.partial(Q,directory=B));threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        for k,(v,o) in VS.items():
            pg=await b.new_page(viewport={"width":700,"height":560})
            errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto("http://localhost:8773/%s.html"%k,wait_until="networkidle");await pg.wait_for_timeout(2500)
            if o: await pg.click('button[data-opc="1"]');await pg.wait_for_timeout(1500)
            cv=await pg.query_selector('#modelo');await cv.screenshot(path='/home/claude/work/v_%s.png'%k);print(k,errs)
        await b.close()
asyncio.run(main())
