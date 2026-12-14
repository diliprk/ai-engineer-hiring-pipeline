#!/usr/bin/env python3
"""Analyse an applicant's demo video with the Antigravity CLI (agy, Gemini) -> <dir>/video_analysis.json
usage: analyze_video.py submissions/<dir> [--force]
Sends the video to Google's Gemini through agy (user-approved). Output is parsed JSON; raw text kept in video_analysis.raw.txt
"""
import json, pathlib, re, subprocess, sys

def main():
    d = pathlib.Path(sys.argv[1]); force = "--force" in sys.argv
    out = d / "video_analysis.json"
    if out.exists() and not force:
        print(d.name, "already analysed"); return
    vids = sorted(p for p in (d / "video").glob("*") if p.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv") and not p.name.endswith(".part"))
    if not vids:
        print(d.name, "no video file"); return
    prompt = (pathlib.Path(__file__).resolve().parent.parent / "video_prompt.txt").read_text()
    v = vids[0].resolve()
    if v.stat().st_size > 150 * 1024 * 1024 or "--downscale" in sys.argv:
        # agy timed out (15 min) on large/high-res files: analyse a 720p copy with the original audio track.
        small = d / "video" / "_analysis" / (v.stem + "_720p.mp4"); small.parent.mkdir(exist_ok=True)
        if not small.exists():
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(v), "-vf", "scale=-2:720", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-c:a", "aac", "-b:a", "96k", str(small)], check=True)
        v = small.resolve()
    meta = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-show_entries", "stream=codec_type", "-of", "json", str(v)], capture_output=True, text=True).stdout
    vol = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(v), "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    mean = re.search(r"mean_volume: (-?[\d.]+) dB", vol)
    r = subprocess.run(["agy", "--add-dir", str(v.parent), "--print-timeout", "900s", "-p", f"{prompt}\n\nVIDEO FILE PATH: {v}"], capture_output=True, text=True, timeout=1000)
    (d / "video_analysis.raw.txt").write_text(r.stdout + "\n---stderr---\n" + r.stderr)
    m = re.search(r"\{.*\}", r.stdout, re.S)
    try:
        res = json.loads(m.group(0))
    except Exception as e:
        print(d.name, "PARSE FAILED", e); return
    info = json.loads(meta) if meta else {}
    res["_file"] = v.name
    res["_ffprobe_duration_s"] = float(info.get("format", {}).get("duration", 0) or 0)
    res["_has_audio_stream"] = any(s.get("codec_type") == "audio" for s in info.get("streams", []))
    res["_mean_volume_db"] = float(mean.group(1)) if mean else None
    out.write_text(json.dumps(res, indent=2))
    print(d.name, "ok overall", res.get("scores_0_to_10", {}).get("overall_video"))

if __name__ == "__main__":
    main()
