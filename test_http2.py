import asyncio, threading, http.server, socketserver, functools, json
from playwright.async_api import async_playwright
ROOT="/workspace/work/gh-stock-simulator"; PORT=8766
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def serve():
    with socketserver.TCPServer(("127.0.0.1",PORT), functools.partial(Q,directory=ROOT)) as h: h.serve_forever()
threading.Thread(target=serve,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":390,"height":844})
        errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        await pg.wait_for_timeout(1000)
        # badge state
        print("badges:", await pg.evaluate("()=>[...document.querySelectorAll('.badge,.src,.source-line,.price-badge')].map(e=>e.className+':'+e.innerText.trim()).slice(0,12)"))
        # find refresh-all button and click
        btn = pg.get_by_role("button", name="📥 전체 새로고침")
        print("btn count:", await btn.count())
        if await btn.count():
            await btn.first.click(); await pg.wait_for_timeout(15000)
        print("after badges:", await pg.evaluate("()=>[...document.querySelectorAll('.badge,.src,.source-line,.price-badge')].map(e=>e.className+':'+e.innerText.trim()).slice(0,12)"))
        print("status line:", await pg.evaluate("()=>{const e=document.querySelector('#status,.status,[id*=status]'); return e? e.innerText.slice(0,200):'none'}"))
        # tab switching
        for t in ["🧪 전략 백테스팅","📊 분석","📈 모의투자"]:
            loc = pg.get_by_role("button", name=t)
            if await loc.count(): await loc.first.click(); await pg.wait_for_timeout(400)
        print("pageerrors:", errs[:5])
        await pg.screenshot(path="/workspace/work/shot_http_after2.png")
        await b.close()
asyncio.run(main())
