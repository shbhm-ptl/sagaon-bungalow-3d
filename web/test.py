import sys,time,glob,os;from playwright.sync_api import sync_playwright
ids=sys.argv[2].split(',');W,H,dpr,mob=(390,780,2,True) if sys.argv[1]=='m' else (1280,720,1,False)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
    c=b.new_context(viewport={'width':W,'height':H},device_scale_factor=dpr,has_touch=mob,is_mobile=mob);g=c.new_page();g.on('console',lambda m:print('LOG',m.type,m.text[:700]) if m.type in('error','warning') and 'ReadPixels' not in m.text else None);g.on('pageerror',lambda e:print('ERR',str(e)[:900]))
    g.add_init_script('window.TEST=1');t=time.time();g.goto('file://'+max(glob.glob(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/out/Sagaon_Bungalow_*.html'),key=os.path.getmtime));g.wait_for_function("document.body.dataset.ready||document.querySelector('#load')?.textContent.startsWith('This page needs')",timeout=200000);print('ready',round(time.time()-t,1))
    for i in ids:
        if i=='out':g.evaluate("APP.out()");g.wait_for_timeout(4000);g.evaluate("APP.draw()")
        elif i in('home','roof'):g.evaluate(f"APP.{i}()");g.wait_for_timeout(4000);g.evaluate("APP.draw()")
        else:
            g.evaluate(f"APP.enter('{i}')");g.wait_for_function("document.body.classList.contains('in')&&!document.querySelector('#veil').classList.contains('on')",timeout=200000);g.evaluate("APP.draw()")
        g.wait_for_timeout(500);g.screenshot(path=f'/tmp/look/w/w_{sys.argv[1]}_{i}.png',timeout=200000);print(i,round(time.time()-t,1))
    b.close()
