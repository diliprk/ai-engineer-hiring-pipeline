#!/usr/bin/env python3
"""Create submissions/<NN or x>_<slug>/ for an applicant who SUBMITTED (has repo/video/live links). Only submitters get a folder.
usage: new_submission.py --name "Jane Doe" --email a@b.com [--rank 1] --invite-sent 2026-12-03T14:22:00+05:30
Rank omitted (not in top 50) -> folder name x_<slug>."""
import argparse, json, pathlib, re
ap = argparse.ArgumentParser(); ap.add_argument("--name", required=True); ap.add_argument("--email", required=True)
ap.add_argument("--rank"); ap.add_argument("--invite-sent", default=""); ap.add_argument("--out", default="submissions")
a = ap.parse_args()
slug = re.sub(r"[^a-z0-9]+", "-", a.name.lower()).strip("-")
d = pathlib.Path(a.out) / (f"{int(a.rank):02d}_{slug}" if a.rank else f"x_{slug}")
for s in ("email/attachments", "repo", "video", "live"): (d / s).mkdir(parents=True, exist_ok=True)
mf = d / "meta.json"
meta = json.loads(mf.read_text()) if mf.exists() else {}
meta.update({"rank": int(a.rank) if a.rank else "n/a", "name": a.name, "email": a.email.lower(), "invite_sent": a.invite_sent or meta.get("invite_sent", "")})
mf.write_text(json.dumps(meta, indent=2)); print(d)
