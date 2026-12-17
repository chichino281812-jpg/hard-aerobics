import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream", "--use-file-for-fake-video-capture=/home/claude/work/pose/squat.mjpeg"])
        cx = await b.new_context(viewport={"width": 390, "height": 844}, permissions=["camera"])
        pg = await cx.new_page(); errs = []; clips = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", lambda r: clips.append(r.url.split("/")[-1]) if "/clips/coach/" in r.url else None)
        await pg.goto("http://localhost:8790/tecnica/#ej=sentadilla"); await pg.wait_for_timeout(600)
        await pg.locator("button.go", has_text="Empezar con la cámara").click()
        for i in range(8):
            await pg.wait_for_timeout(5000)
            print(i, await pg.locator("#c-st").inner_text(), "| reps", await pg.locator("#c-n").inner_text(), "|", await pg.locator("#c-l").inner_text(), await pg.locator("#c-f").inner_text())
            if i == 3: await pg.screenshot(path="live.png")
        await pg.locator("#c-end").click(); await pg.wait_for_timeout(1500)
        print("report:", await pg.locator("h2.vt").inner_text(), await pg.evaluate("location.hash"))
        print("clips requested:", len(clips), sorted(set(clips))[:12])
        print("errs", errs)
        await b.close()
asyncio.run(main())
