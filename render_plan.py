"""Compile approved single-asset multitrack revisions; no shell interpolation."""
from edit_history import EditHistory

def command(source, output, state, saturation=1):
    tracks=state["tracks"]
    EditHistory(state["assets"]).validate(tracks)
    clips=[(t["kind"],c) for t in tracks for c in t["clips"]]
    if not clips or len(clips)>32 or any(c["asset"]!="source" for _,c in clips):
        raise ValueError("Render requires 1–32 clips from the source asset")
    duration=max(c["at"]+c["duration"] for _,c in clips)
    if duration>120 or not 0<=saturation<=2:
        raise ValueError("Render limits exceeded")
    f=[f"color=c=black:s=1280x720:r=30:d={duration}[base]"]
    prev="base"
    audio=[]
    for i,(kind,c) in enumerate(clips):
        start,at,d=c["start"],c["at"],c["duration"]
        if kind=="video":
            f.append(f"[0:v:0]trim=start={start}:duration={d},setpts=PTS-STARTPTS+{at}/TB,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,eq=saturation={saturation}[v{i}]")
            f.append(f"[{prev}][v{i}]overlay=eof_action=pass:repeatlast=0:enable='gte(t,{at})*lt(t,{at+d})'[o{i}]")
            prev=f"o{i}"
        else:
            f.append(f"[0:a:0]atrim=start={start}:duration={d},asetpts=PTS-STARTPTS,adelay={round(at*1000)}:all=1[a{i}]")
            audio.append(f"[a{i}]")
    maps=["-map",f"[{prev}]"]
    if audio:
        f.append("".join(audio)+f"amix=inputs={len(audio)}:duration=longest,apad[aout]")
        maps+=["-map","[aout]","-c:a","aac"]
    return ["ffmpeg","-nostdin","-v","error","-y","-i",str(source),"-filter_complex_threads","1","-filter_complex",";".join(f),*maps,"-t",str(duration),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
