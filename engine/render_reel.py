#!/usr/bin/env python3
"""Turn 1080x1920 frames plus a voice-over into a faceless reel (H.264 MP4, 30 fps).

Usage:
  python3 engine/render_reel.py FRAMES_DIR VOICEOVER.mp3 OUT.mp4 [durations.json]

- FRAMES_DIR holds 01.jpg, 02.jpg ... rendered with render_carousel.py and "format": "reel".
- durations.json (optional) is a list of seconds per frame, matched to the script beats.
  Without it the voice-over length is split evenly across the frames.
- Each frame gets a slow 4% push-in, and frames cross-fade over 0.35 s.
- Keep reels 20-45 s. Music is not added: add trending audio in the app if wanted.
"""
import json, subprocess, sys, pathlib

def dur(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out.strip())

def main():
    frames = sorted(pathlib.Path(sys.argv[1]).glob("*.jpg"))
    vo, out = pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    total = dur(vo) + 0.6
    if len(sys.argv) > 4:
        ds = json.load(open(sys.argv[4]))
    else:
        ds = [total / len(frames)] * len(frames)
    xf = 0.35
    ds = [d + xf for d in ds]  # each clip overlaps the next by the cross-fade
    inputs, filters = [], []
    for i, (f, d) in enumerate(zip(frames, ds)):
        inputs += ["-loop", "1", "-t", f"{d:.3f}", "-i", str(f)]
        nfr = int(d * 30)
        filters.append(
            f"[{i}:v]scale=1188:2112,zoompan=z='min(1+0.04*on/{nfr},1.04)':d={nfr}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1,format=yuv420p[v{i}]")
    chain, last, offset = [], "v0", 0.0
    for i in range(1, len(frames)):
        offset += ds[i - 1] - xf
        chain.append(f"[{last}][v{i}]xfade=transition=fade:duration={xf}:offset={offset:.3f}[x{i}]")
        last = f"x{i}"
    fc = ";".join(filters + chain)
    cmd = ["ffmpeg", "-y", *inputs, "-i", str(vo), "-filter_complex", fc, "-map", f"[{last}]", "-map", f"{len(frames)}:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print("wrote", out, f"{dur(out):.1f}s")

if __name__ == "__main__":
    main()
