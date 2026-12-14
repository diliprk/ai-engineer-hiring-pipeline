import argparse
import csv
import json
import mimetypes
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINKEDIN_CSV = os.path.join(BASE_DIR, "linkedin_applicants_cloud-native-ai-engineer-internship_2026-12-03.csv")
SHORTLIST_CSV = os.path.join(BASE_DIR, "shortlisted_top_50_applicants.csv")
OUT_DIR = os.path.join(BASE_DIR, "downloaded_documents", "linkedin_resumes")


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_")[:60]


def guess_ext(content_type: str, data: bytes) -> str:
    ct = (content_type or "").split(";")[0].strip().lower()
    mapping = {
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "application/pdf": ".pdf",
    }
    if ct in mapping:
        return mapping[ct]
    if data.startswith(b"%PDF"):
        return ".pdf"
    if data.startswith(b"\x89PNG"):
        return ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    ext = mimetypes.guess_extension(ct) if ct else None
    return ext or ".bin"


def download_one(li_idx: int, name: str, url: str):
    if not url:
        return (li_idx, name, False, "empty URL", "")
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "image/avif,image/webp,image/apng,application/pdf,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            ct = resp.headers.get("Content-Type", "")
            data = resp.read()
        ext = guess_ext(ct, data)
        if ext in {".html", ".htm"} or b"<html" in data[:300].lower():
            return (li_idx, name, False, f"HTML/login wall ({ct}, {len(data)} bytes)", "")
        dest = os.path.join(OUT_DIR, f"LI_{li_idx:03d}_{safe_name(name)}{ext}")
        with open(dest, "wb") as fp:
            fp.write(data)
        return (li_idx, name, True, f"ok ({ct}, {len(data)} bytes)", dest)
    except Exception as e:
        return (li_idx, name, False, str(e), "")


def get_missing_email_ids():
    ids = set()
    with open(SHORTLIST_CSV, newline="", encoding="utf-8-sig") as fp:
        for r in csv.DictReader(fp):
            if not r["email_id"].strip():
                ids.add(int(r["linkedin_row_id"].replace("LI#", "")))
    return ids


def main():
    parser = argparse.ArgumentParser(description="Download LinkedIn resume_link previews from CSV.")
    parser.add_argument("--scope", choices=["missing", "all"], default="missing", help="Download only Top-50 rows missing email (default) or all 175 rows.")
    args = parser.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(LINKEDIN_CSV, newline="", encoding="utf-8-sig") as fp:
        li_rows = list(csv.DictReader(fp))

    target_ids = get_missing_email_ids() if args.scope == "missing" else set(range(1, len(li_rows) + 1))
    tasks = []
    for idx, r in enumerate(li_rows, 1):
        if idx in target_ids and r["resume_link"].strip():
            tasks.append((idx, r["name"].strip(), r["resume_link"].strip()))

    results = []
    ok, fail = 0, 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(download_one, idx, nm, url) for idx, nm, url in tasks]
        for fut in as_completed(futs):
            li_idx, name, success, msg, path = fut.result()
            results.append({"li_idx": li_idx, "name": name, "success": success, "msg": msg, "path": path})
            if success:
                ok += 1
                print(f"OK   LI#{li_idx:03d} {name}: {msg} -> {path}")
            else:
                fail += 1
                print(f"FAIL LI#{li_idx:03d} {name}: {msg}")

    manifest_path = os.path.join(OUT_DIR, "linkedin_resumes_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fp:
        json.dump(sorted(results, key=lambda x: x["li_idx"]), fp, indent=2)
    print(f"Done: {ok} succeeded, {fail} failed out of {len(tasks)} targets.")


if __name__ == "__main__":
    main()
