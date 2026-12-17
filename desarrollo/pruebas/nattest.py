"""La app nativa vista desde la web: un puente falso (window.webkit.messageHandlers.ha) recibe los mensajes.
Comprueba el GPS por HA_APP.pos (puntos al momento y puntos atrasados), el estado para la Live Activity y el mensaje hoy."""
import asyncio, json, sys
sys.path.insert(0,'/home/claude/work')
from apptest import FAKE_SB, FAKE
from p2test import fake_date
from playwright.async_api import async_playwright
SALTO = """(function(){ var D0 = Date, sk = 0; function D(a,b,c,d,e,f,g){ if (arguments.length===0) return new D0(D0.now()+sk); if (arguments.length===1) return new D0(a); return new D0(a,b,c||1,d||0,e||0,f||0,g||0); }
 D.prototype = D0.prototype; D.now = function(){ return D0.now()+sk; }; D.parse = D0.parse; D.UTC = D0.UTC; window.Date = D; window.__salta = function (ms) { sk += ms; }; })();"""
PUENTE = """window.__nat = []; window.webkit = { messageHandlers: { ha: { postMessage: function (m) { window.__nat.push(JSON.parse(JSON.stringify(m))); } } } };"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
        cx = await b.new_context(viewport={"width":390,"height":844})
        await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
        await cx.add_init_script(FAKE + fake_date('2026-12-15T07:00:00') + SALTO + PUENTE)
        pg = await cx.new_page(); errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://localhost:8790/correr/index.html?ses=w3-mar"); await pg.wait_for_timeout(1500)
        await pg.locator("#gpsbtn").click(); await pg.wait_for_timeout(200)
        print("tras Activar GPS:", await pg.evaluate("window.__nat.map(m => m.tipo)"), "|", await pg.locator("#gpsst").text_content())
        await pg.locator("#start").click(); await pg.wait_for_timeout(1200)
        est = await pg.evaluate("window.__nat.filter(m => m.tipo === 'carrera.estado').slice(-1)[0].datos")
        print("estado:", {k: est[k] for k in ("sesion","fase","siguiente","pausada")}, "terminaEn en", round((est["terminaEn"] - await pg.evaluate("Date.now()"))/1000), "s; plan", [(x["n"], round((x["fin"]-est["terminaEn"])/1000) if x["fin"] else None) for x in est["plan"]][:6])
        print("nota:", await pg.locator("#rnote").text_content())
        # live points: 3 m/s north, one per second, 20 s
        r = await pg.evaluate("""() => { const t0 = Date.now() - 20000, out = []; let lat = 19.06;
            for (let i = 0; i <= 20; i++) { lat += 3 / 111320; out.push(HA_APP.pos([[lat, -98.3, 5, 2150, 4, t0 + i * 1000]])); }
            return [out[out.length - 1], __dbg.gps.pts.length, __dbg.gps.state]; }""")
        print("en vivo (60 m esperados):", r)
        # the phone was locked for 10 minutes: 600 points arrive together, each with its own time; 3 m/s → 1800 m
        r = await pg.evaluate("""() => { __salta(600000); const g = __dbg.gps, d0 = g.dist, now = Date.now(), lote = []; let lat = 19.06 + 21 * 3 / 111320;
            window.__say = 0;
            for (let i = 600; i >= 1; i--) { lat += 3 / 111320; lote.push([lat, -98.3, 6, 2150, 4, now - i * 1000]); }
            const res = HA_APP.pos(lote), rep = HA_APP.pos(lote);
            return { sumo: Math.round(g.dist - d0), res, repetido: Math.round(rep.dist - res.dist), splits: g.splits, total: Math.round(__dbg.st.acc + __dbg.st.clock.now()), ultimoPt: g.pts[g.pts.length - 1].map(Math.round), trk: g.trk.length }; }""")
        print("atrasados (1800 m esperados):", r)
        await pg.evaluate("document.querySelectorAll('#rbtns button').forEach(b => { if (b.textContent === 'Pausa') b.click(); })"); await pg.wait_for_timeout(200)
        est = await pg.evaluate("window.__nat.filter(m => m.tipo === 'carrera.estado').slice(-1)[0].datos")
        print("en pausa:", est["pausada"], est["terminaEn"], len(est["plan"]))
        tipos0 = len(await pg.evaluate("window.__nat"))
        await pg.evaluate("""() => { const b = [...document.querySelectorAll('#rbtns button')].find(b => /Terminar/.test(b.textContent)); b.click(); b.click(); }"""); await pg.wait_for_timeout(600)
        print("al terminar:", await pg.evaluate(f"window.__nat.slice({tipos0}).map(m => [m.tipo, m.tipo === 'carrera.fin' ? m.datos : null])"))
        # the owner's home: days for the widget
        pg2 = await cx.new_page(); pg2.on("pageerror", lambda e: errs.append(str(e)))
        await pg2.goto("http://localhost:8790/biblioteca/")
        await pg2.evaluate("localStorage.setItem('fakesess', JSON.stringify({user:{id:'u1',email:'chichino281812@gmail.com',user_metadata:{}}}))")
        await pg2.goto("http://localhost:8790/index.html"); await pg2.wait_for_timeout(3500)
        print("tipos en inicio:", await pg2.evaluate("window.__nat.map(m => m.tipo)"), await pg2.evaluate("location.pathname"))
        hoy = await pg2.evaluate("window.__nat.filter(m => m.tipo === 'hoy').slice(-1)[0]")
        print("hoy:", None if not hoy else (len(hoy["datos"]["dias"]), hoy["datos"]["dias"][:3]))
        print("google oculto:", await pg2.evaluate("!document.querySelector('.ha-gbtn iframe')"))
        print("errs", errs)
        await b.close()
if __name__ == "__main__": asyncio.run(main())
