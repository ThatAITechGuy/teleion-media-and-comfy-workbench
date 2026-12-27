from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
import json,subprocess as sp,os
os.chdir(Path(__file__).resolve().parent)
with sync_playwright()as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,timeout=125000,args=['--disable-background-networking'])
 errors=[];external=[]
 for w in (1180,380):
  a=b.new_page(viewport={'width':w,'height':950},offline=True,service_workers='block',accept_downloads=True)
  a.set_default_timeout(50000)
  a.on('pageerror',lambda e:errors.append(str(e)[:190]))
  a.on('request',lambda r:external.append('network')if r.url.startswith('http')else None)
  a.goto((Path.cwd()/'index.html').as_uri())
  assert a.evaluate('document.documentElement.scrollWidth<=innerWidth')
  a.screenshot(path='ui-'+str(w)+'.jpg',quality=90)
  before=a.evaluate('machine.c.toDataURL()')
  a.locator('#last').click()
  assert a.evaluate('machine.c.toDataURL()')==before
  a.locator('button[data-cut=hold]').click()
  assert a.evaluate('machine.c.toDataURL()')!=before
  a.locator('#near').click()
  a.wait_for_function('frame<32')
  a.locator('#go').click()
  a.locator('button[data-example="1"]').click()
  a.select_option('#mark','triangle')
  a.select_option('#palette','blue')
  a.locator('#frame').press('Home')
  assert a.evaluate('!playing&&frame===0')
  with a.expect_download()as d:a.locator('#recipe').click()
  s=json.loads(d.value.path().read_text());assert s['theme']=='blue'and s['title']=='FINAL CUT'and s['variant']=='hold'
  a.locator('#clear').click()
  a.locator('#pick').set_input_files({'name':'edit.json','mimeType':'application/json','buffer':json.dumps(s).encode()})
  a.wait_for_function('document.getElementById("message").textContent.includes("loaded.")')
  assert a.evaluate('options().theme')=='blue'
  a.locator('#pick').set_input_files({'name':'invalid.json','mimeType':'application/json','buffer':b'{"theme":"unknown"}'})
  a.wait_for_function('document.getElementById("message").textContent.includes("Choose a settings")')
  assert a.evaluate('options().theme')=='blue'
  with a.expect_download()as d:a.locator('#still').click()
  assert Image.open(d.value.path()).size==(720,1280)
  assert a.evaluate('machine.c.toDataURL()')!=before
  if w>500:
   print('recorder supported',a.evaluate('can'),flush=True)
   if a.evaluate('can'):
    with a.expect_download(timeout=40000)as d:a.locator('#rec').click()
    j=json.loads(sp.check_output(['ffprobe','-v','error','-count_packets','-show_streams','-show_format','-of','json',str(d.value.path())]))
    assert len(j['streams'])==1
    v=j['streams'][0]
    print('Browser WebM',v['codec_name'],v['nb_read_packets'],v['width'],v['height'],flush=True)
    assert v['width']==720 and v['height']==1280 and int(v['nb_read_packets'])>=48 and v['codec_name']=='vp8'
  a.locator('#clear').click()
  assert a.evaluate('machine.c.toDataURL()')==before
  assert a.evaluate('innerWidth>=document.documentElement.scrollWidth')
  print(w,'passed',flush=True)
  a.close()
 assert not errors and not external,(errors,external)
 b.close()
