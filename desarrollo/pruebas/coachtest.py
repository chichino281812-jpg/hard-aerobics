import asyncio, json, sys
sys.path.insert(0,'/home/claude/work')
from apptest import FAKE_SB
from p2test import fake_date
from gpsfeed2 import GEO
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
        cx = await b.new_context(viewport={"width":390,"height":844})
        await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
        await cx.add_init_script(fake_date('2026-12-15T07:00:00') + GEO)
        pg = await cx.new_page(); errs=[]; reqs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", lambda r: reqs.append(r.url) if "/clips/coach/" in r.url else None)
        # history: two easy runs with splits ~6:00/km
        hist = [{"ses":"w2-mar","name":"Carrera fácil","big":"35 min","f":"2026-12-08","t":2100,"d":5800,"splits":[365,360,358,362,360],"laps":[]},
                {"ses":"w1-mar","name":"Carrera fácil","big":"30 min","f":"2026-12-01","t":1800,"d":5000,"splits":[370,365,362,368,366],"laps":[]}]
        await pg.goto("http://localhost:8790/correr/index.html?ses=w3-mar")
        await pg.evaluate("h => localStorage.setItem('carrera.v1.hist', JSON.stringify(h))", hist)
        await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.locator("#gpsbtn").click(); await pg.wait_for_timeout(300)
        await pg.locator("#start").click(); await pg.wait_for_timeout(1000)
        print("toggles:", await pg.locator("#coachvoz").is_checked(), await pg.locator("#coachia").is_checked())
        out = await pg.evaluate("""() => { const d = window.__dbg, sp = [330, 345, 352, 349, 340, 360]; const r = [];
            for (let k = 1; k <= sp.length; k++) { d.gps.splits = sp.slice(0, k); r.push([k, sp[k-1], d.coachPick(k, sp[k-1])]); }
            return r; }""")
        for x in out: print(x)
        print("errs", errs)
        await b.close()
asyncio.run(main())
