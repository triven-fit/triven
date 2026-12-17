# Test 37: the two free tools pages (/overlay, /editor) load with Triven's header, and each one makes a file from sample data.
import os, subprocess, time
DEV=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8837'],cwd=DEV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
fails=[]
def check(c,m):
  print(('  ok  ' if c else '  FAIL ')+m)
  if not c: fails.append(m)
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for key in ('editor','overlay'):
      pg=b.new_page(viewport={'width':1300,'height':900},accept_downloads=True); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
      pg.route('**/fonts.googleapis.com/**',lambda r:r.abort()); pg.route('**/supabase.co/**',lambda r:r.fulfill(status=204,body=''))
      pg.goto(f'http://localhost:8837/site/{key}.html'); pg.wait_for_timeout(1500)
      check(pg.locator('.tvh .home').count()==1, f'{key}: Triven header')
      check(pg.locator(f'.tvh a[aria-current]').inner_text() in ('Overlay studio','File editor'), f'{key}: current tool marked')
      check('· Triven' in pg.title(), f'{key}: title "{pg.title()}"')
      check(pg.locator('link[rel=canonical]').get_attribute('href')==f'https://triven.fit/{key}', f'{key}: canonical')
      if key=='editor':
        pg.click('#sample'); pg.wait_for_timeout(800)
        check(pg.locator('.card').count()==2, 'editor: two sample files')
        with pg.expect_download() as d: pg.click('#save')
        path=d.value.path(); data=open(path,'rb').read()
        check(b'<gpx' in data[:400] and data.count(b'<trkpt')>4000, f'editor: joined GPX saved ({len(data)} bytes, {data.count(b"<trkpt")} points)')
      else:
        btns=pg.locator('button').all_inner_texts()
        samp=[t for t in btns if 'ample' in t]
        check(bool(samp), f'overlay: has a sample button ({samp[:1]})')
        if samp:
          pg.get_by_role('button',name=samp[0]).first.click(); pg.wait_for_timeout(1500)
          px=pg.evaluate("(()=>{const c=document.getElementById('cv');const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=40)if(d[i])n++;return n})()")
          check(px>50, f'overlay: preview draws ({px} painted samples)')
      pg.screenshot(path=f'/tmp/t37_{key}.png')
      check(not errs, f'{key}: no page errors {errs[:2]}')
      pg.close()
    b.close()
finally:
  srv.kill()
print('FAILED' if fails else 'PASSED', len(fails))
