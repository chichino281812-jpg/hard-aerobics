import asyncio, json
from playwright.async_api import async_playwright
from apptest import FAKE_SB
U = "http://localhost:8790"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
        cx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
        pg = await cx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" and "404" not in m.text else None)
        # ---- biblioteca
        await pg.goto(U + "/biblioteca/"); await pg.wait_for_timeout(1000)
        await pg.locator("h2", has_text="Programas para mejorar").scroll_into_view_if_needed(); await pg.screenshot(path="p1.png")
        await pg.goto(U + "/biblioteca/#progs"); await pg.wait_for_timeout(500); await pg.screenshot(path="p2.png")
        print("progs rows", await pg.locator(".row").count())
        await pg.goto(U + "/biblioteca/#p=cal-dominada"); await pg.wait_for_timeout(500); await pg.screenshot(path="p3.png", full_page=True)
        await pg.goto(U + "/biblioteca/#p=box-8&s=3-1"); await pg.wait_for_timeout(500); await pg.screenshot(path="p4.png", full_page=True)
        await pg.locator(".blk .btn.primary").first.click(); await pg.wait_for_timeout(800); await pg.screenshot(path="p5.png")
        await pg.locator(".timer .btn", has_text="Salir").click()
        await pg.goto(U + "/biblioteca/#d=natacion"); await pg.wait_for_timeout(400)
        await pg.locator(".tabs2 button", has_text="Programas").click(); await pg.wait_for_timeout(300)
        print("natacion progs:", (await pg.locator("#view .list").inner_text()).replace("\n", " / "))
        # timer with no-photo exercise (flujo pilates has photos? use ballet)
        await pg.goto(U + "/biblioteca/#p=hiit-6&s=2-0"); await pg.wait_for_timeout(400)
        await pg.locator(".blk .btn.primary").first.click(); await pg.wait_for_timeout(500)
        await pg.locator(".timer .btn", has_text="Saltar").click(); await pg.wait_for_timeout(300)
        await pg.screenshot(path="p6.png")
        await pg.locator(".timer .btn", has_text="Salir").click()
        # ---- mi plan, sin plan, con sesión
        await pg.evaluate("localStorage.setItem('fakesess', JSON.stringify({user:{id:'u1',email:'a@b.c',user_metadata:{}}})); localStorage.removeItem('fakedb')")
        await pg.goto(U + "/mi-plan/#prog=cal-lagartijas"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path="m1.png")
        await pg.locator("button.go", has_text="Empezar este programa").click(); await pg.wait_for_timeout(500)
        await pg.locator("button.go", has_text="Sigue").click(); await pg.wait_for_timeout(500)
        await pg.fill("#pr-lag", "3"); await pg.fill("#pr-pla", "25")
        await pg.locator("button", has_text="Guardar resultados").click(); await pg.wait_for_timeout(400)
        await pg.screenshot(path="m2.png", full_page=True)
        print("after save:", await pg.locator(".btn.done").count(), "done buttons;", await pg.locator(".note.ok").first.inner_text())
        await pg.evaluate("location.hash='prog=cal-lagartijas&s=1-1'"); await pg.wait_for_timeout(400)
        await pg.locator("button", has_text="Terminé").click(); await pg.wait_for_timeout(500)
        print("after done hash:", await pg.evaluate("location.hash"), "| week chip:", await pg.locator(".chips .chip[aria-pressed=true]").first.inner_text())
        await pg.screenshot(path="m3.png", full_page=True)
        # mark everything but the final test, then do final test
        await pg.evaluate("""(function(){ var p=HA_P.byId['cal-lagartijas'], st=JSON.parse(localStorage.getItem('fakedb')||'{}');
          p.sem.forEach(function(w,wi){ w.s.forEach(function(s,i){ if (wi===p.sem.length-1 && i===w.s.length-1) return; var k='plan/proghecho/'+HA_P.key(p,wi+1,i); st[k]={path:k,data:{hecho:true}}; }); });
          localStorage.setItem('fakedb', JSON.stringify(st)); })()""")
        await pg.goto(U + "/mi-plan/"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path="m4.png")
        await pg.locator("button.go", has_text="Sigue").click(); await pg.wait_for_timeout(500)
        await pg.fill("#pr-lag", "14"); await pg.fill("#pr-pla", "60")
        await pg.locator("button", has_text="Guardar resultados").click(); await pg.wait_for_timeout(400)
        await pg.evaluate("location.hash='prog=cal-lagartijas'"); await pg.wait_for_timeout(500)
        await pg.screenshot(path="m5.png", full_page=True)
        print("avance:", (await pg.locator("section", has_text="Tu avance").inner_text()).replace("\n", " / ")[:400])
        # home sin plan
        await pg.evaluate("location.hash=''"); await pg.wait_for_timeout(500)
        await pg.screenshot(path="m6.png", full_page=True)
        # con plan: generar plan por reglas y perfil
        await pg.evaluate("""(function(){ var perfil={nombre:'Ana',edad:58,sexo:'mujer',obj:'condicion',enfoque:'parejo',disc:['natacion','yoga'],nada25:true,ballet:0,dias:3,min:30,eq:['alberca','tapete'],aero:2,fuerza:1,exp:1,salud:{q1:false,q2:false,q3:false,q4:false,q5:false,q6:false,q7:false},lesion:''};
          var pl=HA_REGLAS.generar(perfil); pl.id='t1'; var st=JSON.parse(localStorage.getItem('fakedb')||'{}');
          st['plan/miplan/actual']={path:'plan/miplan/actual',data:pl}; st['plan/miplan/perfil']={path:'plan/miplan/perfil',data:perfil}; localStorage.setItem('fakedb', JSON.stringify(st)); })()""")
        await pg.reload(); await pg.wait_for_timeout(1200)
        await pg.screenshot(path="m7.png", full_page=True)
        print("recos:", (await pg.locator("section", has_text="programas para ti").last.inner_text()).replace("\n", " / ")[:300])
        print("errs", errs)
        await b.close()
asyncio.run(main())
