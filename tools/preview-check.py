from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from threading import Thread
from urllib.parse import quote
from urllib.request import urlopen
import hashlib
site=Path(__file__).resolve().parents[1]/'site'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(site)));t=Thread(target=server.serve_forever,daemon=True);t.start();count=0
try:
 for path in sorted(site.rglob('*')):
  if path.is_file():
   route=path.relative_to(site).as_posix()
   if route.endswith('index.html'):route=route.removesuffix('index.html')
   with urlopen('http://127.0.0.1:'+str(server.server_port)+'/'+quote(route),timeout=4) as response:
    assert response.status==200 and hashlib.sha256(response.read()).digest()==hashlib.sha256(path.read_bytes()).digest()
   count+=1
 versioned=0
 for name in ('style.css','app.mjs','model.mjs'):
  path=site/'assets'/name;expected=path.read_bytes();version=hashlib.sha256(expected).hexdigest()
  with urlopen('http://127.0.0.1:'+str(server.server_port)+'/assets/'+name+'?v='+version,timeout=4) as response:
   assert response.status==200 and response.read()==expected
  versioned+=1
 print('PASS',count,'generated files plus',versioned,'content-versioned asset URLs through actual loopback HTTP, byte identical.')
finally:server.shutdown();server.server_close();t.join()
