import asyncio, os, threading, http.server, socketserver, functools, json
from playwright.async_api import async_playwright

ROOT = "/workspace/work/gh-stock-simulator"
PORT = 8765

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

def serve():
    handler = functools.partial(Q, directory=ROOT)
    with socketserver.TCPServer(("127.0.0.1", PORT), handler) as httpd:
        httpd.serve_forever()

threading.Thread(target=serve, daemon=True).start()

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("console", lambda m: errors.append(("console", m.type, m.text)) if m.type in ("error",) else None)
        page.on("pageerror", lambda e: errors.append(("pageerror", str(e))))
        await page.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        await page.wait_for_timeout(1500)
        title = await page.title()
        print("title:", title)
        banner_visible = await page.evaluate("() => { const b=document.querySelector('.nojs-banner, .banner-nojs, [class*=banner]'); if(!b) return 'no-banner-el'; const s=getComputedStyle(b); return s.display + '/' + s.visibility; }")
        print("banner:", banner_visible)
        body = await page.evaluate("() => document.body.innerText.slice(0, 400)")
        print("text head:", body.replace("\n", " | ")[:300])
        await page.screenshot(path=f"{ROOT}/../shot_http_mobile.png", full_page=False)
        # try live price button
        btn = page.get_by_role("button", name="전체 새로고침")
        print("refresh buttons:", await btn.count())
        if await btn.count():
            await btn.first.click()
            await page.wait_for_timeout(12000)
        text = await page.evaluate("() => document.body.innerText")
        for kw in ["실시간", "저장됨", "샘플"]:
            print(kw, "present:", kw in text)
        await page.screenshot(path=f"{ROOT}/../shot_http_mobile_after.png")
        print("errors:", json.dumps(errors, ensure_ascii=False)[:1200])
        await browser.close()

asyncio.run(main())
