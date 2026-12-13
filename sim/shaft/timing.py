import json,sys,time,re,subprocess,os,socket
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); PORT=8814; URL=f'http://localhost:{PORT}/shaft/'
HOOK="window.__t={get T(){return T},set blockT(v){blockT=v},set nextBell(v){nextBell=v},get gates(){return gates},get save(){return save},newSeed(){live.seed=null;save.seed=null},set buy(v){buy=v}};"
def page_src():
    s=open(ROOT+'/shaft/index.html',encoding='utf-8').read()
    for a,b in [("window.__vh={",HOOK+"window.__vh={"),("function draw(){","function draw(){if(window.__nodraw)return;"),("function auInit(){","function auInit(){return;")]:
        assert s.count(a)==1,a; s=s.replace(a,b)
    return s
def run(jobs,maxreal=900):
    try: socket.create_connection(('localhost',PORT),1).close()
    except Exception: subprocess.Popen(['python3','-m','http.server',str(PORT)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True); time.sleep(1)
    html=page_src()
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':640,'height':360})
        def h(r):
            u=r.request.url
            if u.rstrip('/')==URL.rstrip('/'): r.fulfill(status=200,content_type='text/html; charset=utf-8',body=html)
            elif u.startswith(f'http://localhost:{PORT}/'): r.continue_()
            else: r.abort()
        c.route(re.compile('.*'),h)
        for f in ('harness.js','timebot.js'): c.add_init_script(open(HERE+'/'+f).read())
        p=c.new_page(); p.on('pageerror',lambda e:print('PAGEERR',str(e)[:300],file=sys.stderr)); p.on('console',lambda m:m.type=='error' and 'bot' in m.text and print('CON',m.text[:300],file=sys.stderr))
        p.goto(URL); time.sleep(3); p.evaluate("document.getElementById('bStart').click()"); time.sleep(.5)
        p.evaluate("j=>__run.start(j)",jobs); t0=time.time()
        while not p.evaluate("__run.done") and time.time()-t0<maxreal: time.sleep(2)
        res=p.evaluate("__run.results"); b.close(); return res
if __name__=='__main__':
    jobs=[{'floor':f,'doors':1,'take':4} for f in range(1,11)]+[{'floor':10,'doors':1,'take':k} for k in (1,2,3)]+[{'floor':f,'doors':d} for f in (1,3,5,9) for d in (2,4)]
    res=run(jobs); json.dump(res,open(HERE+'/times.json','w'))
    for r in res: print(r['floor'],r['doors'],r.get('take'),r['kind'],'reach',r.get('reach'),'lad0',r.get('tLad0'),'end',r['tEnd'],'kg',round(r['kg'],1),'val',r['val'],'net',r['net'],r.get('base'))
