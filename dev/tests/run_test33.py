# Test 33: in the training log month view, a week that runs over the month boundary shows the whole week in its bar.
# (was: Feed sidebar: clicking a past week's bar shows that week's days and numbers; "Back to this week" returns.
import os, subprocess, time, json, datetime
DEV=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8833'],cwd=DEV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
today=datetime.datetime.utcnow().replace(hour=8,minute=0,second=0,microsecond=0)
monday=today-datetime.timedelta(days=today.weekday())
acts=[]
def add(day, name, sport='run', secs=3600, dist=10000):
  aid='00000000-0000-4000-8000-%012d'%len(acts)
  acts.append({'id':aid,'owner':'u1','num':len(acts)+1,'name':name,'sport':sport,'start_time':day.strftime('%Y-%m-%dT%H:%M:%SZ'),'utc_offset_min':0,'distance_m':dist,'elapsed_s':secs,'moving_s':secs,'ascent_m':20,'visibility':'club','share':{},'source':'upload','summary':{'loadData':{'t':{sport:secs}}}})
add(datetime.datetime(2026,11,30,18),'Last night',dist=5000,secs=1800)
add(datetime.datetime(2026,12,1,5),'This morning',dist=6000,secs=2520)
fails=[]
def check(c,m):
  print(('  ok  ' if c else '  FAIL ')+m)
  if not c: fails.append(m)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1300,'height':1000}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("Date.now=(n=>()=>n)(Date.parse('2026-12-01T14:00:00Z'));")
    pg.add_init_script('window.__seedDb='+json.dumps({'profile':{'privacy_set':True,'handle':'carl'},'activities':acts})+';')
    pg.goto('http://localhost:8833/site/index.html#log'); pg.wait_for_timeout(2500)
    pg.locator('button:text-is("Month")').first.click(); pg.wait_for_timeout(800)
    lab=pg.evaluate("[...document.querySelectorAll('#volchart text')].map(t=>t.textContent).filter(Boolean).join(' | ')")
    tot=pg.locator('#totals').inner_text() if pg.locator('#totals').count() else ''
    print(' labels:',lab[:200])
    check('11.0' in lab or '11' in lab.split(' | '), 'week of 30 Nov shows 11 km in December view')
    check('6.0' in pg.locator('#view-log').inner_text()[:600] or '6.0' in tot, 'December totals still 6 km')
    check(not errs, 'no page errors '+str(errs))
finally: srv.terminate()
print('ALL PASSED' if not fails else 'FAILED: '+'; '.join(fails))
