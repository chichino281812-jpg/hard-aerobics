import asyncio
from playwright.async_api import async_playwright
from apptest import FAKE_SB, FAKE
U = "http://localhost:8790"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        cx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
        await cx.add_init_script(FAKE)
        pg = await cx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(U + "/biblioteca/")
        await pg.evaluate("localStorage.setItem('fakesess', JSON.stringify({user:{id:'u1',email:'chichino281812@gmail.com',user_metadata:{}}}))")
        await pg.goto(U + "/"); await pg.wait_for_timeout(2500)
        print("owner url:", pg.url)
        await pg.locator('.tabs [data-tab="libres"]').click(); await pg.wait_for_timeout(600)
        await pg.screenshot(path="h-libre.png", full_page=True)
        await pg.locator('.slab', has_text="Programas").click(); await pg.wait_for_timeout(1200)
        print("after tap:", pg.url)
        await pg.evaluate("localStorage.setItem('fakesess', JSON.stringify({user:{id:'u2',email:'otra@gmail.com',user_metadata:{}}}))")
        await pg.goto(U + "/"); await pg.wait_for_timeout(2500)
        print("other url:", pg.url)
        print("errs", errs)
        await b.close()
asyncio.run(main())
