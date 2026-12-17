import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(); pg.on("console", lambda m: print("console:", m.text[:200]) if m.type == "error" else None)
        await pg.goto("http://127.0.0.1:8791/harness.html"); await pg.wait_for_function("window.ready", timeout=30000)
        for name in sys.argv[1:]:
            import os, subprocess
            n = len(os.listdir("fr_" + name)); w, h = [int(x) for x in subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0","%s-sample.mp4" % name],capture_output=True,text=True).stdout.strip().split(",")]
            r = await pg.evaluate("extractFrames('fr_%s', %d, 30, %d, %d)" % (name, n, w, h))
            json.dump(r, open(name + ".json", "w"))
            print(name, len(r["f"]), "frames", sum(1 for f in r["f"] if f[1]), "with pose")
        await b.close()
asyncio.run(main())
