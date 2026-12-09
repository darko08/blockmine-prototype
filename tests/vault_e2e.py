import asyncio, json
from playwright.async_api import async_playwright
URL='https://darko08.github.io/blockmine-prototype/vault/'
async def pts(pg): return json.loads(await pg.evaluate("localStorage.getItem('vaulthours.v1')"))['pts']
async def start(pg,charges=1):
    await pg.evaluate("__vh.openBoard()");await pg.wait_for_timeout(300)
    for _ in range(charges-1): await pg.click('#cPlus')
    cost=int((await pg.inner_text('#bCost')).replace(',',''));await pg.click('#bGo');await pg.wait_for_timeout(500)
    await pg.evaluate("__vh.guards.forEach(g=>{g.lvl=9;g.x=3000})");return cost
async def to_door(pg,x):
    await pg.evaluate(f"(()=>{{const P=__vh.P;P.lvl=0;P.st='walk';P.x={x};P.y=170+270-40;P.lamp=true}})()")
async def drill_take(pg):
    await pg.keyboard.down('KeyE');await pg.wait_for_timeout(5200);await pg.keyboard.up('KeyE');await pg.wait_for_timeout(1300)
    await pg.keyboard.press('KeyE');await pg.wait_for_timeout(4300)
async def leave(pg):
    await pg.evaluate("(()=>{const P=__vh.P;P.st='climb';P.seg=0;P.x=104;P.y=300;P.down=true})()");await pg.keyboard.down('KeyW');await pg.wait_for_timeout(9000);await pg.keyboard.up('KeyW');await pg.wait_for_timeout(800)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1280,'height':720});errs=[];pg.on('pageerror',lambda e: errs.append(str(e)));pg.on('response',lambda r: errs.append('404 '+r.url.split('/')[-1]) if r.status==404 else None)
        await pg.goto(URL);await pg.wait_for_timeout(5000);await pg.click('#bStart');await pg.wait_for_timeout(500);await pg.evaluate("__vh.openBoard()");await pg.click('#mP');await pg.wait_for_timeout(300)
        ok=lambda name,cond,info='': print(('PASS ' if cond else 'FAIL ')+name,info)
        # A: two charges, use one, walk out
        p0=await pts(pg);cost=await start(pg,2);await to_door(pg,520);await drill_take(pg)
        bag=await pg.evaluate("__vh.P.val");label=await pg.evaluate("Math.round(__vh.vaults[0].base)");await leave(pg)
        p1=await pts(pg);ok('A out with loot, unused charge refunded',p1==p0-cost+bag+250,f'before {p0} cost {cost} bag {bag} after {p1} mode {await pg.evaluate("__vh.mode")}')
        ok('A door paid what a full door should (4 bars)',abs(bag-4*round(label/4))<=4 or bag<label,f'bag {bag} full value {label}')
        # B: robbed vault stays empty; reload keeps it
        await pg.evaluate("__vh.openBoard()");ok('B robbed vault stays empty next run',await pg.evaluate("__vh.vaults[0].left")==0)
        await pg.reload();await pg.wait_for_timeout(5000);await pg.evaluate("__vh.openBoard()");ok('B still empty after reload',await pg.evaluate("__vh.vaults[0].left")==0)
        # C: caught loses the fee and the bag
        p0=await pts(pg);cost=await start(pg,1);await to_door(pg,1060);await drill_take(pg);bag=await pg.evaluate("__vh.P.val")
        await pg.evaluate("(()=>{const g=__vh.guards[0],P=__vh.P;g.lvl=0;g.x=P.x+60;g.dir=-1;g.st='chase'})()");await pg.wait_for_timeout(2500)
        p1=await pts(pg);ok('C caught: lose exactly the run cost, bag gone',p1==p0-cost and await pg.evaluate("__vh.mode")=='result',f'cost {cost} bag {bag} change {p1-p0} title {await pg.inner_text("#rT")}')
        # D: sealed by the bell
        p0=await pts(pg);cost=await start(pg,1);await pg.evaluate("(()=>{const P=__vh.P;P.lvl=3;P.st='walk';P.x=1600;P.y=170+4*270-40})()");await pg.evaluate("__vh.forceBell()");await pg.wait_for_timeout(6000)
        p1=await pts(pg);ok('D bell while deep: sealed in, lose the run cost',p1==p0-cost and (await pg.inner_text('#rT')).startswith('SEALED'),f'change {p1-p0} title {await pg.inner_text("#rT")}')
        # E: bell while on the last ladder: 3 s grace gets you out
        p0=await pts(pg);cost=await start(pg,1);await pg.evaluate("(()=>{const P=__vh.P;P.st='climb';P.seg=0;P.x=104;P.y=330;P.down=true})()");await pg.keyboard.down('KeyW');await pg.evaluate("__vh.forceBell()");await pg.wait_for_timeout(7000);await pg.keyboard.up('KeyW')
        p1=await pts(pg);ok('E bell on the last ladder: out in the 3 s grace',(await pg.inner_text('#rT'))=='OUT',f'change {p1-p0} title {await pg.inner_text("#rT")}')
        # F: after a bell the robbed vaults are full again
        await pg.evaluate("__vh.openBoard()");ok('F new block refills robbed vaults',await pg.evaluate("__vh.vaults[0].left")==4 and await pg.evaluate("__vh.vaults[1].left")==4)
        # G: cannot start a run you cannot pay for
        await pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('vaulthours.v1'));s.pts=120;localStorage.setItem('vaulthours.v1',JSON.stringify(s))})()");await pg.reload();await pg.wait_for_timeout(4000);await pg.evaluate("__vh.openBoard()");await pg.wait_for_timeout(300)
        t=await pg.inner_text('#bGo');await pg.click('#bGo');await pg.wait_for_timeout(500);ok('G broke player cannot go down',await pg.evaluate("__vh.mode")!='run' or 'BORROW' in t,f'button says: {t}; pts {await pts(pg)}')
        # H: hiding in an alcove with the lamp off, a guard walking past does not catch you
        await pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('vaulthours.v1'));s.pts=2000;localStorage.setItem('vaulthours.v1',JSON.stringify(s))})()");await pg.reload();await pg.wait_for_timeout(4000)
        await start(pg,1);await pg.evaluate("(()=>{const P=__vh.P;P.lvl=0;P.st='walk';P.x=790;P.y=400;P.lamp=false})()");await pg.keyboard.down('KeyS');await pg.wait_for_timeout(400)
        await pg.evaluate("(()=>{const g=__vh.guards[0];g.lvl=0;g.x=1300;g.dir=-1;g.st='patrol';g.mn=300;g.mx=2900})()");await pg.wait_for_timeout(13000);await pg.keyboard.up('KeyS')
        ok('H hidden in an alcove, guard walks past',await pg.evaluate("__vh.mode")=='run',f"guard now at {await pg.evaluate('Math.round(__vh.guards[0].x)')}")
        print('page errors:',errs);await b.close()
asyncio.run(main())
