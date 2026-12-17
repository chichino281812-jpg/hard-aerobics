import asyncio, json, sys
sys.path.insert(0,'/home/claude/work')
from apptest import FAKE_SB, FAKE
import rutatest_data as RD
from playwright.async_api import async_playwright
GEO = """
(function(){ var cbs = {}, id = 0;
  var fake = { watchPosition: function(ok){ id++; cbs[id]=ok; return id; }, clearWatch: function(i){ delete cbs[i]; }, getCurrentPosition: function(ok){ ok({coords:{latitude:19.04,longitude:-98.2,accuracy:5,altitude:2150,altitudeAccuracy:8},timestamp:Date.now()}); } };
  try { Object.defineProperty(navigator, 'geolocation', { value: fake, configurable: true }); } catch(e) {}
  window.__feed = function(la, lo, alt, ts){ Object.keys(cbs).forEach(function(k){ cbs[k]({coords:{latitude:la,longitude:lo,accuracy:5,altitude:alt,altitudeAccuracy:8},timestamp:ts}); }); };
})();
"""
async def main():
    LEAF_JS=open('/tmp/leaf/package/dist/leaflet.js').read(); LEAF_CSS=open('/tmp/leaf/package/dist/leaflet.css').read()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
        cx = await b.new_context(viewport={"width":390,"height":844}, device_scale_factor=2)
        await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
        await cx.route("**/leaflet.min.js", lambda r: r.fulfill(body=LEAF_JS, content_type="application/javascript"))
        await cx.route("**/leaflet.min.css", lambda r: r.fulfill(body=LEAF_CSS, content_type="text/css"))
        await cx.route("https://tile.openstreetmap.org/**", lambda r: r.abort())
        await cx.add_init_script(FAKE + GEO)
        pg = await cx.new_page(); errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://localhost:8790/correr/index.html?ses=w2-mar"); await pg.wait_for_timeout(500)
        await pg.evaluate("localStorage.setItem('fakesess', JSON.stringify({user:{id:'u1',email:'hugo@example.com',user_metadata:{}}}))")
        await pg.reload(); await pg.wait_for_timeout(2000)
        await pg.locator("#gpsbtn").click(); await pg.wait_for_timeout(300)
        await pg.locator("#start").click(); await pg.wait_for_timeout(800)
        t0 = await pg.evaluate("Date.now()"); await pg.evaluate("window.__kmlog = []")
        for pt in RD.pts:
            await pg.evaluate("a => window.__feed(a[0], a[1], a[3], a[5])", pt + [t0 + pt[2]*1000])
        await pg.wait_for_timeout(500)
        print("dist on screen:", await pg.locator("#dist").inner_text(), "| km log:", await pg.evaluate("window.__kmlog"), "| chk:", await pg.locator("#kmvoz").is_checked())
        t = pg.locator("#rbtns button", has_text="Terminar"); await t.click(); await pg.locator("#rbtns button", has_text="Toca otra vez").click(); await pg.wait_for_timeout(2500)
        db = await pg.evaluate("JSON.parse(localStorage.getItem('fakedb'))")
        car = db.get('plan/carreras/w2-mar',{}).get('data'); ru = db.get('plan/rutas/w2-mar',{}).get('data')
        print('carreras:', {k:v for k,v in car.items() if k!='sp'} if car else None, '| sp:', car and car.get('sp'))
        print('ruta pts:', ru and len(ru['trk']), ru and ru['trk'][:2])
        print('sacct:', await pg.locator('#sacct').inner_text())
        await pg.screenshot(path="g1s.png", full_page=False)
        await pg.mouse.wheel(0, 700); await pg.wait_for_timeout(300); await pg.screenshot(path="g2s.png")
        print(errs)
        await b.close()
asyncio.run(main())
from PIL import Image
ims=[Image.open(n).resize((390,844)) for n in ['g1s.png','g2s.png']]
c=Image.new('RGB',(800,844),(150,150,150)); c.paste(ims[0],(0,0)); c.paste(ims[1],(410,0)); c.save('gS.png')
