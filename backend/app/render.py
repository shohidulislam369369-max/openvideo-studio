"""FFmpeg concat renderer. Inputs must be server-managed files under MEDIA_DIR."""
import subprocess, uuid
from pathlib import Path
from .config import settings

class RenderError(Exception): pass

def render_concat(paths: list[str], output_name: str) -> str:
    base=Path(settings.media_dir).resolve(); base.mkdir(parents=True,exist_ok=True)
    safe=[]
    for raw in paths:
        p=Path(raw).resolve()
        if base not in p.parents or not p.is_file():
            raise RenderError("Each clip must be an existing file inside the managed media directory.")
        safe.append(p)
    out_name=Path(output_name).name
    if not out_name.lower().endswith('.mp4'): out_name += '.mp4'
    out=base/f"{uuid.uuid4().hex[:10]}-{out_name}"
    listing=base/f"{uuid.uuid4().hex}.txt"
    listing.write_text(''.join(f"file '{p.as_posix().replace(chr(39), chr(39)+chr(92)+chr(39)+chr(39))}'\n" for p in safe),encoding='utf-8')
    try:
        result=subprocess.run([settings.ffmpeg_binary,'-y','-f','concat','-safe','0','-i',str(listing),'-c:v','libx264','-preset','medium','-crf','20','-c:a','aac','-movflags','+faststart',str(out)],capture_output=True,text=True,timeout=1800)
        if result.returncode: raise RenderError(result.stderr[-1800:])
    finally:
        listing.unlink(missing_ok=True)
    return str(out)
