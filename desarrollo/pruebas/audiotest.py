"""El sonido en la app: se inyecta el mismo guion que usa la app (Modelo.guionAudio) con un puente falso
y se revisa qué le llega a la parte nativa al tocar «Probar sonido» y durante una carrera."""
import asyncio, re, sys
sys.path.insert(0, '.')
from apptest import FAKE_SB, FAKE
from p2test import fake_date
from nattest import PUENTE
from playwright.async_api import async_playwright
GUION = open('../../ios/HardAerobics/Modelo.swift').read().split('guionAudio = """')[1].split('"""')[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        cx = await b.new_context(viewport={"width":390,"height":844})
        await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
        await cx.add_init_script(FAKE + fake_date('2026-12-17T07:00:00') + PUENTE + GUION)
        pg = await cx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://localhost:8790/correr/index.html?ses=w3-jue"); await pg.wait_for_timeout(2500)
        print("modo:", await pg.evaluate("document.querySelector('input[name=mode]:checked').value"), "| bufs al cargar:", await pg.evaluate("__nat.filter(m => m.tipo === 'audio.buf').length"))
        await pg.locator("#test").click(); await pg.wait_for_timeout(1500)
        ms = await pg.evaluate("__nat.filter(m => /^audio\\.(play|tono|stop)/.test(m.tipo)).map(m => [m.tipo, m.datos.id || m.datos.f || '', Math.round((m.datos.en || 0) * 10) / 10, m.datos.dur ? Math.round(m.datos.dur * 100) / 100 : '', m.datos.k])")
        print("probar sonido:", ms)
        print("pista:", await pg.locator("#thint").text_content())
        n0 = await pg.evaluate("__nat.length")
        await pg.locator("#test").click(); await pg.wait_for_timeout(300)
        print("al detener:", await pg.evaluate(f"__nat.slice({n0}).map(m => [m.tipo, m.datos.k])"))
        n0 = await pg.evaluate("__nat.length")
        await pg.locator("#start").click(); await pg.wait_for_timeout(2500)
        ms = await pg.evaluate(f"__nat.slice({n0}).filter(m => /^audio\\.(play|tono)/.test(m.tipo)).map(m => [m.tipo.slice(6), Math.round(m.datos.en)])")
        print("carrera, sonidos programados:", len(ms), ms[:14])
        print("aviso de sonido bloqueado visible:", await pg.locator("#awarn").is_visible())
        b64 = await pg.evaluate("__nat.filter(m => m.tipo === 'audio.buf').map(m => m.datos.b64.length)")
        print("clips enviados:", len(b64), "bytes b64:", sum(b64), "| cabecera del primero:", await pg.evaluate("atob(__nat.find(m => m.tipo === 'audio.buf').datos.b64.slice(0, 16)).slice(4, 8)"))
        print("errs", errs)
        await b.close()
if __name__ == "__main__": asyncio.run(main())
