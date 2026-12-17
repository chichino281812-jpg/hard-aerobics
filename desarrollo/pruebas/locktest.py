import asyncio, sys
sys.path.insert(0,'/home/claude/work')
from apptest import FAKE_SB
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
        cx = await b.new_context(viewport={"width":390,"height":844})
        await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
        pg = await cx.new_page(); errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://localhost:8790/biblioteca/#r=yoga-despertar"); await pg.wait_for_timeout(800)
        await pg.locator(".blk .btn.primary").first.click(); await pg.wait_for_timeout(600)
        md = "(() => { const m = navigator.mediaSession.metadata; return m ? [m.title, m.artist, m.album, m.artwork.map(a => a.src)] : null })()"
        print("timer:", await pg.evaluate(md), await pg.evaluate("navigator.mediaSession.playbackState"))
        await pg.locator(".timer .btn", has_text="Saltar").click(); await pg.wait_for_timeout(300)
        print("timer step2:", await pg.evaluate(md))
        await pg.locator(".timer .btn", has_text="Pausa").click(); await pg.wait_for_timeout(300)
        print("paused:", await pg.evaluate("navigator.mediaSession.playbackState"))
        await pg.locator(".timer .btn", has_text="Salir").click(); await pg.wait_for_timeout(300)
        print("after exit:", await pg.evaluate(md))
        await pg.goto("http://localhost:8790/correr/index.html?ses=w3-mar"); await pg.wait_for_timeout(1500)
        await pg.locator("#gpsbtn").click(); await pg.wait_for_timeout(300)
        await pg.locator("#start").click(); await pg.wait_for_timeout(1200)
        print("correr:", await pg.evaluate(md), await pg.evaluate("navigator.mediaSession.playbackState"))
        print("errs", errs)
        await b.close()
asyncio.run(main())
