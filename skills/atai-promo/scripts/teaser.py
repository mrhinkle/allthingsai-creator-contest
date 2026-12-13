"""Cut an already-captioned portrait clip and append a three-second still."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
from fractions import Fraction


def probe(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path.resolve())
    ])
    streams = json.loads(result)["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if not video:
        raise ValueError(f"No picture in {path.name}")
    if any(row.get("rotation", 0) % 360 for row in video.get("side_data_list", [])):
        raise ValueError("Export upright with rotation applied before editing")
    if video["width"] * 16 != video["height"] * 9:
        raise ValueError(f"{path.name} needs a 9:16 picture")
    if video.get("sample_aspect_ratio") not in (None, "N/A", "1:1"):
        raise ValueError("Export upright, square-pixel media first")
    return video, audio


def render(args):
    if args.output.suffix.lower() != ".mp4" or args.output.exists():
        raise ValueError("Choose a new .mp4 output path")
    if not math.isfinite(args.start) or args.start < 0 or not 7 <= args.seconds <= 17:
        raise ValueError("Use a nonnegative start and 7 to 17 seconds of footage")
    video, audio = probe(args.clip)
    if not audio or any(float(t.get("duration", 0)) + 0.001 < args.start + args.seconds
                        for t in (video, audio)):
        raise ValueError("The requested range needs both picture and sound")
    cover, _ = probe(args.poster)
    if cover["codec_name"] not in ("png", "mjpeg"):
        raise ValueError("Use a PNG or JPEG poster")
    rate = Fraction(video["avg_frame_rate"])
    if not 1 <= rate <= 120 or rate != Fraction(video["r_frame_rate"]):
        raise ValueError("Use a constant frame rate between 1 and 120 fps")
    length = args.seconds
    total = length + 3
    fmt = f"scale=1080:1920,setsar=1,fps={rate},format=yuv420p"
    filters = (
        f"[0:v:0]trim=duration={length},setpts=PTS-STARTPTS,{fmt}[shot];"
        f"[1:v:0]trim=duration=3,setpts=PTS-STARTPTS,{fmt},fade=t=out:st=2.75:d=0.25[card];"
        "[shot][card]concat=n=2:v=1:a=0[v];"
        f"[0:a:0]atrim=duration={length},asetpts=PTS-STARTPTS,"
        f"afade=t=out:st={length-0.15}:d=0.15,apad=pad_dur=3[a]"
    )
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp) / "render.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-n", "-ss", str(args.start),
            "-i", str(args.clip.resolve()), "-loop", "1", "-framerate", str(rate),
            "-i", str(args.poster.resolve()), "-filter_complex", filters,
            "-map", "[v]", "-map", "[a]", "-t", str(total), "-r", str(rate),
            "-c:v", "libx264", "-crf", "17", "-preset", "veryfast",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)
        ], check=True)
        picture, sound = probe(out)
        if not sound or any(abs(float(s["duration"]) - total) > 1 / float(rate) + .01
                            for s in (picture, sound)):
            raise ValueError("Unexpected render duration. Check input timing.")
        if not 10 <= max(float(t["duration"]) for t in (picture, sound)) <= 20:
            raise ValueError("Frame rounding exceeded category limits. Try 8 to 16 seconds.")
        with out.open("rb") as source, args.output.open("xb") as target:
            try:
                shutil.copyfileobj(source, target)
            except OSError:
                target.close()
                args.output.unlink(missing_ok=True)
                raise
    print(f"Saved {args.output} ({total:g} seconds)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("clip", "poster", "output"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--seconds", type=float, required=True)
    try:
        render(parser.parse_args())
    except (OSError, ValueError, KeyError, ZeroDivisionError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
