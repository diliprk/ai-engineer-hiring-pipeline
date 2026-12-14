#!/usr/bin/env python3
"""Fetch one applicant's repo, live-URL check and (public) video. NEVER executes candidate code.

usage: fetch_submission.py submissions/01_jane-doe [--video] [--accept-invites]
Reads <dir>/email/links.json (made by fetch-applicant-emails). Writes <dir>/fetch_report.json.
"""
import argparse, json, pathlib, re, subprocess, time, urllib.request, urllib.error, os

PUBLIC_VIDEO = ("youtube.com", "youtu.be", "loom.com", "vimeo.com", "streamable.com")

def run(cmd, timeout=300, env=None):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    return p.returncode, (p.stdout + p.stderr).strip()

def invitations():
    rc, out = run(["gh", "api", "user/repository_invitations", "--paginate"])
    try:
        return {i["repository"]["full_name"].lower(): i["id"] for i in json.loads(out)} if rc == 0 else {}
    except Exception:
        return {}

def clone(url, dest, rep, accept):
    nwo = url.split("github.com/")[1].lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*/[a-z0-9._-]+", nwo):  # untrusted input: refuse anything odd
        rep["repo"] = "invalid_repo_name"; return
    inv = invitations()
    if nwo in inv:
        if accept:
            run(["gh", "api", "-X", "PATCH", f"user/repository_invitations/{inv[nwo]}"])
            rep["invitation"] = "accepted"
        else:
            rep["invitation"] = "pending (rerun with --accept-invites after user approval)"
            return
    if any(dest.iterdir()):
        rep["repo"] = "already cloned"
    else:
        env = dict(os.environ, GIT_LFS_SKIP_SMUDGE="1", GIT_TERMINAL_PROMPT="0")
        rc, out = run(["gh", "repo", "clone", nwo, str(dest), "--", "-c", "core.hooksPath=/dev/null",
                       "-c", "protocol.file.allow=never"], env=env)
        if rc != 0:
            rep["repo"] = "clone_failed"; rep["repo_error"] = out[-400:]; return
        rep["repo"] = "cloned"
    g = lambda *a: run(["git", "-C", str(dest), "-c", "core.hooksPath=/dev/null", *a])[1]
    rep["repo_meta"] = {"head_sha": g("rev-parse", "HEAD"), "branch": g("rev-parse", "--abbrev-ref", "HEAD"),
                        "commit_count": g("rev-list", "--count", "HEAD"),
                        "first_commit": (g("log", "--format=%aI").splitlines() or [""])[-1],
                        "last_commit": g("log", "-1", "--format=%aI"),
                        "authors": sorted(set(g("log", "--format=%an").splitlines()))}

def check_live(url, rep):
    t = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (submission-check)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read(200000).decode("utf-8", "ignore")
            rep.setdefault("live", []).append({"url": url, "status": r.status, "seconds": round(time.time() - t, 2),
                                               "title": (body.split("<title>")[1].split("</title>")[0] if "<title>" in body else "")})
    except urllib.error.HTTPError as e:
        rep.setdefault("live", []).append({"url": url, "status": e.code, "seconds": round(time.time() - t, 2)})
    except Exception as e:
        rep.setdefault("live", []).append({"url": url, "status": "error", "error": str(e)[:200]})

def gdown_bin():
    """Find gdown, or bootstrap it into an isolated venv (yt-dlp's Google Drive extractor returns 404)."""
    import shutil, sys
    for c in (os.environ.get("GDOWN"), shutil.which("gdown"), os.path.expanduser("~/.cache/applicant-tools/gdl/bin/gdown")):
        if c and os.path.exists(c): return c
    venv = os.path.expanduser("~/.cache/applicant-tools/gdl")
    subprocess.run([sys.executable, "-m", "venv", venv], capture_output=True, timeout=300)
    subprocess.run([venv + "/bin/pip", "install", "-q", "gdown"], capture_output=True, timeout=300)
    b = venv + "/bin/gdown"
    return b if os.path.exists(b) else None

def ytdlp_bin():
    """Use a current yt-dlp from an isolated venv (the brew copy lags: YouTube SABR / Loom GraphQL downloads fail)."""
    import sys
    b = os.path.expanduser("~/.cache/applicant-tools/ytdlp/bin/yt-dlp")
    if os.path.exists(b): return b
    venv = os.path.expanduser("~/.cache/applicant-tools/ytdlp")
    subprocess.run([sys.executable, "-m", "venv", venv], capture_output=True, timeout=300)
    subprocess.run([venv + "/bin/pip", "install", "-q", "-U", "yt-dlp[default]"], capture_output=True, timeout=600)
    return b if os.path.exists(b) else "yt-dlp"

def get_drive(url, dest, rep):
    m = re.search(r"drive\.google\.com/file/d/([\w-]+)", url)
    if not m:
        rep.setdefault("video", []).append({"url": url, "result": "manual: Drive folder/other link (use the Drive connector search_files parentId=<folder>)"}); return
    g = gdown_bin()
    if not g:
        rep.setdefault("video", []).append({"url": url, "result": "failed: could not install gdown"}); return
    dest.mkdir(exist_ok=True)
    rc, out = run([g, "--quiet", f"https://drive.google.com/uc?id={m.group(1)}", "-O", str(dest / f"drive_{m.group(1)[:8]}.mp4")], timeout=1800)
    rep.setdefault("video", []).append({"url": url, "result": "downloaded" if rc == 0 else "failed", "log": out[-300:]})

def get_video(url, dest, rep):
    if "drive.google.com" in url.lower():
        return get_drive(url, dest, rep)
    if not any(h in url.lower() for h in PUBLIC_VIDEO):
        rep.setdefault("video", []).append({"url": url, "result": "manual: not a public-video host (Drive/Dropbox/etc.)"}); return
    rc, out = run([ytdlp_bin(), "--no-playlist", "--max-filesize", "1500M", "-f", "bv*[height<=1080]+ba/b", "--merge-output-format", "mp4",
                   "-o", str(dest / "%(title).80s-%(id)s.%(ext)s"), url], timeout=900)
    rep.setdefault("video", []).append({"url": url, "result": "downloaded" if rc == 0 else "failed", "log": out[-300:]})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir"); ap.add_argument("--video", action="store_true"); ap.add_argument("--accept-invites", action="store_true")
    a = ap.parse_args()
    d = pathlib.Path(a.dir)
    links = json.loads((d / "email" / "links.json").read_text())
    rep = {"fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    if links["repo"]:
        (d / "repo").mkdir(exist_ok=True)
        clone(links["repo"][0], d / "repo", rep, a.accept_invites)
        if len(links["repo"]) > 1: rep["note"] = f"multiple repo links, cloned first: {links['repo']}"
    else:
        rep["repo"] = "no_link"
    for u in links["vercel"]: check_live(u, rep)
    if a.video:
        for u in links["video"]: get_video(u, d / "video", rep)
    (d / "fetch_report.json").write_text(json.dumps(rep, indent=2))
    print(d.name, "->", json.dumps({k: v for k, v in rep.items() if k in ("repo", "invitation", "live")}))

if __name__ == "__main__":
    main()
