#!/usr/bin/env python3
"""Seed applicant_status.csv (one row per shortlisted applicant) from the shortlist CSV. Run once; never overwrites an existing file unless --force."""
import argparse, csv, pathlib, re
ap = argparse.ArgumentParser(); ap.add_argument("--csv", default="shortlisted_top_50_applicants.csv"); ap.add_argument("--out", default="applicant_status.csv"); ap.add_argument("--force", action="store_true")
a = ap.parse_args()
if pathlib.Path(a.out).exists() and not a.force:
    raise SystemExit(f"{a.out} exists (use --force to reseed)")
cols = ["rank","name","email","in_top50","dir","status","replied","first_reply","submitted_at","repo","vercel","video","notes"]
with open(a.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
    for i, r in enumerate(csv.DictReader(open(a.csv, encoding="utf-8-sig")), 1):
        m = re.search(r"#(\d+)", r["rank_or_status"])
        w.writerow({"rank": int(m.group(1)) if m else i, "name": r["name"].strip(), "email": r["email_id"].strip().lower(), "in_top50": "yes", "status": "no reply", "replied": "no"})
print("seeded", a.out)
