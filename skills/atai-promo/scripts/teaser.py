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
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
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


def frame_rate(video):
    # Encoders can round the average differently from the nominal frame rate.
    for field in ("r_frame_rate", "avg_frame_rate"):
        try:
            rate = Fraction(video.get(field, "0"))
        except (ValueError, ZeroDivisionError):
            continue
        if 1 <= rate <= 120:
            return rate
    raise ValueError("Use video with a frame rate from 1 to 120 fps")


def save(source, output):
    with source.open("rb") as src:
        target = output.open("xb")
        try:
            with target as dst:
                shutil.copyfileobj(src, dst)
        except BaseException:
            # Also remove partial copies on interruption or buffered close errors.
            output.unlink(missing_ok=True)
            raise


def render(args):
    if args.output.suffix.lower() != ".mp4" or args.output.exists():
        raise ValueError("Choose a new .mp4 output path")
    if not math.isfinite(args.start) or args.start < 0 or not 7 <= args.seconds <= 17:
        raise ValueError("Use a nonnegative start and 7 to 17 seconds of footage")
    video, audio = probe(args.clip)
    if not audio:
        raise ValueError("The requested range needs both picture and sound")
    cover, _ = probe(args.poster)
    if cover["codec_name"] not in ("png", "mjpeg"):
        raise ValueError("Use a PNG or JPEG poster")
    rate = frame_rate(video)
    # Use an integer cadence at the hard boundaries for fractional-rate sources.
    if rate.denominator != 1 and min(args.seconds - 7, 17 - args.seconds) < 1 / rate:
        rate = round(rate)
    length = round(args.seconds * rate) / float(rate)
    total = length + 3
    # FFmpeg seeks on a common timeline. Pad leading gaps on that same clock.
    fmt = "scale=1080:1920,setsar=1,format=yuv420p"
    filters = (
        f"[0:{video['index']}]fps={rate}:start_time=0,trim=duration={length},{fmt}[shot];"
        f"[1:{cover['index']}]trim=duration=3,{fmt}[card];"
        "[shot][card]concat=n=2:v=1:a=0[v];"
        f"[0:{audio['index']}]aresample=48000:first_pts=0,atrim=duration={length},"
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
        # Check decoded coverage even when the container has no stream durations.
        # A short source yields a short track because padding is a fixed 3 seconds.
        if (not sound or abs(float(picture["duration"]) - total) > 0.5 / float(rate) + .001
                or abs(float(sound["duration"]) - total) > 1024 / 48000 + .002):
            raise ValueError("The requested range needs both picture and sound")
        save(out, args.output)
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
