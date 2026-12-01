# Test 34: Instagram "Over my video": a 10 s clip with the flyby, and with map and stats, laid over it (MP4 out).
import subprocess, time, base64, sys
from playwright.sync_api import sync_playwright
import os
CLIP=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'fixtures','clip10s.mp4')
ok=[]
srv=subprocess.Popen(['python3','-m','http.server','8834'],cwd='/home/claude/triven/dev',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':393,'height':850},device_scale_factor=2,is_mobile=True,has_touch=True)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__seedDb={profile:{privacy_set:true}};")
    pg.goto('http://localhost:8834/site/index.html#upload');pg.wait_for_timeout(1500)
    pg.set_input_files('#fileIn',['/home/claude/triven/dev/fixtures/run.fit']);pg.wait_for_timeout(5000)
    a=pg.evaluate("__db.activities[0].id"); pg.evaluate(f"location.hash='#a/{a}'");pg.wait_for_timeout(3500)
    for MODE in ('flyby','map'):
      pg.keyboard.press('Escape'); pg.wait_for_timeout(500); pg.evaluate(f"location.hash='#a/{a}'"); pg.wait_for_timeout(3000)
      pg.click('#actTools button:has-text("Instagram")'); pg.wait_for_timeout(2000)
      pg.locator('button.chip:has-text("Over my video")').click(); pg.wait_for_timeout(1500)
      pg.set_input_files('.igfb input[type=file][accept="video/*"]', CLIP); pg.wait_for_timeout(4000)
      print('name:', pg.locator('.igfb:not([hidden]) .note').first.inner_text())
      if MODE=='map': pg.locator('.igfb:not([hidden]) button:has-text("Map and stats")').click(); pg.wait_for_timeout(2500)
      pg.screenshot(path=f'/tmp/ov_prev_{MODE}.png')
      t=time.time(); pg.locator('.igfb:not([hidden]) button:has-text("Make video")').click()
      try:
        pg.wait_for_selector('#modalBody video', timeout=180000); print('made in', round(time.time()-t,1),'s')
        b64=pg.evaluate("""async()=>{const a=document.querySelector('#modalBody a[download]');const buf=await (await fetch(a.href)).arrayBuffer();let s='';const u=new Uint8Array(buf);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return [a.download,btoa(s)]}""")
        print('file', b64[0]); ok.append(b64[0].endswith('-video.mp4') and len(b64[1])>100000)
      except Exception as e:
        ok.append(False); print('FAILED', pg.locator('#modalBody .igprev').inner_text()[:300])
    print('errors',errs); assert all(ok) and len(ok)==2 and not errs, (ok, errs); print('ALL PASSED')
finally: srv.terminate()
