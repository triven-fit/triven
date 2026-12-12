# Test 36: the race predictor counts an effort run earlier today (it used to stop at midnight / the last weekly point).
# (was: Feed sidebar: clicking a past week's bar shows that week's days and numbers; "Back to this week" returns.
import os, subprocess, time, json, datetime, uuid
DEV=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8836'],cwd=DEV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
today=datetime.datetime.utcnow().replace(hour=8,minute=0,second=0,microsecond=0)
monday=today-datetime.timedelta(days=today.weekday())
acts=[]
def add(day, name, sport='run', secs=3600, dist=10000):
  aid='00000000-0000-4000-8000-%012d'%len(acts)
  acts.append({'id':aid,'owner':'u1','num':len(acts)+1,'name':name,'sport':sport,'start_time':day.strftime('%Y-%m-%dT%H:%M:%SZ'),'utc_offset_min':0,'distance_m':dist,'elapsed_s':secs,'moving_s':secs,'ascent_m':20,'visibility':'club','share':{},'source':'upload','summary':{'loadData':{'t':{sport:secs}}}})
old=add(datetime.datetime(2026,11,12,7),'Parkrun',dist=5000,secs=1560)
new=add(datetime.datetime(2026,12,12,7,30),'5k this morning',dist=5000,secs=1416)
bests=[{'id':str(uuid.uuid4()),'owner':'u1','activity_id':a['id'],'sport':'run','effort':'5 km','value':a['elapsed_s'],'achieved_at':a['start_time']} for a in acts]
fails=[]
def check(c,m):
  print(('  ok  ' if c else '  FAIL ')+m)
  if not c: fails.append(m)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1300,'height':1000}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("Date.now=(n=>()=>n)(Date.parse('2026-12-12T10:26:00Z'));")
    pg.add_init_script('window.__seedDb='+json.dumps({'profile':{'privacy_set':True,'handle':'carl'},'activities':acts,'best_efforts':bests})+';')
    pg.goto('http://localhost:8836/site/index.html#log'); pg.wait_for_timeout(3000)
    for span in ('6 months','1 year','2 years'):
      c=pg.locator('.card:has(h2:text-is("Race predictor"))')
      c.locator(f'button.chip:text-is("{span}")').click(); pg.wait_for_timeout(600)
      t=pg.locator('.card:has(h2:text-is("Race predictor"))').inner_text()
      five=t.split('5K')[1].split()[0] if '5K' in t else t[:80]
      check('23:36' in t, f'{span}: 5K prediction {five} (want 23:36)')
    check(not errs, 'no page errors '+str(errs))
finally: srv.terminate()
print('ALL PASSED' if not fails else 'FAILED: '+'; '.join(fails))
