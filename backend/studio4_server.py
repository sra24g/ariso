"""Private, loopback-only Studio 4."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json,sys,threading,secrets,subprocess as sp,os,webbrowser,re,shutil,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
from studio4 import art_path,styles,plan,read,write,hardware,slug
TOKEN=secrets.token_urlsafe(32)
LOCK=threading.Lock()
STATE={'busy':False,'status':'Ready'}
def history():
    return [p.parent.name[3:] for p in sorted((ROOT/'projects').glob('v4-*/brief.json'),key=lambda f:f.stat().st_mtime,reverse=True) if re.fullmatch('v4-[a-z0-9_-]+',p.parent.name)]
def worker(path,kind):
    try:
        cmd=[sys.executable,'-X','utf8','-u']
        if kind=='repair':cmd+=['scripts/repair.py']
        elif kind=='check':cmd+=['scripts/system_health.py']
        else:cmd+=['core/studio4.py',str(path)]+([] if kind=='preview' else ['--'+kind])
        proc=sp.Popen(cmd,cwd=ROOT,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,encoding='utf8',errors='replace',creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
        log=''
        for line in proc.stdout:
            if line.startswith('Rendering'):STATE.update(status=line.strip())
            else:log+=line
        if proc.wait():raise ValueError(log[-700:])
        result=json.loads(log)
        status='Completed'
        if kind=='check':status=result['status']+' • '+', '.join([k for k,v in result['checks'].items() if not v]+result['warnings'])
        if kind=='repair':status=json.dumps(result['actions']) if result['actions'] else 'No repairs required'
        if result.get('output'):result['video']='/media/'+Path(result['output']).as_posix()
        STATE.update(status=status,result=result)
    except Exception as e:STATE.update(status='Stopped • '+str(e)[-700:])
    finally:
        if path:path.unlink(missing_ok=True)
        STATE.update(busy=False)
        LOCK.release()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send_data(self,data,mime='application/json',status=200):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'nonce-"+TOKEN+"'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers();self.wfile.write(data)
    def valid(self):return self.headers.get('Host')=='127.0.0.1:'+str(self.server.server_port)
    def do_GET(self):
        if not self.valid():return self.send_error(403)
        p=urlsplit(self.path).path
        if p=='/':return self.send_data((ROOT/'frontend/studio4.html').read_text(encoding='utf8').replace('%%TOKEN%%',TOKEN).encode(),'text/html; charset=utf-8')
        if p=='/state':return self.send_data(STATE.copy())
        if p=='/data':
            prefs=ROOT/'config/local.json'
            return self.send_data(dict(styles=styles(),history=history(),demo=read(ROOT/'config/example.json'),preferences=read(prefs) if prefs.exists() else {},hardware=hardware(),artwork=sorted(f.name for f in (ROOT/"assets/studio4").iterdir() if f.is_file() and re.fullmatch(r"[a-zA-Z0-9_-]+\.(?:png|jpg|jpeg|webp)",f.name)),clips=sorted(f.name for f in (ROOT/'exple').glob('*.mp4'))))
        if p.startswith('/art/'):
            try:
                f=art_path(p[5:])
                return self.send_data(f.read_bytes(),{'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp'}[f.suffix])
            except (ValueError,OSError):return self.send_error(404)
        if p.startswith('/open/') and p[6:] in history():
            parent=ROOT/'projects'/('v4-'+slug(p[6:]))
            return self.send_data(dict(job=read(parent/'brief.json'),videos=['/media/'+f.relative_to(ROOT).as_posix() for f in [ROOT/k/(parent.name+'.mp4') for k in ('previews','exports')] if f.exists()]))
        if re.fullmatch(r'/media/(exple|previews|exports)/[A-Za-z0-9_.-]+\.mp4',p):
            f=(ROOT/p[7:]).resolve()
            if f.is_file() and f.parent in [ROOT/v for v in ['exple','previews','exports']]:
                length=f.stat().st_size
                m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
                start,end=(int(m[1]),min(length-1,int(m[2] or length-1))) if m else (0,length-1)
                if start>end:return self.send_error(416)
                self.send_response(206 if m else 200);self.send_header('Content-Type','video/mp4')
                if m:self.send_header('Content-Range',f'bytes {start}-{end}/{length}')
                self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(end-start+1));self.end_headers()
                with f.open('rb') as src:
                    src.seek(start)
                    try:
                        while start<=end:
                            data=src.read(min(end-start+1,131072))
                            if not data:break
                            self.wfile.write(data);start+=len(data)
                    except (BrokenPipeError,ConnectionResetError):pass
                return
        self.send_error(404)
    def do_POST(self):
        if not self.valid() or self.headers.get('X-Studio')!=TOKEN:return self.send_error(403)
        n=int(self.headers.get('Content-Length',0))
        if not 0<n<50000:return self.send_error(413)
        try:
            obj=json.loads(self.rfile.read(n));action=self.path[1:]
            if action=='prefs':
                write(ROOT/'config/local.json',{k:obj[k] for k in ('format','style','palette','low','hd','language') if k in obj})
                return self.send_data({'ok':True})
            if action not in ('draft','preview','final','repair','check','suggest'):raise ValueError('Unknown task')
            job=None
            if action not in ('check','repair'):
                job={k:v for k,v in obj.items() if k in ('id','style','topic','lines','seconds','voice','format','labels','language','unit','speech','palette','values','low','hd','tones','title','description','tags','sources','artwork')}
                slug(job['id']);proposal=plan(job)
                if action=='suggest':return self.send_data(proposal)
                if job.get('voice') not in ('none','local','auto','elevenlabs','gemini'):raise ValueError('Invalid voice')
            if not LOCK.acquire(False):return self.send_data({'error':'Rendering in progress'},status=409)
            try:
                path=None
                if job:
                    path=ROOT/'render_jobs'/('input-'+secrets.token_hex(8)+'.json')
                    write(path,job)
                STATE.update(busy=True,status='Starting '+action,result=None)
                threading.Thread(target=worker,args=(path,action),daemon=True).start()
            except Exception:
                LOCK.release();STATE.update(busy=False);raise
            return self.send_data({'ok':True})
        except Exception as e:return self.send_data({'error':str(e)},status=400)
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    url='http://127.0.0.1:'+str(server.server_port)+'/'
    print(url,flush=True)
    if '--no-browser' not in sys.argv:webbrowser.open(url)
    server.serve_forever()
