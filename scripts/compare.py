"""Make a labelled, frame-numbered comparison using only the remake's audio."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("reference", type=Path)
parser.add_argument("remake", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--frames", type=int, required=True)
parser.add_argument("--fps", type=int, default=60)
parser.add_argument("--left", default="原片")
parser.add_argument("--right", default="动画重制")
parser.add_argument("--font", type=Path, default=Path("/System/Library/Fonts/STHeiti Medium.ttc"))
args = parser.parse_args()
output = args.output.resolve()
if output.exists() or output.suffix.lower() != ".mp4":
    parser.error("Choose a new .mp4 path")
if args.frames <= 0 or args.fps <= 0:
    parser.error("Expected positive frame count and rate")
if not args.font.is_file():
    parser.error("Specify --font with a local Chinese font")
ffmpeg = os.getenv("FFMPEG", "ffmpeg")
ffprobe = os.getenv("FFPROBE", "ffprobe")
duration = args.frames / args.fps

def probe(path):
    data = subprocess.check_output([ffprobe, "-v", "error", "-show_streams", "-of", "json", path])
    return json.loads(data)["streams"]

def panel(index, name):
    return (f"[{index}:v:0]setpts=PTS-STARTPTS,fps={args.fps},trim=end_frame={args.frames},"
            "scale=960:540:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad=960:540:(ow-iw)/2:(oh-ih)/2,setsar=1[{name}]")

for path in [args.reference, args.remake]:
    video = next(s for s in probe(path) if s["codec_type"] == "video")
    if float(video["duration"]) + .001 < duration:
        parser.error(f"Too short for the selected range: {path}")

filters = [panel(0, "left"), panel(1, "right")]
count = r"%{eif\:n\:d\:4}"
filters.append(
    "[left][right]hstack=inputs=2:shortest=1,pad=1920:612:0:72:color=0x110F11,"
    "drawbox=x=32:y=24:w=4:h=24:color=0xc49a60:t=fill,"
    "drawbox=x=992:y=24:w=4:h=24:color=0xffce7f:t=fill,"
    "drawtext=fontfile=font.ttc:textfile=left.txt:expansion=none:fontsize=25:fontcolor=0xE6DDD0:x=54:y=36-text_h/2,"
    "drawtext=fontfile=font.ttc:textfile=right.txt:expansion=none:fontsize=25:fontcolor=0xFFE0AE:x=1014:y=36-text_h/2,"
    "drawbox=x=959:y=12:w=2:h=600:color=0x3E342C:t=fill,"
    f"drawtext=fontfile=font.ttc:text='F {count}  /  {args.fps} fps':fontsize=20:fontcolor=0xc6b39d:x=1888-text_w:y=36-text_h/2,"
    "format=yuv420p[out]"
)
with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
    folder = Path(tmp)
    (folder / "font.ttc").symlink_to(args.font.resolve())
    (folder / "left.txt").write_text(args.left, encoding="utf8")
    (folder / "right.txt").write_text(args.right, encoding="utf8")
    movie = folder / "pair.mp4"
    subprocess.run([ffmpeg, "-v", "error", "-n", "-t", str(duration), "-i", args.reference.resolve(),
                    "-t", str(duration), "-i", args.remake.resolve(), "-filter_complex", ";".join(filters),
                    "-map", "[out]", "-map", "1:a:0", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
                    "-maxrate", "18M", "-bufsize", "32M", "-g", str(2 * args.fps), "-r", str(args.fps),
                    "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-c:a", "copy",
                    "-t", str(duration), "-movflags", "+faststart", movie], cwd=tmp, check=True)
    streams = probe(movie)
    visual = next(s for s in streams if s["codec_type"] == "video")
    sounds = [s for s in streams if s["codec_type"] == "audio"]
    if (int(visual["nb_frames"]) != args.frames or abs(float(visual["duration"]) - duration) > .002
            or len(sounds) != 1 or abs(float(sounds[0]["duration"]) - duration) > .03):
        raise ValueError("Wrong output frame count or duration. Check both inputs and the remake's audio.")
    subprocess.run([ffmpeg, "-v", "error", "-xerror", "-i", movie, "-map", "0", "-f", "null", "-"], check=True)
    os.link(movie, output)
print(output, args.frames, "frames,", duration, "s")
