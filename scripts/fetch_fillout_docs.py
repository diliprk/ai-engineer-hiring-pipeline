import csv
import json
import os
import re
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import unquote

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "downloaded_documents")
os.makedirs(os.path.join(OUT_DIR, "fillout_uploads"), exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "fillout_filtered"), exist_ok=True)

def slug(u):
    u = unquote(u.strip()).lower().split("?")[0].split("#")[0].rstrip("/")
    m = re.search(r"linkedin\.com/in/([^/]+)", u)
    return m.group(1) if m else u

def safe_name(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_")[:80]

def download(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return (dest, True, "cached")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        with open(dest, "wb") as f:
            f.write(data)
        return (dest, True, f"ok ({len(data)} bytes)")
    except Exception as e:
        return (dest, False, str(e))

tasks = []
manifest = {"fillout_uploads": [], "fillout_filtered": []}

f_uploads = os.path.join(BASE_DIR, "Fillout Resume and Cover Letter Uploads - Ai Engineer Intern results.csv")
with open(f_uploads, newline="", encoding="utf-8-sig") as fp:
    for idx, r in enumerate(csv.DictReader(fp), 1):
        sl = slug(r["LinkedIn Profile URL"])
        sub_id = r["Submission ID"][:8]
        res_url = r["Attach your CV or Resume"].strip()
        cov_url = r["Cover Letter"].strip()
        res_ext = os.path.splitext(unquote(res_url.split("?")[0]))[1] or ".pdf"
        cov_ext = os.path.splitext(unquote(cov_url.split("?")[0]))[1] or ".pdf"
        res_path = os.path.join(OUT_DIR, "fillout_uploads", f"{idx:02d}_{safe_name(sl)}_{sub_id}_resume{res_ext}")
        cov_path = os.path.join(OUT_DIR, "fillout_uploads", f"{idx:02d}_{safe_name(sl)}_{sub_id}_cover{cov_ext}")
        tasks.append((res_url, res_path))
        tasks.append((cov_url, cov_path))
        manifest["fillout_uploads"].append({
            "idx": idx,
            "slug": sl,
            "linkedin_url": r["LinkedIn Profile URL"].strip(),
            "college": r["College / University"].strip(),
            "qual": r["Educational Qualification"].strip(),
            "degree_status": r["Degree Status"].strip(),
            "final_sem": r["Are you in the final semester?"].strip(),
            "resume_path": res_path,
            "cover_path": cov_path,
            "resume_orig": unquote(res_url.split("/")[-1]),
            "cover_orig": unquote(cov_url.split("/")[-1]),
        })

f_filtered = os.path.join(BASE_DIR, "Fillout - Cloud Native - AI Engineer Internship - Filtered Results.csv")
with open(f_filtered, newline="", encoding="utf-8-sig") as fp:
    for idx, r in enumerate(csv.DictReader(fp), 1):
        sl = slug(r["URL to your LinkedIn Profile"])
        sub_id = r["Submission ID"][:8]
        att_url = r["Attachment"].strip()
        att_ext = os.path.splitext(unquote(att_url.split("?")[0]))[1] or ".pdf"
        att_path = os.path.join(OUT_DIR, "fillout_filtered", f"{idx:02d}_{safe_name(sl)}_{sub_id}_cv{att_ext}")
        if att_url:
            tasks.append((att_url, att_path))
        manifest["fillout_filtered"].append({
            "idx": idx,
            "name": r["Full Name :"].strip(),
            "slug": sl,
            "linkedin_url": r["URL to your LinkedIn Profile"].strip(),
            "college": r["College / University"].strip(),
            "qual": r["Educational Qualification"].strip(),
            "description": r["Description:"].strip(),
            "cv_path": att_path if att_url else "",
        })

ok, fail = 0, 0
with ThreadPoolExecutor(max_workers=10) as ex:
    futs = [ex.submit(download, u, p) for u, p in tasks]
    for fut in as_completed(futs):
        dest, success, msg = fut.result()
        if success:
            ok += 1
        else:
            fail += 1
            print("FAIL:", dest, msg)

manifest_path = os.path.join(OUT_DIR, "manifest.json")
with open(manifest_path, "w", encoding="utf-8") as fp:
    json.dump(manifest, fp, indent=2)

print(f"Downloaded: {ok} succeeded, {fail} failed out of {len(tasks)} total files.")
print("Manifest:", manifest_path)
