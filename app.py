"""Local prototype: actual processing events, not LLM agents."""
from timeline import plan
from revision_export import render_revision, export_path
from storage import Store
from dataclasses import asdict
import os
import json, shutil, subprocess, tempfile, uuid, threading, re
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
DATA=Path(os.environ.get("AVE_DATA_DIR",str(Path.home()/".agent-video-editor")))
DATA.mkdir(parents=True,exist_ok=True)
ROOT=DATA/"media"
ROOT.mkdir(parents=True,exist_ok=True)
STORE=Store(DATA/"projects.sqlite3")
JOBS={}
LOCK=threading.Lock()
def emit(j,agent,state,detail):
    with LOCK: JOBS[j].append(STORE.append(j,dict(agent=agent,state=state,detail=detail)))
def run(j,start,duration,color):
    p=ROOT/j
    try:
        emit(j,"Director","running","Inspecting source")
        meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(p/"input.mp4")],timeout=30))
        total=float(meta["format"]["duration"])
        if not any(s["codec_type"]=="video" for s in meta["streams"]) or start>=total: raise ValueError("Invalid video or trim")
        emit(j,"Director","done",f"Source duration {total:.2f}s")
        state=plan(total,start,duration,color,any(s["codec_type"]=="audio" for s in meta["streams"]),lambda a,s,d:emit(j,a,s,d))
        STORE.snapshot(j,asdict(state))
        start,duration,color=state.start,state.duration,state.saturation
        emit(j,"System","rendering","Rendering validated timeline")
        cmd=["ffmpeg","-nostdin","-v","error","-y","-ss",str(start),"-i",str(p/"input.mp4"),"-t",str(duration),"-map","0:v:0","-map","0:a:0?","-vf",f"eq=saturation={color},pad=ceil(iw/2)*2:ceil(ih/2)*2","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(p/"output.partial.mp4")]
        subprocess.run(cmd,check=True,timeout=600,capture_output=True)
        for a in ["Editor","Colorist","Audio"]: emit(j,a,"done","Render completed")
        emit(j,"Reviewer","running","Checking output streams")
        subprocess.run(["ffprobe","-v","error",str(p/"output.partial.mp4")],check=True,timeout=30)
        (p/"output.partial.mp4").replace(p/"output.mp4")
        emit(j,"Reviewer","done","Output readable")
        emit(j,"System","done","Export ready")
    except Exception as e: emit(j,"System","error",str(e)[:300])
class Handler(BaseHTTPRequestHandler):
    def send(self,data,typ="application/json",status=200):
        self.send_response(status); self.send_header("Content-Type",typ); self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/projects":
            return self.send(json.dumps(STORE.projects()).encode())
        if path=="/": return self.send(Path(__file__).with_name("index.html").read_bytes(),"text/html; charset=utf-8")
        m=re.fullmatch(r"/(events|output|timeline|source|editorial)/([a-f0-9]{32})",path)
        if not m or (m[2] not in JOBS and not STORE.events(m[2])): return self.send(b"Not found","text/plain",404)
        j=m[2]
        if m[1]=="editorial":
            try: return self.send(json.dumps(STORE.edit(j)).encode())
            except ValueError as e: return self.send(json.dumps({"error":str(e)}).encode(),status=409)
        if m[1]=="events":
            return self.send(json.dumps(STORE.events(j)).encode())
        if m[1]=="timeline":
            return self.send(json.dumps(STORE.latest(j)).encode())
        if m[1]=="source":
            f=ROOT/j/"input.mp4"
        else:
            snapshot=STORE.latest(j)
            if snapshot and "source_duration" in snapshot:
                state=STORE.edit(j)
                revision=state["revision"]
                f=export_path(ROOT/j,revision)
                if revision==0 and not f.is_file(): f=ROOT/j/"output.mp4"
            else: f=ROOT/j/"output.mp4"
        ready=f.is_file() and (m[1]=="source" or any(e["agent"]=="System" and e["state"]=="done" for e in STORE.events(j)))
        if not ready: return self.send(b"Not ready","text/plain",409)
        self.send_response(200); self.send_header("Content-Type","video/mp4"); self.send_header("Content-Length",str(f.stat().st_size)); self.send_header("Content-Disposition",'inline' if m[1]=="source" else 'attachment; filename="edited.mp4"'); self.end_headers()
        with f.open("rb") as src: shutil.copyfileobj(src,self.wfile)
    def do_POST(self):
        m=re.fullmatch(r"/export/([a-f0-9]{32})",self.path)
        if m:
            try:
                if self.headers.get("Origin") not in (None,"http://127.0.0.1:8765"): raise ValueError("Origin rejected")
                j=m[1]
                state=STORE.edit(j)
                snap=STORE.latest(j)
                if not any(e["agent"]=="System" and e["state"]=="done" for e in STORE.events(j)): raise ValueError("Initial render not complete")
                render_revision(ROOT/j,state,snap["saturation"])
                return self.send(json.dumps({"revision":state["revision"]}).encode())
            except (ValueError,KeyError,OSError,subprocess.SubprocessError) as e:
                return self.send(json.dumps({"error":str(e)[:300]}).encode(),status=409)
        m=re.fullmatch(r"/editorial/([a-f0-9]{32})",self.path)
        if m:
            try:
                if self.headers.get("Origin") not in (None,"http://127.0.0.1:8765"): raise ValueError("Origin rejected")
                n=int(self.headers["Content-Length"])
                if not 0<n<=262144: raise ValueError("Request size limit")
                self.connection.settimeout(15)
                data=json.loads(self.rfile.read(n))
                if data["action"] not in ("propose","approve","reject","undo","redo"): raise ValueError("Unknown action")
                state=STORE.edit(m[1],data["action"],data["expected"],data.get("tracks"))
                return self.send(json.dumps(state).encode())
            except (ValueError,KeyError,TypeError,AttributeError,TimeoutError) as e:
                return self.send(json.dumps({"error":str(e)}).encode(),status=400)
        if self.path!="/render": return self.send(b"Not found","text/plain",404)
        p=None
        try:
            if self.headers.get("Origin") not in (None,"http://127.0.0.1:8765"): raise ValueError("Origin rejected")
            n=int(self.headers["Content-Length"]); start=float(self.headers.get("X-Start","0")); duration=float(self.headers.get("X-Duration","15")); color=float(self.headers.get("X-Color","1"))
            if not (0<n<=100*1024*1024 and 0<=start<=3600 and 0<duration<=120 and 0<=color<=2): raise ValueError("Limits exceeded")
            j=uuid.uuid4().hex; p=ROOT/j; p.mkdir()
            self.connection.settimeout(60)
            with (p/"input.mp4").open("wb") as f:
                while n:
                    chunk=self.rfile.read(min(n,65536))
                    if not chunk: raise ValueError("Incomplete upload")
                    f.write(chunk); n-=len(chunk)
            with LOCK: JOBS[j]=[]
            emit(j,"System","uploaded","Source media saved")
            threading.Thread(target=run,args=(j,start,duration,color),daemon=True).start()
            return self.send(json.dumps({"job":j}).encode())
        except Exception as e:
            if p is not None and p.exists() and p.name not in JOBS: shutil.rmtree(p,ignore_errors=True)
            return self.send(json.dumps({"error":str(e)}).encode(),status=400)
if __name__=="__main__":
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"): raise SystemExit("Install FFmpeg first")
    try: ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
    finally: pass
