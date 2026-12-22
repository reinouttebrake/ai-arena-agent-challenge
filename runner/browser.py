"""One disposable browser per candidate. Input and output use pipes only."""
import json, sys
from playwright.sync_api import sync_playwright

task=json.load(sys.stdin)
with sync_playwright() as pw:
    browser=pw.chromium.launch(args=['--disable-background-networking','--disable-dev-shm-usage'])
    result={}
    for mode in ('keyboard','touch'):
        mobile=mode=='touch'
        context=browser.new_context(has_touch=mobile,offline=True,service_workers='block',
            viewport=dict(width=360 if mobile else 1280,height=740 if mobile else 800))
        context.route('**/*',lambda route:route.abort())
        page=context.new_page()
        page.set_default_timeout(3000)
        errors=[]
        page.on('pageerror',lambda error:errors.append(True))
        page.clock.install()
        page.clock.pause_at(page.evaluate('Date.now()+1000')/1000)
        page.set_content("""<style>*{margin:0;border:0}iframe{width:100vw;height:100vh}</style>
        <iframe sandbox="allow-scripts"></iframe><script>
        const box=document.querySelector('iframe');window.trace=[];
        onmessage=e=>{if(e.source===box.contentWindow&&e.data?.pgi&&trace.length<60)trace.push(e.data)}
        </script>""")
        page.evaluate('html=>box.srcdoc=html', task['html'])
        page.frame_locator('iframe').locator('body').wait_for()
        page.evaluate('box.focus()')
        def press():
            if mobile: page.touchscreen.tap(155,350)
            else: page.keyboard.press('Space')
        def events():
            return page.evaluate('window.trace')
        scores=[]
        for offset in task['offsets']:
            before=len(events())
            press()
            page.evaluate('()=>new Promise(resolve=>{const c=new MessageChannel();c.port1.onmessage=()=>resolve(true);c.port2.postMessage(0)})')
            for delay in task['moves']:
                page.clock.run_for(max(1,delay+offset))
                if len(events())>before+1:break
                press()
                page.evaluate('()=>new Promise(resolve=>{const c=new MessageChannel();c.port1.onmessage=()=>resolve(true);c.port2.postMessage(0)})')
                if len(events())>before+1:break
            page.clock.run_for(2000)
            pair=events()[before:]
            if len(pair)!=2 or pair[0].get('pgi')!='start' or pair[1].get('pgi')!='end' or type(pair[1].get('won'))!=bool or pair[1].get('level')!=1:
                raise RuntimeError('Invalid event trace')
            scores.append(pair[1]['won'])
        if errors: raise RuntimeError('Browser errors')
        result[mode]=scores
        context.close()
    browser.close()
    print(json.dumps(result))
