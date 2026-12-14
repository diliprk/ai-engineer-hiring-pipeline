#!/usr/bin/env python3
"""Extract submission links from saved email threads and build submissions/_index.csv.

Each submissions/<dir>/email/thread.md is written by Claude in this format:

    ## Message 1 | From: Name <addr> | Date: 2026-12-04T10:00:00+05:30
    <body text>

Only messages NOT sent from the organisation's own domain are scanned, and quoted
lines (starting with '>') are skipped, so our own invite links are not picked up.
"""
import argparse, csv, json, pathlib, re

URL = re.compile(r"https?://[^\s<>\"')\]]+")
HDR = re.compile(r"^##\s*Message\s*\d+\s*\|\s*From:\s*(.*?)\s*\|\s*Date:\s*(.*)$", re.M)
IGNORE = ("fillout.com", "yourcompany.com", "linkedin.com", "docs.cloud.google.com", "console.cloud.google.com",
          "calendar.google.com", "gemini.google.com", "claude.ai", "google.com/calendar", "mailto:")
VIDEO = ("loom.com", "youtube.com", "youtu.be", "vimeo.com", "drive.google.com", "dropbox.com",
         "onedrive", "1drv.ms", "streamable.com", "screencast", "clipchamp", "veed.io", "descript.com", "canva.com")

def classify(u):
    low = u.lower()
    m = re.match(r"https?://(www\.)?github\.com/([^/\s]+)/([^/\s#?]+)", u, re.I)
    if m and m.group(2).lower() not in ("settings", "notifications", "orgs", "features", "marketplace"):
        return "repo", f"https://github.com/{m.group(2)}/{re.sub(r'\.git$', '', m.group(3))}"
    if ".vercel.app" in low or "vercel.com" in low:
        return "vercel", u
    if any(v in low for v in VIDEO):
        return "video", u
    if any(i in low for i in IGNORE):
        return None, u
    return "other", u

def process(d, own_domain):
    f = d / "email" / "thread.md"
    res = {"replied": False, "first_reply": "", "submitted_at": "", "repo": [], "vercel": [], "video": [], "other": []}
    if not f.exists() or not f.read_text().strip():
        return res
    text = f.read_text()
    parts = HDR.split(text)  # [pre, from, date, body, from, date, body...]
    for i in range(1, len(parts), 3):
        sender, date, body = parts[i], parts[i + 1], parts[i + 2]
        if own_domain in sender.lower():
            continue
        res["replied"] = True
        if not res["first_reply"]:
            res["first_reply"] = date.strip()
        n_before = len(res["repo"])
        for line in body.splitlines():
            if line.lstrip().startswith(">"):
                continue
            for u in URL.findall(line):
                u = u.rstrip(".,;:")
                kind, val = classify(u)
                if kind and val not in res[kind]:
                    res[kind].append(val)
        if len(res["repo"]) > n_before and not res["submitted_at"]:
            res["submitted_at"] = date.strip()
    return res

MONTHS = {m: i for i, m in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"], 1)}

def iso(text):
    """'5 December 2026 at 02:56 (note)' -> '2026-12-05T02:56:00+05:30' (Gmail shows the mailbox's local time; IST here)."""
    m = re.match(r"\s*(\d{1,2}) ([A-Za-z]+) (\d{4}) at (\d{1,2}):(\d{2})", text or "")
    if not m or m.group(2) not in MONTHS: return ""
    return f"{int(m.group(3)):04d}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}T{int(m.group(4)):02d}:{m.group(5)}:00+05:30"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="submissions"); ap.add_argument("--status", default="applicant_status.csv")
    ap.add_argument("--own-domain", default="yourcompany.com")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    status = list(csv.DictReader(open(a.status))) if pathlib.Path(a.status).exists() else []
    by_email = {r["email"].lower(): r for r in status}
    for d in sorted(p for p in out.iterdir() if p.is_dir() and (p / "meta.json").exists()):
        meta = json.loads((d / "meta.json").read_text())
        r = process(d, a.own_domain)
        (d / "email" / "links.json").write_text(json.dumps(r, indent=2))
        meta["submitted_at"] = iso(r["submitted_at"]); (d / "meta.json").write_text(json.dumps(meta, indent=2))
        row = by_email.get(meta["email"].lower())
        if row is None:
            row = {"rank": meta["rank"], "name": meta["name"], "email": meta["email"], "in_top50": "no" if meta["rank"] == "n/a" else "yes"}
            status.append(row); by_email[meta["email"].lower()] = row
        row.update({"dir": d.name, "status": "submitted" if r["repo"] else ("replied only" if r["replied"] else "no reply"),
                    "replied": "yes" if r["replied"] else "no", "first_reply": r["first_reply"], "submitted_at": r["submitted_at"],
                    "repo": " ".join(r["repo"]), "vercel": " ".join(r["vercel"]), "video": " ".join(r["video"])})
        flags = [] if not r["repo"] else [f for f, ok in (("no vercel link", r["vercel"]), ("no video link", r["video"]), ("multiple repo links", len(r["repo"]) <= 1)) if not ok]
        if flags: row["notes"] = "; ".join(flags)
    cols = ["rank","name","email","in_top50","dir","status","replied","first_reply","submitted_at","repo","vercel","video","notes"]
    status.sort(key=lambda r: (r.get("in_top50") != "yes", r.get("status") != "submitted", r.get("status") != "replied only", int(r["rank"]) if str(r.get("rank","")).isdigit() else 999))
    with open(a.status, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(status)
    n = sum(r.get("status") == "submitted" for r in status)
    print(f"{n} submitted of {len(status)} tracked -> {a.status}")

if __name__ == "__main__":
    main()
