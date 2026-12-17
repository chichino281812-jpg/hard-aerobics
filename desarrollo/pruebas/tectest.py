import asyncio, sys
from playwright.async_api import async_playwright
U = "http://localhost:8790"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
        cx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await cx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
        await pg.goto(U + "/tecnica/"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path="t1.png", full_page=True)
        for ej, vid in [("sentadilla", "squat"), ("lagartija", "pushup"), ("dominada", "pullup")][: int(sys.argv[1]) if len(sys.argv) > 1 else 3]:
            await pg.goto(U + "/tecnica/#ej=" + ej); await pg.wait_for_timeout(500)
            if ej == "sentadilla": await pg.screenshot(path="t2.png", full_page=True)
            async with pg.expect_file_chooser() as fc:
                await pg.locator("button", has_text="Analizar un video").click()
            ch = await fc.value; await ch.set_files("/home/claude/work/pose/vid/%s-sample.mp4" % vid)
            await pg.wait_for_timeout(8000); await pg.screenshot(path="t3-%s.png" % ej)
            await pg.wait_for_function("location.hash==='#reporte'", timeout=200000)
            await pg.wait_for_timeout(800)
            print(ej, (await pg.locator("h2.vt").inner_text()), "|", (await pg.locator(".stats").inner_text()).replace("\n", " "))
            await pg.screenshot(path="t4-%s.png" % ej, full_page=True)
        print("errs", errs[:8])
        await b.close()
asyncio.run(main())
