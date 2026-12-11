"""Fetch the exact reviewed upstream editor and launch its existing local UI."""
import os, subprocess, argparse, shutil
from pathlib import Path
PIN="1d555c2b0684fd765a97652e5ce59989cb8cfed2"
URL="https://github.com/sophlaugh/OpenChatCut.git"
def run(args,cwd=None,env=None):
    subprocess.run(args,cwd=cwd,env=env,check=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--install-only",action="store_true")
    p.add_argument("--directory",type=Path,default=Path.home()/".ave-openchatcut"/PIN)
    a=p.parse_args(); dest=a.directory.resolve()
    for tool in ("git","node","npm"):
        if not shutil.which(tool): raise SystemExit(f"Missing {tool}; install Git and Node >=24.22.1,<25")
    version=subprocess.check_output(["node","--version"],text=True).strip().lstrip("v")
    if not (24,22,1)<=tuple(map(int,version.split(".")))<(25,0,0): raise SystemExit("Node >=24.22.1,<25 required")
    if not dest.exists():
        dest.parent.mkdir(parents=True,exist_ok=True)
        run(["git","clone","--no-checkout",URL,str(dest)])
        run(["git","checkout","--detach",PIN],dest)
    if subprocess.check_output(["git","rev-parse","HEAD"],cwd=dest,text=True).strip()!=PIN: raise SystemExit("Editor checkout differs from pinned revision")
    if subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=dest,text=True).strip(): raise SystemExit("Tracked upstream files modified; refusing launch")
    env=dict(os.environ,ONNXRUNTIME_NODE_INSTALL="skip")
    run(["npm","ci"],dest,env)
    if not (dest/".env.local").exists(): shutil.copyfile(dest/".env.example",dest/".env.local")
    if not a.install_only: run(["npm","run","dev"],dest,env)
if __name__=="__main__": main()
