from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
from xml.etree import ElementTree as ET
import hashlib,json,tempfile,subprocess
ROOT=Path(__file__).resolve().parents[1];SITE=ROOT/'site';D=json.loads((ROOT/'src/content.json').read_text());PREFIX=urlparse(D['base']).path
class Page(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.refs=[];self.links=[];self.can=[];self.meta={};self.h1=0;self.buttons=0
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='h1':self.h1+=1
  if 'id'in a:self.ids.append(a['id'])
  for k in ('aria-controls','aria-labelledby','aria-describedby','for'):
   if k in a:self.refs+=a[k].split()
  if t=='meta':self.meta[a.get('name') or a.get('http-equiv')]=a.get('content')
  if t=='link' and a.get('rel')=='canonical':self.can.append(a['href'])
  elif t in ('a','link') and 'href'in a:self.links.append(a['href'])
  if t in ('img','script') and 'src'in a:self.links.append(a['src'])
  if t=='img':assert a.get('alt') and a.get('width')=='1200' and a.get('height')=='900'
  if t=='button' and 'data-save'in a:assert 'hidden'in a and a['aria-pressed']=='false';self.buttons+=1
  assert t not in {'form','audio','video','iframe','object','embed'}
def hashes(p):return {x.relative_to(p).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in p.rglob('*') if x.is_file()}
def content_version(name):return hashlib.sha256((SITE/'assets'/name).read_bytes()).hexdigest()
assert (SITE/'assets/style.css').read_bytes()==(ROOT/'src/style.css').read_bytes()
assert (SITE/'assets/model.mjs').read_bytes()==(ROOT/'src/model.mjs').read_bytes()
src=(ROOT/'src/app.mjs').read_text();assert src.count("from './model.mjs'")==1
assert (SITE/'assets/app.mjs').read_text()==src.replace("from './model.mjs'","from './model.mjs?v="+content_version('model.mjs')+"'")
versions={name:PREFIX+'assets/'+name+'?v='+content_version(name) for name in ('style.css','app.mjs')}
pages=list(SITE.rglob('*.html'));assert len(pages)==10;canonical=[];links=0;buttons=0
for f in pages:
 p=Page();p.feed(f.read_text());assert p.h1==1 and len(p.ids)==len(set(p.ids)) and set(p.refs)<=set(p.ids) and 'main'in p.ids
 for name,expected in versions.items():
  actual=[href for href in p.links if urlparse(href).path==PREFIX+'assets/'+name]
  assert actual==[expected],(f,name,actual,expected)
 assert "connect-src 'none'" in p.meta['Content-Security-Policy'] and "form-action 'none'" in p.meta['Content-Security-Policy']
 if f.name=='404.html':assert p.meta['robots']=='noindex' and not p.can
 else:assert len(p.can)==1 and p.can[0].startswith(D['base']);canonical+=p.can
 for href in p.links:
  u=urlparse(href);assert not u.scheme and not u.netloc
  dest=SITE/unquote(u.path[len(PREFIX):]) if u.path.startswith(PREFIX) else f.parent/unquote(u.path) if u.path else f
  if dest.is_dir():dest=dest/'index.html'
  assert dest.resolve().is_relative_to(SITE.resolve()) and dest.is_file(),href
  if u.fragment:q=Page();q.feed(dest.read_text());assert unquote(u.fragment) in q.ids,href
  links+=1
 buttons+=p.buttons
assert buttons==0 and len(set(canonical))==9

bench=(SITE/'bench/index.html').read_text()
for item in ['id="draft"','id="warp"','id="weft"','id="repeat"','data-invert','data-undo','data-reset','data-proof-svg']:
 assert item in bench
assert bench.count('data-cell="')==36 and bench.count('data-crossing ')==144 and bench.count('data-warp-band ')==144 and bench.count('data-weft-band ')==144
class Metrics(HTMLParser):
 def __init__(self):super().__init__();self.metrics={k:[] for k in ['warp','weft','visible','repeat','undo']}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  for key in self.metrics:
   if 'data-metric-'+key in a:self.metrics[key].append(tag)
r=Metrics();r.feed(bench)
assert all(tags==['strong'] for tags in r.metrics.values()),r.metrics
assert ".receipts strong[data-metric-" in (SITE/'assets/app.mjs').read_text()

app=(SITE/'assets/app.mjs').read_text();assert 'localStorage' not in app and 'sessionStorage' not in app
assert {x.text for x in ET.parse(SITE/'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}==set(canonical)
svgs=list((SITE/'assets').glob('*.svg'));assert len(svgs)==8
def inspect_svg(raw):
 root=ET.fromstring(raw);assert root.tag=='{http://www.w3.org/2000/svg}svg'
 ids={node.get('id') for node in root.iter() if node.get('id')}
 for node in root.iter():
  assert node.tag.rsplit('}',1)[-1].lower() not in {'script','image','foreignobject','style'}
  for k,v in node.attrib.items():
   key=k.rsplit('}',1)[-1].lower()
   assert not key.startswith('on') and key not in {'href','src'}
   if 'url(' in v.lower():assert v.startswith('url(#') and v.endswith(')') and v[5:-1] in ids
for x in svgs:inspect_svg(x.read_text())
for payload in ['<svg xmlns="http://wwwXw3Xorg/2000/svg"/>','<svg xmlns="http://www.w3.org/2000/svg"><script/></svg>','<svg xmlns="http://www.w3.org/2000/svg"><image href="https://example.invalid"/></svg>','<svg xmlns="http://www.w3.org/2000/svg"><g onclick="bad()"/></svg>','<svg xmlns="http://www.w3.org/2000/svg"><g fill="url(https://example.invalid)"/></svg>','<svg xmlns="http://www.w3.org/2000/svg"><g fill="url(#missing)"/></svg>']:
 try:inspect_svg(payload)
 except AssertionError:continue
 raise AssertionError('Unsafe SVG accepted')
with tempfile.TemporaryDirectory(dir=ROOT) as d:
 for name in ['a','b']:subprocess.run(['python3',str(ROOT/'tools/build.py'),'--output',str(Path(d)/name)],check=True)
 assert hashes(Path(d)/'a')==hashes(Path(d)/'b')==hashes(SITE)
print('PASS 10 pages, 9 canonical routes,',links,'local references, 8 original SVGs, deterministic builds.')
