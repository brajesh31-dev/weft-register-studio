from pathlib import Path
from html import escape
from urllib.parse import urlparse
import argparse,json,hashlib
ROOT=Path(__file__).resolve().parents[1];D=json.loads((ROOT/'src/content.json').read_text());BASE=D['base'];P=urlparse(BASE).path;STUDIES=D['studies'];E=lambda v:escape(str(v),quote=True)
def url(r=''):return P+r
def digest(data):return hashlib.sha256(data).hexdigest()
def runtime_assets():
 model=(ROOT/'src/model.mjs').read_bytes();style=(ROOT/'src/style.css').read_bytes();source=(ROOT/'src/app.mjs').read_text()
 assert source.count("from './model.mjs'")==1
 app=source.replace("from './model.mjs'","from './model.mjs?v="+digest(model)+"'").encode()
 return {'model.mjs':model,'style.css':style,'app.mjs':app}
ASSETS=runtime_assets()
def versioned(name):return url('assets/'+name)+'?v='+digest(ASSETS[name])

def img(name,alt):return f'<img src="{url("assets/"+name+".svg")}" width="1200" height="900" alt="{E(alt)}">'
def page(r,title,desc,body,section='',missing=False):
 links=''.join(f'<a href="{url(path)}"'+(' aria-current="page"' if section==key else '')+f'>{label}</a>' for key,path,label in [('home','','Studio'),('studies','studies/','Studies'),('bench','bench/','Crossing draft'),('about','about/','About')]);canon='<meta name="robots" content="noindex">' if missing else f'<link rel="canonical" href="{BASE+r}"><meta property="og:url" content="{BASE+r}">'
 return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)} — Weft Register</title><meta name="description" content="{E(desc)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta name="theme-color" content="#eee7d8"><meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'none'; form-action 'none'; object-src 'none'; base-uri 'none'">{canon}<link rel="stylesheet" href="{versioned("style.css")}"><link rel="icon" href="{url("assets/favicon.svg")}"><script type="module" src="{versioned("app.mjs")}"></script></head><body><a class="skip" href="#main">Skip to content</a><header><a class="brand" href="{url()}">Weft Register<small>FICTIONAL TEXTILE STUDIES / 01</small></a><button class="menu" data-menu hidden aria-expanded="false" aria-controls="navigation">Menu</button><nav class="nav" data-nav id="navigation" aria-label="Primary">{links}</nav></header><main id="main" class="shell">{body}</main><footer><span>Fictional crossing studies — no production or textile specification.</span><a href="{url("privacy/")}">Privacy &amp; provenance</a></footer></body></html>'''
def mast(label,title,text):return f'<section class="mast"><span class="label">{E(label)}</span><h1>{E(title)}</h1><p>{E(text)}</p></section>'
def cards():return '<div class="studies">'+''.join(f'<a class="study" href="{url("studies/"+p["id"]+"/")}">{img(p["id"],"Original fictional crossing study "+p["title"])}<div><span class="label">{E(p["number"])} / {E(p["kind"])}</span><h2>{E(p["title"])}</h2><p>{E(p["summary"])}</p></div></a>' for p in STUDIES)+'</div>'
def bit(id,r,c):
 if id=='diagonal':return (r+c)%3!=0
 if id=='alternate':return (r+c)%2==0
 if id=='blocks':return (r<3)==(c<3)
 return r==0 or r==5 or c==0 or c==5
def ribbons(top,warp,weft):
 w=f'<rect x="14" y="0" width="32" height="60" rx="3" fill="{warp}"/><path d="M19 4V56" stroke="#f3e7cd" stroke-opacity=".22" stroke-width="3"/>'
 f=f'<rect x="0" y="14" width="60" height="32" rx="3" fill="{weft}"/><path d="M4 19H56" stroke="#f3e7cd" stroke-opacity=".22" stroke-width="3"/>'
 return f+w if top else w+f
def textile(id,warp='#30413B',weft='#AA4E35',size=6):
 return ''.join(f'<g transform="translate({c*60} {r*60})">{ribbons(bit(id,r%6,c%6),warp,weft)}</g>' for r in range(size) for c in range(size))
def plate(id,number,warp,weft,scale=1.8):
 return f'<rect width="1200" height="900" fill="#e2d5bd"/><rect x="105" y="85" width="990" height="730" fill="#f3e7cd" stroke="#9c8d75" stroke-width="3"/><g transform="translate({600-180*scale} {450-180*scale}) scale({scale})">{textile(id,warp,weft)}</g><text x="135" y="140" font-family="Georgia,serif" font-size="42" fill="#30413B">{number}</text><text x="1070" y="785" text-anchor="end" font-size="18" fill="#30413B">WEFT / GRAPHIC CROSSING</text>'
def art(a):
 a.mkdir(exist_ok=True)
 palettes=[('#30413B','#AA4E35'),('#74836A','#30413B'),('#AA4E35','#BC9454'),('#30413B','#BC9454')]
 for p,(warp,weft) in zip(STUDIES,palettes):(a/(p['id']+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900">{plate(p["id"],p["number"],warp,weft)}</svg>\n')
 (a/'macro.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900"><rect width="1200" height="900" fill="#e2d5bd"/><g transform="translate(160 125) scale(5.5)">'+ribbons(True,'#30413B','#AA4E35')+'</g><g transform="translate(580 420) scale(5.5)">'+ribbons(False,'#30413B','#AA4E35')+'</g><path d="M100 80H1100M100 820H1100" stroke="#9c8d75" stroke-width="4"/></svg>\n')
 (a/'repeat.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900"><rect width="1200" height="900" fill="#e2d5bd"/><g transform="translate(240 90)">'+textile('diagonal','#74836A','#AA4E35',12)+'</g></svg>\n')
 (a/'cover.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900"><rect width="1200" height="900" fill="#e2d5bd"/><g transform="translate(0 0) scale(.73)">'+plate('diagonal','01','#30413B','#AA4E35')+'</g><g transform="translate(810 150) rotate(5 160 120) scale(.30)">'+plate('blocks','03','#AA4E35','#BC9454')+'</g><g transform="translate(610 575) rotate(-3 220 150) scale(.44)">'+plate('alternate','02','#74836A','#30413B')+'</g></svg>\n')
 (a/'favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#e2d5bd"/><rect x="8" y="22" width="48" height="20" fill="#AA4E35"/><rect x="22" y="8" width="20" height="48" fill="#30413B"/></svg>\n')
def build(out):
 out.mkdir(exist_ok=True,parents=True);a=out/'assets';art(a)
 for name,data in ASSETS.items():(a/name).write_bytes(data)
 routes={}
 def put(r,title,desc,body,section='',missing=False):routes[r]=page(r,title,desc,body,section,missing)
 put('','Crossing, in quiet order','Fictional graphic textile-crossing research and local draft editor.',f'<section class="hero"><div class="hero-copy"><span class="label">WEFT REGISTER / GRAPHIC TEXTILE NOTES</span><h1>Crossing,<br>in quiet order.</h1><p>Four imagined crossing studies. Edit the 6×6 over/under matrix, change the two ribbon colors, and compare its repeated graphic field.</p><a class="action" href="{url("bench/")}">Open crossing draft →</a></div>{img("cover","Original collage of linen, charcoal and terracotta crossing illustrations")}</section><section class="strip"><h2>Four graphic studies</h2><span>01—04 / FICTIONAL TEXTILE RESEARCH</span></section>{cards()}','home')
 put('studies/','Crossing archive','Four original fictional graphic crossing studies.',mast('Archive / 01–04','The crossing register.','Each original geometric illustration uses layered ribbons and a binary over/under vocabulary, not a real textile or physical loom.')+cards(),'studies')
 for p in STUDIES:put('studies/'+p['id']+'/',p['title'],p['summary'],mast(p['number']+' / '+p['kind'],p['title']+'.',p['summary'])+f'<div class="detail">{img(p["id"],"Original fictional textile crossing "+p["title"])}<article class="prose"><h2>Graphic note</h2><p>{E(p["note"])}</p><a class="action" href="{url("bench/?draft="+p["id"])}">Edit this draft →</a></article></div>','studies')
 opts=''.join(f'<option value="{p["id"]}">{E(p["title"])}</option>' for p in STUDIES)
 colors=''.join(f'<option value="{id}">{title}</option>' for id,title in [('ink','Ink'),('terra','Terracotta'),('sage','Weathered sage'),('ochre','Ochre')])
 controls=f'<h2>Draft settings</h2><label for="draft">Graphic preset</label><select id="draft">{opts}</select><label for="warp">Warp ribbon color</label><select id="warp">{colors}</select><label for="weft">Weft ribbon color</label><select id="weft">{colors}</select><label class="checkbox" for="repeat">Repeat 2 × 2 <input type="checkbox" id="repeat"></label><div class="moves"><button type="button" data-invert>Invert crossings</button><button type="button" data-undo>Undo</button></div><button data-reset type="button">Reset draft</button><p class="control-note">Each cell chooses which graphic ribbon appears above the other: W is vertical warp, F is horizontal weft. This is an illustrative binary matrix, not a real loom plan.</p>'
 buttons=''.join(f'<button type="button" data-cell="{i}" aria-pressed="false" aria-label="Row {i//6+1}, column {i%6+1}">F</button>' for i in range(36))
 controls+=f'<section class="matrix"><h3>Editable 6 × 6 crossings</h3><div class="matrix-grid">{buttons}</div><p>W: warp above · F: weft above</p></section>'
 groups=''
 for r in range(12):
  for c in range(12):
   groups+=f'<g data-crossing data-row="{r}" data-col="{c}" data-active="{str(r<6 and c<6).lower()}" transform="translate({c*60} {r*60})"><rect data-warp-band x="14" y="0" width="32" height="60" rx="3" fill="#30413B"/><rect data-weft-band x="0" y="14" width="60" height="32" rx="3" fill="#AA4E35"/></g>'
 svg=f'<svg data-proof-svg viewBox="0 0 360 360" role="img" aria-label="Graphic interlacing draft with vertical warp and horizontal weft; editable state is listed in the native button grid"><rect width="720" height="720" fill="#e2d5bd"/>{groups}</svg>'
 receipts=''.join(f'<div><span>{label}</span><strong data-metric-{key}>—</strong></div>' for key,label in [('warp','Warp above'),('weft','Weft above'),('visible','Visible crossings'),('repeat','Repeat'),('undo','Undo steps')])
 put('bench/','Crossing draft','Local fictional six-by-six binary crossing editor and repeat.',mast('Draft / Local graphic lattice','Over, then under.','Choose an invented crossing matrix and two independent ribbon colors. Toggle cells, invert the matrix, show four exact repeated copies, or undo edits. This is graphic layering, not real loom or textile production.')+f'<noscript><p>JavaScript is required for this graphical draft; original studies remain readable.</p></noscript><section class="bench" data-bench hidden><div class="controls">{controls}</div><div class="view"><div class="view-head"><span>6 × 6 BINARY GRAPHIC DRAFT</span><span>NO PHYSICAL LOOM</span></div><div class="stage">{svg}</div><div class="details"><div class="receipts">{receipts}</div><p data-summary></p><p data-status role="status" aria-live="polite" class="status"></p></div></div></section>','bench')
 put('about/','Method','Fictional graphic crossing method.',mast('Method / Imagined research','Read the top ribbon.','Weft Register is an original fictional visual textile study, not a real textile designer, production or engineering tool.')+f'<div class="detail">{img("macro","Original enlarged drawing of two alternative graphic crossings")}<article class="prose"><h2>Binary crossing</h2><p>Every cell has vertical and horizontal ribbons. Boolean true means the vertical graphic ribbon is drawn last; false means horizontal last. Repeated view maps row and column modulo six to exactly the same matrix.</p><h2>Limits</h2><p>Graphics are abstract. No physical loom, yarn, yarn density, material, manufacturing, textile engineering or practical weaving instructions.</p></article></div><div class="detail">{img("repeat","Original repeated crossing drawing with four identical tiles")}<article class="prose"><h2>Repeated field</h2><p>The larger field uses the same 36-state graphic draft, not independently edited copies.</p></article></div>','about')
 put('privacy/','Privacy','Current-tab-only fictional crossing draft.',mast('Privacy / Local only','No samples or records.','No accounts, real textiles, material data, storage, analytics, uploads, downloads, contact, purchases, external request or audio.')+'<article class="prose"><h2>Local state</h2><p>Known draft query initializes a graphic preset; all edits and bounded undo history remain in current-tab memory. Reload/reset restores defaults (except valid query preset on entry).</p></article>')
 put('404.html','Missing study','The fictional crossing study is unavailable.',mast('404 / Missing study','Outside the register.','The requested route is not in this fictional graphic archive.')+f'<p><a class="action" href="{url()}">Return to studio</a></p>',missing=True)
 for r,html in routes.items():f=out/(r if r.endswith('.html') else r+'index.html');f.parent.mkdir(parents=True,exist_ok=True);f.write_text(html+'\n')
 (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+r+'</loc></url>' for r in routes if r!='404.html')+'</urlset>\n');(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n');(out/'.nojekyll').write_text('')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'site');build(p.parse_args().output)
