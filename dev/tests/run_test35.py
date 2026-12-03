# Test 35: an indoor ride with no distance takes one typed in Edit (spread by power); a hand-logged Indoor row (metres).
import subprocess, time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8835'],cwd='/home/claude/triven/dev',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1200,'height':900}); errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__seedDb={profile:{privacy_set:true}};")
    pg.goto('http://localhost:8835/site/index.html#upload');pg.wait_for_timeout(1500)
    pg.set_input_files('#fileIn',['/home/claude/triven/dev/fixtures/indoor_ride.fit']);pg.wait_for_timeout(5000)
    a=pg.evaluate("__db.activities[0]"); print('imported:', a['name'], a['distance_m'], 'indoor', a['indoor'])
    pg.evaluate(f"location.hash='#a/{a['id']}'");pg.wait_for_timeout(3000)
    pg.click('#actTools button:has-text("Edit")');pg.wait_for_timeout(200); pg.click('#actEditMenu .dditem:has-text("Edit details")');pg.wait_for_timeout(800)
    row=pg.locator('#modalBody label.mf:has-text("Distance")').first; print('distance box visible', row.is_visible(), repr(row.inner_text()))
    assert 'null' not in row.inner_text(), row.inner_text()
    row.locator('input').fill('32.5'); pg.locator('#modalBody button:text-is("Save")').click(); pg.wait_for_timeout(5000)
    a=pg.evaluate("__db.activities[0]"); s=pg.evaluate("__db.activity_sections.filter(x=>x.activity_id===__db.activities[0].id)[0]")
    print('after:', a['distance_m'], 'section', s['distance_m'], round(s['avg_speed']*3.6,2),'km/h', 'distSet', a['summary'].get('distSet'))
    # manual indoor row
    pg.evaluate("location.hash='#upload'"); pg.wait_for_timeout(1200)
    m=pg.locator('button:has-text("Log without a file"), summary:has-text("Log without a file")').first
    if m.count(): m.click(); pg.wait_for_timeout(500)
    pg.locator('.chip:text-is("Indoor row")').click(); pg.wait_for_timeout(300)
    leg=pg.locator('.mleg').first; leg.locator('input[placeholder="h:mm:ss"]').fill('20:00'); leg.locator('input[type=number]').first.fill('5000')
    print('unit', leg.locator('span.muted').first.inner_text())
    pg.locator('button:has-text("Save activity")').click(); pg.wait_for_timeout(2500)
    r=pg.evaluate("__db.activities.find(x=>x.source==='manual')"); rs=pg.evaluate("__db.activity_sections.find(x=>x.activity_id===__db.activities.find(y=>y.source==='manual').id)")
    print('row:', r['name'], r['sport'], r['distance_m'], 'indoor', r['indoor'], '| section', rs['sport'], rs['summary'])
    assert a['distance_m']==32500 and r['distance_m']==5000 and rs['summary']['env']=='indoor_row' and not errs, errs
    print('ALL PASSED')
finally: srv.terminate()
