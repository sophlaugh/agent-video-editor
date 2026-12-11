"""Revision-addressed rendering with bounded concurrency and atomic publication."""
import threading
import subprocess
import json
from render_plan import command

SLOTS = threading.BoundedSemaphore(1)

def export_path(folder, revision):
    if type(revision) is not int or revision < 0:
        raise ValueError("Invalid revision")
    return folder / f"revision-{revision}.mp4"

def render_revision(folder, state, saturation=1):
    target = export_path(folder, state["revision"])
    if not SLOTS.acquire(blocking=False):
        raise ValueError("Renderer busy; retry after current render")
    partial = target.with_suffix(".partial.mp4")
    try:
        source = folder / "input.mp4"
        meta = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(source)],timeout=30))
        has_audio = any(s["codec_type"] == "audio" for s in meta["streams"])
        if not has_audio and any(t["kind"]=="audio" and t["clips"] for t in state["tracks"]):
            raise ValueError("Source has no audio stream; remove audio clips")
        subprocess.run(command(source,partial,state,saturation),check=True,timeout=600,capture_output=True)
        subprocess.run(["ffprobe","-v","error",str(partial)],check=True,timeout=30)
        partial.replace(target)
        return target
    finally:
        partial.unlink(missing_ok=True)
        SLOTS.release()
