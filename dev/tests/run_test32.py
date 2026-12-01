# Test 32: Instagram flyby video: speed control, length, MP4 made on the device (needs WebCodecs H.264, as in Chromium)
import subprocess, time, base64
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8832'],cwd='/home/claude/triven/dev',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':393,'height':850},device_scale_factor=2,is_mobile=True,has_touch=True)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__seedDb={profile:{privacy_set:true}};")
    pg.goto('http://localhost:8832/site/index.html#upload');pg.wait_for_timeout(1500)
    pg.set_input_files('#fileIn',['/home/claude/triven/dev/fixtures/run.fit']);pg.wait_for_timeout(5000)
    a=pg.evaluate("__db.activities[0].id"); pg.evaluate(f"location.hash='#a/{a}'");pg.wait_for_timeout(3500)
    print('VideoEncoder', pg.evaluate("typeof VideoEncoder"))
    pg.click('#actTools button:has-text("Instagram")'); pg.wait_for_timeout(2500)
    chip=pg.locator('button.chip:has-text("Flyby video")'); print('chip disabled', chip.is_disabled(), chip.get_attribute('title'))
    chip.click(); pg.wait_for_timeout(2500)
    print('panel', pg.locator('.igfb:not([hidden])').is_visible(), pg.locator('.igfb:not([hidden]) .note').inner_text(), 'speed', pg.locator('.igspval').inner_text())
    pg.locator('.igfb:not([hidden]) button:text-is("20×")').click(); pg.wait_for_timeout(200)
    print('at 20x', pg.locator('.igfb:not([hidden]) .note').inner_text())
    t=time.time(); pg.locator('.igfb:not([hidden]) button:has-text("Make video")').click()
    pg.wait_for_selector('#modalBody video', timeout=240000); print('made in', round(time.time()-t,1),'s')
    info=pg.evaluate("""async()=>{const v=document.querySelector('#modalBody video');await new Promise(r=>v.readyState>=1?r():v.onloadedmetadata=r);const a=document.querySelector('#modalBody a[download]');const blob=await (await fetch(a.href)).blob();return {dur:v.duration,w:v.videoWidth,h:v.videoHeight,name:a.download,size:blob.size,type:blob.type}}""")
    print(info)
    b64=pg.evaluate("""async()=>{const a=document.querySelector('#modalBody a[download]');const buf=await (await fetch(a.href)).arrayBuffer();let s='';const u=new Uint8Array(buf);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)}""")
    assert info['type']=='video/mp4' and info['w']==1080 and abs(info['dur']-123.6)<1, info
    assert not errs, errs; print('ALL PASSED')
finally: srv.terminate()
