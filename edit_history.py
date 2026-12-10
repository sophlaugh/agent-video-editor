"""Pure editorial state model; rendering integration is separate."""
from copy import deepcopy
import math

class EditHistory:
    def __init__(self, assets):
        self.assets=dict(assets)
        self.tracks=[]
        self.revision=0
        self.past=[]
        self.future=[]
        self.pending=None

    def validate(self, tracks):
        if not isinstance(tracks,list) or len(tracks)>16: raise ValueError("Invalid tracks")
        ids=set()
        for track in tracks:
            if track["kind"] not in ("video","audio") or not isinstance(track["clips"],list) or len(track["clips"])>128: raise ValueError("Invalid track")
            end=0
            for clip in sorted(track["clips"],key=lambda c:c["at"]):
                if clip["id"] in ids: raise ValueError("Duplicate clip")
                ids.add(clip["id"])
                at,start,duration=(clip[k] for k in ("at","start","duration"))
                if not all(type(x) in (int,float) and math.isfinite(x) for x in (at,start,duration)): raise ValueError("Invalid time")
                if at<end or start<0 or duration<=0 or at+duration>3600 or start+duration>self.assets.get(clip["asset"],-1): raise ValueError("Invalid clip bounds")
                end=at+duration

    def check(self, expected):
        if expected!=self.revision: raise ValueError("Stale revision")

    def propose(self, tracks, expected):
        self.check(expected)
        self.validate(tracks)
        if self.pending is not None: raise ValueError("Proposal already pending")
        self.pending=deepcopy(tracks)

    def approve(self, expected):
        self.check(expected)
        if self.pending is None: raise ValueError("No proposal")
        self.past.append(deepcopy(self.tracks))
        self.tracks=self.pending
        self.pending=None
        self.future.clear()
        self.revision+=1

    def reject(self, expected):
        self.check(expected)
        self.pending=None

    def undo(self, expected):
        self.check(expected)
        if self.pending is not None or not self.past: raise ValueError("Cannot undo")
        self.future.append(self.tracks)
        self.tracks=self.past.pop()
        self.revision+=1

    def redo(self, expected):
        self.check(expected)
        if self.pending is not None or not self.future: raise ValueError("Cannot redo")
        self.past.append(self.tracks)
        self.tracks=self.future.pop()
        self.revision+=1
