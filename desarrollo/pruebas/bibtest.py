import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
        cx = await b.new_context(viewport={"width":390,"height":844}, device_scale_factor=2)
        pg = await cx.new_page(); errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:"+m.text) if m.type=="error" else None)
        await pg.goto("http://localhost:8790/biblioteca/"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path="b1.png")
        await pg.fill(".search", "plan"); await pg.wait_for_timeout(300)
        print('search:', (await pg.locator('#view .list').first.inner_text())[:200].replace('\n',' / '))
        await pg.goto("http://localhost:8790/biblioteca/#d=yoga"); await pg.wait_for_timeout(800)
        await pg.screenshot(path="b2.png")
        await pg.goto("http://localhost:8790/biblioteca/#r=yoga-despertar"); await pg.wait_for_timeout(800)
        await pg.screenshot(path="b3.png", full_page=True)
        await pg.locator('.blk .btn.primary').click(); await pg.wait_for_timeout(1500)
        await pg.screenshot(path="b4.png")
        await pg.locator('.timer .btn', has_text='Saltar').click(); await pg.wait_for_timeout(500)
        await pg.screenshot(path="b5.png")
        await pg.locator('.timer .btn', has_text='Salir').click(); await pg.wait_for_timeout(300)
        await pg.goto("http://localhost:8790/biblioteca/#d=casa"); await pg.wait_for_timeout(600)
        await pg.locator('.tabs2 button', has_text='Ejercicios').click(); await pg.wait_for_timeout(300)
        await pg.locator('.row').nth(2).click(); await pg.wait_for_timeout(600)
        await pg.screenshot(path="b6.png")
        print('errs', errs)
        await b.close()
asyncio.run(main())
from PIL import Image
ims=[Image.open(f'b{i}.png').resize((390,844)) for i in [1,2,4,5,6]]
c=Image.new('RGB',(400*5,844),(150,150,150))
for i,im in enumerate(ims): c.paste(im,(i*400,0))
c.save('/tmp/bib.png')
