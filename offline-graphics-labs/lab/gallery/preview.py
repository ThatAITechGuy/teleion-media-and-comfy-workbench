"""Recheck local views with no remote requests. Optional browser testing only."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import urlsplit,unquote
from datetime import datetime, timezone
import hashlib
import json

p = Path(__file__).resolve().parent
artifact = p/'index.html'
shots = p/'captures'
shots.mkdir(exist_ok=True)

def fingerprint(f):
    return {'name':f.name, 'bytes':f.stat().st_size,
            'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}

evidence = {
    'checked':datetime.now(timezone.utc).date().isoformat(),
    'viewer':fingerprint(artifact),
    'images':[fingerprint(f) for f in sorted((p/'frames').glob('gallery-?.jpg'))],
    'sources':[fingerprint(p/n) for n in ('gallery.cpp','viewer.html','pack.py','render.sh','route_check.py','routes.csv')],
    'checks':[],
}
assert len(evidence['images']) == 5
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, timeout=160000,
        executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        args=['--disable-background-networking','--disable-sync'])
    errors, requests = [], []
    for name,w,fragment in [('wide',1340,''),('phone',390,'#canvas')]:
        context = b.new_context(offline=True,service_workers='block',
                                viewport={'width':w,'height':955},device_scale_factor=1)
        a = context.new_page()
        a.set_default_timeout(65000)
        cdp = context.new_cdp_session(a)
        cdp.send('Network.enable')
        cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
        a.on('pageerror',lambda err:errors.append(str(err)[:200]))
        a.on('request',lambda r:requests.append('network') if urlsplit(r.url).scheme in ('http','https') else None)

        def local_only(route):
            u = urlsplit(route.request.url)
            if u.scheme=='file' and unquote(u.path)==str(artifact):
                route.continue_()
            else:
                requests.append('non-local')
                route.abort()

        a.route('**/*',local_only)
        a.goto(artifact.as_uri()+fragment,timeout=120000)
        a.wait_for_selector('body[data-ready="true"]')
        a.wait_for_function('!dirty && visible.length===1')
        report = {'browser':'Google Chrome '+b.version+' headless',
                  'renderer':a.evaluate('engine.label'),'viewport':[w,955],
                  'http_cache':False,'offline':True,'service_workers':'blocked'}
        if 'WebGL' in report['renderer']:
            report['gpu'] = a.evaluate("""()=>{
                const g=canvas.getContext('webgl2'),d=g.getExtension('WEBGL_debug_renderer_info')
                return d?g.getParameter(d.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER)
            }""")
        print(name,report['renderer'],flush=True)

        def ready():
            a.wait_for_function('!dirty')

        def shot(k):
            a.screenshot(path=str(shots/f'house-{name}-{k}.jpg'),quality=90)

        def toward():
            a.locator('#aim').click()
            ready()

        def into(j):
            a.locator(f'button[data-to="{j}"]').click()
            ready()
            assert a.evaluate('room')==j

        assert a.evaluate('picsLoaded.map(x=>[x.naturalWidth,x.naturalHeight])')==[[3072,1536]]*5
        report['graph_counts'] = a.evaluate('Object.keys(modes).map(k=>score(k))')
        assert report['graph_counts']==[[8,5,5],[7,5,4],[0,1,1]]
        assert a.evaluate('innerWidth>=document.documentElement.scrollWidth')
        shot('start')
        a.locator('#view').focus()
        original = a.locator('#view').screenshot()
        a.keyboard.press('ArrowRight')
        ready()
        assert a.evaluate('Math.abs(yaw/rad-15)<.001')
        assert original!=a.locator('#view').screenshot()
        a.keyboard.press('Home')
        ready()
        report['keyboard_turn_degrees'] = 15
        into(1)
        shot('hall')
        toward()
        into(3)
        shot('sculpture')
        if 'WebGL' in report['renderer']:
            # Trigger a single supported loss in this test context only.
            report['restore'] = a.evaluate("""async () => {
              const gl = canvas.getContext('webgl2')
              const ext = gl.getExtension('WEBGL_lose_context')
              if (!ext) throw new Error('No WEBGL_lose_context extension')
              const read = () => {
                const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
                const bytes = new Uint8Array(w * h * 4)
                gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, bytes)
                return bytes
              }
              const original = read()
              const state = () => JSON.stringify([room, yaw, pitch, mode, travel])
              const prior = state()
              const report = await new Promise((resolve, reject) => {
                const timer = setTimeout(() => reject(new Error('Restore timeout')), 10000)
                canvas.addEventListener('webglcontextlost', ev => {
                  if (!ev.defaultPrevented) reject(new Error('Loss was not handled'))
                  else setTimeout(() => ext.restoreContext(), 80)
                }, {once:true})
                canvas.addEventListener('webglcontextrestored', () => {
                  requestAnimationFrame(() => requestAnimationFrame(() => {
                    const fresh = read()
                    const changed = original.reduce((n, v, i) => n + (fresh[i] !== v), 0)
                    clearTimeout(timer)
                    resolve({changed_bytes:changed, same_state:prior === state(),
                             compared:original.length, same_length:fresh.length === original.length,
                             gl_error:gl.getError()})
                  }))
                }, {once:true})
                ext.loseContext()
              })
              return report
            }""")
            check = report['restore']
            assert check['compared'] > 0 and check['same_length'] and check['same_state']
            assert check['changed_bytes'] == 0 and check['gl_error'] == 0
        toward()
        assert a.locator('#pins button').count()==0
        assert a.evaluate('()=>{go(1);return room}')==3
        report['blocked_return_stays_in_sculpture'] = True
        a.locator('[data-mode="all"]').click()
        ready()
        assert a.locator('#pins button:visible').count()==1
        into(1)
        toward()
        into(0)
        assert a.evaluate('travel')==[0,1,3,1,0]
        a.locator('#view').focus()
        a.keyboard.press('Home')
        ready()
        a.keyboard.press('Enter')
        ready()
        assert a.evaluate('room')==1
        a.locator('#left').click()
        ready()
        into(2)
        shot('reading')
        toward()
        into(1)
        a.locator('#left').click()
        ready()
        into(4)
        shot('north')
        toward()
        into(1)
        report['route_ids'] = a.evaluate('travel.slice()')
        assert report['route_ids']==[0,1,3,1,0,1,2,1,4,1]
        a.locator('[data-mode="hidden"]').click()
        a.locator('#reset').click()
        ready()
        report['hidden_links_at_start'] = a.locator('#pins button').count()
        assert report['hidden_links_at_start']==0
        assert a.locator('#both').inner_text()=='1/5'
        assert a.evaluate('room===0&&travel.length===1')
        assert a.evaluate('innerWidth>=document.documentElement.scrollWidth')
        print('Eight directed transitions, missing return and hidden links passed',name,flush=True)
        evidence['checks'].append(report)
        context.close()
    b.close()
assert not errors and not requests,(errors,requests)
evidence['external_requests']=len(requests)
evidence['page_errors']=len(errors)
(p/'evidence.json').write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+'\n')
print('No external requests or page errors.')
