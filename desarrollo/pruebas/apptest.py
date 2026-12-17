import asyncio, json
from playwright.async_api import async_playwright
FAKE_SB = r"""
var supabase = (function(){
  var store = JSON.parse(localStorage.getItem('fakedb')||'{}');
  function save(){ localStorage.setItem('fakedb', JSON.stringify(store)); }
  var sess = JSON.parse(localStorage.getItem('fakesess')||'null'), cbs=[];
  function Q(){ this.f=[]; }
  Q.prototype.select=function(){return this;}; Q.prototype.order=function(){return this;};
  Q.prototype.like=function(c,v){ var pre=v.replace(/\\(.)/g,'$1').replace(/%$/,''); this.f.push(function(r){return r.path.indexOf(pre)===0;}); return this;};
  Q.prototype.eq=function(c,v){ this.f.push(function(r){return r[c]===v;}); this.eqv=v; return this;};
  Q.prototype.range=function(){ var self=this; return Promise.resolve({data:Object.values(store).filter(function(r){return self.f.every(function(f){return f(r);});}), error:null}); };
  Q.prototype.maybeSingle=function(){ var self=this; var m=Object.values(store).filter(function(r){return self.f.every(function(f){return f(r);});}); return Promise.resolve({data:m[0]||null,error:null}); };
  Q.prototype.upsert=function(row){ store[row.path]=row; save(); window.__writes=(window.__writes||[]).concat([row.path]); return Promise.resolve({error:null}); };
  Q.prototype.delete=function(){ var self=this; return {eq:function(c,v){ delete store[v]; save(); return Promise.resolve({error:null}); }}; };
  return { createClient: function(){ return {
    from: function(){ return new Q(); },
    auth: {
      getSession: function(){ return Promise.resolve({data:{session:sess}}); },
      onAuthStateChange: function(cb){ cbs.push(cb); },
      signInWithPassword: function(o){ sess={user:{id:'u1',email:o.email,user_metadata:{}}}; localStorage.setItem('fakesess',JSON.stringify(sess)); setTimeout(function(){cbs.forEach(function(c){c('SIGNED_IN',sess);});}); return Promise.resolve({data:{session:sess},error:null}); },
      signUp: function(){ return Promise.resolve({data:{session:null},error:null}); },
      signOut: function(){ sess=null; localStorage.removeItem('fakesess'); return Promise.resolve({}); },
      resetPasswordForEmail: function(){ return Promise.resolve({error:null}); },
      updateUser: function(){ return Promise.resolve({data:{},error:null}); }
    } }; } };
})();
"""
FAKE = """
(function(){ var RD = Date; var off = new RD('2026-12-08T10:00:00').getTime() - RD.now();
 function D(a,b,c,d,e,f,g){ if (arguments.length===0) return new RD(RD.now()+off); if (arguments.length===1) return new RD(a); return new RD(a,b,c||1,d||0,e||0,f||0,g||0); }
 D.prototype = RD.prototype; D.now = function(){ return RD.now()+off; }; D.parse = RD.parse; D.UTC = RD.UTC; window.Date = D; })();
"""
SEED = None
async def main():
    from sys import path; path.insert(0,'/home/claude/work/migra')
    from data import dias, log, notas
    seed = {}
    for k,v in dias.items(): seed['plan/dias/'+k]={'path':'plan/dias/'+k,'data':v}
    for k,v in log.items(): seed['plan/log/'+k]={'path':'plan/log/'+k,'data':v}
    for k,v in notas.items(): seed['plan/notas/'+k]={'path':'plan/notas/'+k,'data':v}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        cx = await b.new_context(viewport={"width":390,"height":844}, geolocation={"latitude":19.06,"longitude":-98.3}, permissions=["geolocation"])
        await cx.route("**/js/supabase.js", lambda r: r.fulfill(body=FAKE_SB, content_type="application/javascript"))
        await cx.add_init_script(FAKE)
        pg = await cx.new_page()
        errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:"+m.text) if m.type=="error" else None)
        await pg.goto("http://localhost:8790/"); await pg.wait_for_timeout(1500)
        await pg.evaluate("s => localStorage.setItem('fakedb', JSON.stringify(s))", seed)
        await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.screenshot(path="a-gate.png")
        await pg.locator(".ha-gate .ha-link", has_text="Crear cuenta").click(); await pg.wait_for_timeout(200)
        await pg.screenshot(path="a-signup.png")
        await pg.locator(".ha-gate .ha-link", has_text="Ya tengo cuenta").click()
        await pg.fill("#ha-email", "hugo@example.com"); await pg.fill("#ha-pass", "secreto123")
        await pg.locator(".ha-go").click(); await pg.wait_for_timeout(2500)
        print('gate gone:', await pg.locator(".ha-gate").count()==0)
        print('hoy:', (await pg.locator("#today h2").inner_text()), '| wk:', await pg.locator("#wk-cnt").inner_text())
        await pg.screenshot(path="a-home.png")
        await pg.locator('.tabs [data-tab="plan"]').click(); await pg.wait_for_timeout(300)
        print('done cells:', await pg.locator("#cal .cal-d.done").count())
        # open today's run (w2-mar) session
        await pg.locator('.tabs [data-tab="hoy"]').click(); await pg.locator(".t-go").click(); await pg.wait_for_timeout(800)
        href = await pg.locator("a.rt-go").get_attribute("href")
        print('gps link:', href)
        await pg.screenshot(path="a-run.png")
        await pg.locator('#back').click(); await pg.locator('.tabs [data-tab="guia"]').click(); await pg.wait_for_timeout(300)
        print('acct:', await pg.locator(".acct").inner_text())
        # GPS page
        await pg.goto("http://localhost:8790"+href); await pg.wait_for_timeout(2500)
        print('gps ses:', await pg.locator("#ses").input_value(), '| audio:', await pg.locator("#apre").inner_text())
        await pg.locator("#gpsbtn").click(); await pg.wait_for_timeout(800)
        await pg.locator("#start").click(); await pg.wait_for_timeout(1500)
        for i in range(1,16):
            await cx.set_geolocation({"latitude":19.06+i*0.00005,"longitude":-98.3,"accuracy":5}); await pg.wait_for_timeout(1000)
        # finish early via the Terminar confirm button
        btns = pg.locator("#rbtns button")
        names = await btns.all_inner_texts(); print('run btns:', names)
        t = pg.locator("#rbtns button", has_text="Terminar")
        await t.click(); await pg.wait_for_timeout(400)
        await pg.locator("#rbtns button", has_text="Toca otra vez").click(); await pg.wait_for_timeout(1500)
        print('sum note:', await pg.locator("#sacct").inner_text(), '| writes:', await pg.evaluate("window.__writes || []"))
        await pg.screenshot(path="a-sum.png")
        await pg.goto("http://localhost:8790/"); await pg.wait_for_timeout(2000)
        print('after run wk:', await pg.locator("#wk-cnt").inner_text())
        await pg.locator('.tabs [data-tab="guia"]').click(); await pg.locator("#salir").click(); await pg.wait_for_timeout(1500)
        print('gate after salir:', await pg.locator(".ha-gate").count())
        print(errs)
        await b.close()
if __name__=="__main__": asyncio.run(main())
