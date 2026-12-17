# Builds overlay.html and editor.html from the tool sources in dev/tools/, adding Triven's header, SEO tags and visit counter.
import re,sys,html,json
sys.path.insert(0,'dev/tools');from seo import SEO,CSS as ACSS
SRC={'overlay':('dev/tools/overlay-src.html','Overlay studio','Turn a GPX, TCX or FIT file into a stats overlay video: pace, heart rate, map and elevation over your own footage. Free, runs in your browser.','Turn an exercise file into a stats overlay video'),
     'editor':('dev/tools/editor-src.html','Activity file editor','Crop, join and split GPX, TCX and FIT activity files, then save as GPX, TCX or FIT. Free, runs in your browser, files never uploaded.','Crop, join and split GPX, TCX and FIT files')}
CSS='''<style>
.tvh{display:flex;align-items:center;gap:14px;flex-wrap:wrap;background:#141618;color:#e8eaeb;padding:8px 20px;font:600 14px Inter,system-ui,sans-serif}
.tvh a{color:inherit;text-decoration:none}.tvh .home{display:flex;align-items:center;gap:8px;font-weight:700;letter-spacing:.04em;font-size:16px}.tvh img{height:24px}
.tvh nav{display:flex;gap:14px;margin-left:auto;align-items:center;flex-wrap:wrap}.tvh nav a{opacity:.75}.tvh nav a:hover,.tvh nav a[aria-current]{opacity:1}
.tvh .open{background:#1f9d55;color:#fff;padding:6px 12px;border-radius:8px;opacity:1}
main{min-height:calc(100vh - 96px)!important}
'''+ACSS+'''
</style>'''
for key,(src,_t,_d,sub) in SRC.items():
    z=SEO[key];title=z['title'];desc=z['desc']
    s=open(src,encoding='utf-8').read()
    s=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',s,1)
    s=re.sub(r'<meta name="claude:search"[^>]*>',f'<meta name="description" content="{desc}">\n<link rel="canonical" href="https://triven.fit/{key}">\n<meta property="og:type" content="website"><meta property="og:site_name" content="Triven"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="https://triven.fit/{key}"><meta property="og:image" content="https://triven.fit/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">\n<link rel="icon" href="logo.svg">',s,1)
    s=s.replace('</style></head>','</style>'+CSS+'</head>',1)
    nav=f'<div class="tvh"><a class="home" href="/"><img src="logo.svg" alt="">TRIVEN</a><nav><a href="/overlay"{" aria-current=page" if key=="overlay" else ""}>Overlay studio</a><a href="/editor"{" aria-current=page" if key=="editor" else ""}>File editor</a><a href="/help">Help</a><a class="open" href="/">Open Triven</a></nav></div>\n'
    s=s.replace('<h1>GPX overlay studio</h1>','<h1>'+z['h1']+'</h1>')
    ld={'@context':'https://schema.org','@graph':[{'@type':'WebApplication','name':z['name'],'url':f'https://triven.fit/{key}','description':desc,'applicationCategory':'SportsApplication','operatingSystem':'Any (runs in a web browser)','browserRequirements':'Requires JavaScript','isAccessibleForFree':True,'offers':{'@type':'Offer','price':'0','priceCurrency':'GBP'},'featureList':z['features'],'publisher':{'@type':'Organization','name':'Triven','url':'https://triven.fit/'}},{'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in z['faq']]}]}
    s=s.replace('</head>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>\n</head>',1)
    s=s.replace('</main>','</main>\n<section class="about">'+z['about']+'</section>\n<footer class="tvf"><a href="/">Triven</a><a href="/overlay">Overlay studio</a><a href="/editor">File editor</a><a href="/help">Help</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a></footer>',1)
    s,n=re.subn(r'<header><claude-header>(.*?)</claude-header></header>',lambda m:nav+'<header><div class="hd">'+re.sub(r'^<div class="hd">|</div>$','',m.group(1))+'</div></header>',s,1)
    assert n==1,key
    cnt=f"<script>try{{var p='{key}',d=new Date().toISOString().slice(0,10),k='triven.seen.'+p;if(localStorage.getItem(k)!==d){{localStorage.setItem(k,d);fetch('https://ksubeokekwflqnmzsune.supabase.co/rest/v1/rpc/count_view',{{method:'POST',headers:{{apikey:'sb_publishable_gBU60hkphcU9T97Cn1Bvmw_QMIFFy3i','Content-Type':'application/json'}},body:JSON.stringify({{p_page:p}}),keepalive:true}}).catch(function(){{}})}}}}catch(e){{}}</script>\n"
    i=s.rindex('</body>');s=s[:i]+cnt+s[i:]
    open(f'{key}.html','w',encoding='utf-8').write(s)
    print(key,len(s))
