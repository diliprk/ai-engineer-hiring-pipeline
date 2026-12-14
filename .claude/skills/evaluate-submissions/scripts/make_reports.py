#!/usr/bin/env python3
"""Two shortlist reports: top N graduates and top N still-studying candidates, each with the
submission score and the resume relevancy score side by side. Run rank.py first.
usage: make_reports.py [--top 10] [--root submissions] [--outdir .]"""
import argparse, json, pathlib, sys, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rank import RW, RLABEL, W  # noqa: E402

def load(root):
    out = []
    for d in sorted(pathlib.Path(root).iterdir()):
        if not (d / "score.json").exists(): continue
        s = json.loads((d / "score.json").read_text()); m = json.loads((d / "meta.json").read_text())
        ev = json.loads((d / "evaluation.json").read_text()) if (d / "evaluation.json").exists() else {}
        rel = json.loads((d / "relevancy.json").read_text()) if (d / "relevancy.json").exists() else {}
        out.append(dict(s=s, m=m, ev=ev, rel=rel, dq=bool(ev.get("disqualified"))))
    return out

def explainer():
    wr = ", ".join(f"{RLABEL[k]} {w}" for k, w in RW.items())
    ws = ", ".join(f"{k} {v}" for k, v in W.items())
    return [
        "## What the two scores mean", "",
        f"**Submission score (/100)** rates the take-home itself: speed from invite to final submission, the demo video (were all required flows shown and explained), the AI Code Evaluation & Testing report, the code (conflict engine, MCP server and skill, frontend, engineering) and the live deployment. Weights: {ws}. Over 48 hours scores 0 for speed; a frontend AI chatbot disqualifies.", "",
        "**Relevancy score (/100)** rates the **resume**, not the take-home. It asks how well the person's past work matches what this role needs, from what the resume actually shows:",
        "- **Backend & APIs**: services, auth and databases they have built and shipped.",
        "- **Cloud deployment**: real deployments (AWS, GCP, Vercel, Render, Railway), Docker or Kubernetes, IaC, CI/CD.",
        "- **Front-end build**: React or Next.js apps they shipped.",
        "- **Front-end aesthetics**: signs of polished, good-looking UIs (live apps, portfolio, design work).",
        "- **Software testing**: test suites with counts or coverage, QA or test automation experience.",
        "- **Payment gateways**: real Stripe or Razorpay style integrations with server-side verification.", "",
        f"Each dimension is scored 0-10 and weighted ({wr}). A resume is only an indication: absence of evidence is not absence of skill, and front-end aesthetics in particular rarely shows on paper. The two scores are kept separate on purpose: one says what they delivered in 48 hours, the other what their history suggests.", ""]

def report(rows, title, label, top):
    eligible = [r for r in rows if not r["dq"]]
    eligible.sort(key=lambda r: -r["s"]["total"])
    sel = eligible[:top]
    today = datetime.date.today().isoformat()
    L = [f"# {title}", "", f"CloudNative AI (Software) Engineer Internship take-home, generated {today}. {len(eligible)} {label} candidates submitted; the top {len(sel)} by submission score are shown.", ""]
    L += explainer()
    L += ["## Top candidates", "", "| # | Candidate | **Submission /100** | **Relevancy /100** | Hours to submit | Video /25 | Report /15 | Code /40 | Deploy /10 | Education |", "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(sel, 1):
        s = r["s"]; rel = s.get("relevancy"); h = s.get("hours")
        L.append(f"| {i} | {s['name']} | **{s['total']}** | **{rel if rel is not None else 'n/a'}** | {h:.1f} | {s['video']} | {s['report']} | {s['code']} | {s['deployment']} | {r['m'].get('study_source', '')} |" if h is not None else
                 f"| {i} | {s['name']} | **{s['total']}** | **{rel if rel is not None else 'n/a'}** | n/a | {s['video']} | {s['report']} | {s['code']} | {s['deployment']} | {r['m'].get('study_source', '')} |")
    rl = sorted([r for r in sel if r["s"].get("relevancy") is not None], key=lambda r: -r["s"]["relevancy"])
    if rl:
        L += ["", f"Highest relevancy in this group: {', '.join(f'{r['s']['name']} ({r['s']['relevancy']})' for r in rl[:3])}."]
    L += ["", "## Relevancy breakdown (resume, 0-10 per dimension, sorted by relevancy)", "", "| # | Candidate | " + " | ".join(RLABEL[k] for k in RW) + " | **Relevancy** | Submission |", "|---|---|" + "---|" * (len(RW) + 2)]
    for j, r in enumerate(sorted(sel, key=lambda r: -(r["s"].get("relevancy") if r["s"].get("relevancy") is not None else -1)), 1):
        sc = (r["rel"] or {}).get("scores_0_to_10")
        L.append(f"| {j} | {r['s']['name']} | " + (" | ".join(str(sc.get(k, '')) for k in RW) if sc else " | ".join("n/a" for _ in RW)) + f" | **{r['s'].get('relevancy') if r['s'].get('relevancy') is not None else 'n/a'}** | {r['s']['total']} |")
    L += ["", "## Candidate notes", ""]
    for i, r in enumerate(sel, 1):
        s = r["s"]; L.append(f"### {i}. {s['name']}: submission {s['total']}, relevancy {s.get('relevancy') if s.get('relevancy') is not None else 'n/a'}")
        for n in r["ev"].get("notes", [])[:3]: L.append(f"- {n}")
        ev = (r["rel"] or {}).get("evidence") or {}
        strong = [f"{RLABEL[k].lower()} ({v}/10: {ev.get(k, '')})" for k, v in sorted(((r['rel'] or {}).get('scores_0_to_10') or {}).items(), key=lambda kv: -kv[1])[:2] if v >= 6]
        if strong: L.append(f"- Resume strengths: {'; '.join(strong)}")
        for f in r["ev"].get("flags", []): L.append(f"- **Flag:** {f}")
        L.append("")
    rest = eligible[top:]
    if rest: L += ["## Also submitted (below the top {})".format(top), ""] + [f"- {r['s']['name']}: submission {r['s']['total']}, relevancy {r['s'].get('relevancy')}" for r in rest] + [""]
    dq = [r for r in rows if r["dq"]]
    if dq: L += ["## Disqualified", ""] + [f"- {r['s']['name']} ({r['s']['total']}): {next((f for f in r['ev'].get('flags', []) if 'DISQUALIFIED' in f), '')}" for r in dq] + [""]
    return "\n".join(L)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--top", type=int, default=10); ap.add_argument("--root", default="submissions"); ap.add_argument("--outdir", default=".")
    a = ap.parse_args(); rows = load(a.root); out = pathlib.Path(a.outdir)
    grads = [r for r in rows if r["m"].get("study_status") == "Completed"]
    studs = [r for r in rows if r["m"].get("study_status") == "Still studying"]
    unk = [r["s"]["name"] for r in rows if r["m"].get("study_status") not in ("Completed", "Still studying")]
    note = f"\n\n---\nNot in either report (study status unknown): {', '.join(unk)}.\n" if unk else ""
    (out / "top_candidates_graduates.md").write_text(report(grads, "Top candidates: completed degree", "graduate", a.top) + note)
    (out / "top_candidates_students.md").write_text(report(studs, "Top candidates: still studying", "still-studying", a.top) + note)
    print("wrote", out / "top_candidates_graduates.md", out / "top_candidates_students.md", "| unknown status:", unk)

if __name__ == "__main__":
    main()
