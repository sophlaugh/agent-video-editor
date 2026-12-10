"""Versioned edit commands and independent analysis workers."""
from dataclasses import dataclass, asdict, replace
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import math

@dataclass(frozen=True)
class Timeline:
    source_duration: float
    start: float = 0
    duration: float = 1
    saturation: float = 1
    audio: bool = True
    version: int = 0

class Project:
    def __init__(self,total):
        if not math.isfinite(total) or total <= 0: raise ValueError("Invalid source duration")
        self.state=Timeline(total,duration=min(total,120))
        self.history=[]
        self.lock=Lock()
    def apply(self,actor,changes,expected):
        allowed={"Editor":{"start","duration"},"Colorist":{"saturation"},"Audio":{"audio"}}
        with self.lock:
            if expected != self.state.version: raise ValueError("Stale revision")
            if not changes or not set(changes)<=allowed.get(actor,set()): raise ValueError("Unauthorized command")
            s=replace(self.state,**changes,version=expected+1)
            if not all(math.isfinite(x) for x in (s.start,s.duration,s.saturation)): raise ValueError("Nonfinite value")
            if not (0<=s.start<s.source_duration and 0<s.duration<=min(120,s.source_duration-s.start)+1e-8 and 0<=s.saturation<=2 and type(s.audio) is bool): raise ValueError("Invalid timeline")
            self.history.append(self.state)
            self.state=s
            return s
    def undo(self,expected):
        with self.lock:
            if expected!=self.state.version or not self.history: raise ValueError("Cannot undo")
            self.state=replace(self.history.pop(),version=expected+1)
            return self.state

def plan(total,start,duration,color,has_audio,emit):
    project=Project(total)
    def editor():
        if not 0<=start<total or duration<=0: raise ValueError("Invalid trim")
        return {"start":start,"duration":min(duration,total-start,120)}
    def colorist(): return {"saturation":color}
    def audio(): return {"audio":has_audio}
    def task(name,fn):
        emit(name,"running","Preparing edit command")
        result=fn()
        emit(name,"proposed",str(result))
        return result
    with ThreadPoolExecutor(max_workers=3) as pool:
        pending=[(name,pool.submit(task,name,fn)) for name,fn in [("Editor",editor),("Colorist",colorist),("Audio",audio)]]
        for name,future in pending:
            state=project.apply(name,future.result(),project.state.version)
            emit(name,"applied",str(asdict(state)))
    return project.state
