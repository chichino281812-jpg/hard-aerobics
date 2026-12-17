import asyncio, json, sys
sys.path.insert(0, '/home/claude/work')
from apptest import FAKE_SB
from playwright.async_api import async_playwright

def fake_date(iso):
    return """
(function(){ var RD = Date; var off = new RD('%s').getTime() - RD.now();
 function D(a,b,c,d,e,f,g){ if (arguments.length===0) return new RD(RD.now()+off); if (arguments.length===1) return new RD(a); return new RD(a,b,c||1,d||0,e||0,f||0,g||0); }
 D.prototype = RD.prototype; D.now = function(){ return RD.now()+off; }; D.parse = RD.parse; D.UTC = RD.UTC; window.Date = D; })();
""" % iso

def seed():
    sys.path.insert(0, '/home/claude/work/migra')
    from data import dias, log, notas
    s = {}
    for k, v in dias.items(): s['plan/dias/' + k] = {'path': 'plan/dias/' + k, 'data': v}
    for k, v in log.items(): s['plan/log/' + k] = {'path': 'plan/log/' + k, 'data': v}
    return s

async def page_at(b, iso, url, db):
    cx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
    await cx.add_init_script(fake_date(iso))
    await cx.add_init_script("localStorage.setItem('fakesess', JSON.stringify({user:{id:'u1',email:'hugo@example.com',user_metadata:{}}})); if(!localStorage.getItem('fakedb')) localStorage.setItem('fakedb', %s);" % json.dumps(json.dumps(db)))
    pg = await cx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    await pg.goto("http://localhost:8790/" + url); await pg.wait_for_timeout(2200)
    return cx, pg, errs

async def main():
    db = seed()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        # 1. fiestas monday: tests day
        cx, pg, errs = await page_at(b, '2026-12-28T10:00:00', '', db)
        print('hero:', await pg.locator('.hero .fase').inner_text(), '|', await pg.locator('#today').inner_text())
        await pg.screenshot(path='p2-home-fz.png')
        await pg.locator('#today .t-go').click(); await pg.wait_for_timeout(600)
        await pg.screenshot(path='p2-test.png', full_page=True)
        print('test card:', (await pg.locator('.tests').inner_text())[:600])
        await pg.locator('#back').click(); await pg.wait_for_timeout(300)
        await pg.locator('.tabs button[data-tab=plan]').click(); await pg.wait_for_timeout(500)
        await pg.screenshot(path='p2-plan-fz.png')
        print('errs1', errs); await cx.close()
        # 2. phase 2 week 1 monday: new ranges
        cx, pg, errs = await page_at(b, '2027-01-04T10:00:00', '', db)
        print('hero:', await pg.locator('.hero .fase').inner_text(), '|', (await pg.locator('#today').inner_text()).replace('\n', ' / '))
        await pg.locator('#today .t-go').click(); await pg.wait_for_timeout(600)
        metas = await pg.evaluate("Array.from(document.querySelectorAll('.card')).map(c => (c.querySelector('h3')||{}).textContent + ' :: ' + Array.from(c.querySelectorAll('.meta, .goal, .tgt, p')).map(x=>x.textContent).join(' | ').slice(0,260))")
        for m in metas: print('  ', m)
        await pg.screenshot(path='p2-w1lun.png', full_page=True)
        print('errs2', errs); await cx.close()
        # 3. thursday runs
        for iso, name in [('2027-01-14T07:00:00', 'fart'), ('2027-02-18T07:00:00', '800'), ('2027-03-04T07:00:00', 'tempo'), ('2027-03-25T07:00:00', '5k')]:
            cx, pg, errs = await page_at(b, iso, '', db)
            await pg.locator('#today .t-go').click(); await pg.wait_for_timeout(700)
            print(name, '|', (await pg.locator('.runcard').inner_text())[:700].replace('\n', ' / '))
            await pg.screenshot(path=f'p2-run-{name}.png', full_page=True)
            print('errs', name, errs); await cx.close()
        # 4. progress with phase picker
        cx, pg, errs = await page_at(b, '2027-02-01T10:00:00', '', db)
        await pg.locator('.tabs button[data-tab=avance]').click(); await pg.wait_for_timeout(600)
        print('picker:', await pg.locator('#phsel').inner_text(), '| tiles:', (await pg.locator('#ptiles').inner_text()).replace('\n', ' '))
        await pg.screenshot(path='p2-avance.png')
        await pg.locator('#phsel button', has_text='Fase 1').click(); await pg.wait_for_timeout(300)
        print('tiles f1:', (await pg.locator('#ptiles').inner_text()).replace('\n', ' '))
        await pg.locator('.tabs button[data-tab=plan]').click(); await pg.wait_for_timeout(500)
        await pg.screenshot(path='p2-plan-f2.png')
        print('errs4', errs); await cx.close()
        await b.close()
if __name__ == "__main__": asyncio.run(main())
