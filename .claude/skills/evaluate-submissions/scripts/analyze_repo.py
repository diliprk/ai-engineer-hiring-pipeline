#!/usr/bin/env python3
"""Static, read-only metrics for one cloned submission repo. Never executes repo code.
usage: analyze_repo.py submissions/<dir>  -> writes <dir>/repo_metrics.json and prints a summary
"""
import json, os, pathlib, re, subprocess, sys

SKIP_DIRS = {".git", "node_modules", ".next", "dist", "build", "__pycache__", ".venv", "venv", "coverage", ".vercel"}
SKIP_FILES = ("package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "uv.lock")
CODE_EXT = {".py": "python", ".ts": "typescript", ".tsx": "typescript", ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript"}
SECRET_PATTERNS = {
    "google_api_key": r"AIza[0-9A-Za-z_\-]{35}", "openai_like_key": r"sk-[A-Za-z0-9]{32,}", "anthropic_key": r"sk-ant-[A-Za-z0-9_\-]{20,}",
    "private_key_block": r"-----BEGIN (RSA |EC )?PRIVATE KEY-----", "google_oauth_secret": r"GOCSPX-[A-Za-z0-9_\-]{20,}",
    "mongo_uri_with_password": r"mongodb(\+srv)?://[^:\s/]+:[^@\s]{4,}@", "github_token": r"gh[pousr]_[A-Za-z0-9]{30,}",
}

def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    return p.stdout.strip()

def walk(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            yield pathlib.Path(dp) / f

def read(p, limit=400_000):
    try:
        return p.read_text(errors="ignore")[:limit]
    except Exception:
        return ""

def main():
    d = pathlib.Path(sys.argv[1]); repo = d / "repo"
    if not (repo / ".git").exists():
        print(d.name, "no repo"); return
    files = [p for p in walk(repo) if p.name not in SKIP_FILES]
    rel = lambda p: str(p.relative_to(repo))
    loc, code_files = {}, []
    for p in files:
        lang = CODE_EXT.get(p.suffix)
        if lang:
            txt = read(p); n = sum(1 for l in txt.splitlines() if l.strip())
            loc[lang] = loc.get(lang, 0) + n; code_files.append((p, txt))
    allcode = "\n".join(t for _, t in code_files)
    low = allcode.lower()
    is_test = lambda p: bool(re.search(r"(^|/)(tests?|__tests__|spec)(/|$)|(^|/)(test_[^/]+|[^/]+\.(test|spec)\.[jt]sx?|[^/]+_test\.py)$", rel(p)))
    test_files = [p for p, _ in code_files if is_test(p)]
    test_fn = sum(len(re.findall(r"^\s*(?:async\s+)?def test_|\b(?:it|test)\(\s*['\"`]", read(p), re.M)) for p in test_files)
    front = [(p, t) for p, t in code_files if re.search(r"(^|/)(frontend|web|client|app|src/app|components)/", rel(p)) and p.suffix in (".ts", ".tsx", ".js", ".jsx")]
    front_txt = "\n".join(t for _, t in front).lower()
    chat_hits = sorted({rel(p) for p, t in front if re.search(r"calendarchat|chatmessage|sendchat|post\(['\"`]/chat|assistant['\"` ]*(role|message)", t, re.I)} |
                       {rel(p) for p, t in front if re.search(r"(^|/)[\w-]*(chat|assistant|copilot)[\w-]*\.(tsx|jsx|ts|js|vue)$", rel(p), re.I)} |
                       {rel(p) for p, t in front if re.search(r"chatbot|chat-?widget|chatwindow|chatpanel|assistant(panel|sidebar)|openai|@anthropic|generativelanguage|useChat\b|ask (ai|claude|gemini)", t, re.I)})
    mcp_files = [rel(p) for p, t in code_files if re.search(r"from mcp|import mcp|FastMCP|MCPServer|McpServer|@modelcontextprotocol|mcp-handler|createMcpHandler|StreamableHTTP|tools/list|tools/call", t)]
    skill_md = [rel(p) for p in files if p.name.upper() == "SKILL.MD"]
    skill_len = max((len(read(repo / s).split()) for s in skill_md), default=0)
    docs = [p for p in files if p.suffix.lower() in (".md", ".pdf") and re.search(r"report|evaluation|testing", p.name, re.I)]
    report = {rel(p): (len(read(p, 1_000_000).split()) if p.suffix == ".md" else "pdf") for p in docs}
    readme = next((p for p in files if p.name.lower() == "readme.md" and p.parent == repo), None)
    readme_txt = read(readme) if readme else ""
    secrets = {}
    for p in files:
        if p.suffix in (".png", ".jpg", ".ico", ".pdf", ".svg", ".woff2", ".mov", ".mp4"): continue
        t = read(p, 200_000)
        for k, rx in SECRET_PATTERNS.items():
            if re.search(rx, t): secrets.setdefault(k, []).append(rel(p))
    env_tracked = [l for l in run(["git", "ls-files"], repo).splitlines() if re.search(r"(^|/)\.env($|\.(?!example|sample|template))|service[-_]?account.*\.json|credentials\.json|token\.json", l)]
    env_history = sorted({l for l in run(["git", "log", "--all", "--diff-filter=A", "--name-only", "--format="], repo).splitlines() if re.search(r"(^|/)\.env($|\.(?!example|sample|template))|service[-_]?account.*\.json|credentials\.json", l)})
    commits = run(["git", "log", "--format=%aI|%an"], repo).splitlines()
    m = {
        "loc": loc, "files": len(files), "test_files": len(test_files), "test_functions": test_fn,
        "ci_workflows": [rel(p) for p in files if ".github/workflows" in rel(p)],
        "backend": {"fastapi": "fastapi" in low, "express/node": bool(re.search(r"from ['\"]express['\"]|require\(['\"]express", allcode)), "next_api_routes": bool(re.search(r"(^|/)(app|src/app)/api/|(^|/)pages/api/", "\n".join(rel(p) for p in files), re.M))},
        "google_calendar_api": bool(re.search(r"googleapiclient|calendar/v3|googleapis|events\(\)\.(insert|list|patch|delete)|calendar\.events", allcode)),
        "database": {"firestore": "firestore" in low, "mongodb": bool(re.search(r"pymongo|mongoose|mongodb|motor", low))},
        "conflict_logic": {"overlap_fn": bool(re.search(r"def \w*(overlap|conflict)\w*|function \w*(overlap|conflict)\w*|const \w*(overlap|conflict)\w*\s*=", allcode, re.I)),
                           "alt_slots": bool(re.search(r"(suggest|alternative|free_?slot|find_?slots|available_?slots)", low)),
                           "timezone": bool(re.search(r"zoneinfo|pytz|timezone|tzinfo|Intl\.DateTimeFormat|date-fns-tz|luxon", allcode)),
                           "working_hours": bool(re.search(r"\b(9|09):?00.*\b(18|6):?00|work(ing)?_?hours|WORK_START|business_hours", allcode, re.I)),
                           "who_holds_slot": bool(re.search(r"(conflicting|conflict)_?(with|by|owner|user|creator|booked)|booked_?by|held_?by|owner", low))},
        "mcp": {"files": mcp_files[:6], "http_mcp_route": bool(re.search(r"['\"]/mcp['\"]|/api/mcp|\[transport\]|streamable|mcp-handler", low) or any("[transport]" in rel(p) or "/mcp" in rel(p) for p in files)), "stdio_bridge": bool(re.search(r"stdio", low)), "auth_bearer_or_key": bool(re.search(r"bearer|x-api-key|api_key|authorization", low))},
        "skill_md": skill_md, "skill_md_words": skill_len,
        "frontend": {"nextjs": "next" in front_txt or (repo / "frontend" / "next.config.js").exists() or (repo / "frontend" / "next.config.mjs").exists() or (repo / "frontend" / "next.config.ts").exists(),
                     "polling": bool(re.search(r"setInterval|refreshInterval|revalidate|refetchInterval|EventSource|onSnapshot|websocket", front_txt, re.I)),
                     "google_signin": bool(re.search(r"next-auth|signIn\(|accounts\.google|google-oauth|GoogleProvider|@react-oauth|/auth/google|oauth2/v2/auth", allcode, re.I)),
                     "calendar_ui": bool(re.search(r"fullcalendar|react-big-calendar|dayview|weekview|timegrid", front_txt, re.I)),
                     "chatbot_hits": chat_hits},
        "readme_words": len(readme_txt.split()), "readme_has_setup": bool(re.search(r"setup|install|getting started|quick ?start", readme_txt, re.I)),
        "reports": report, "secrets_in_head": secrets, "env_files_tracked": env_tracked, "env_files_ever_committed": env_history,
        "commits": len(commits), "authors": sorted({c.split("|", 1)[1] for c in commits}), "first_commit": commits[-1].split("|")[0] if commits else "", "last_commit": commits[0].split("|")[0] if commits else "",
    }
    (d / "repo_metrics.json").write_text(json.dumps(m, indent=2))
    print(d.name, "| loc", sum(loc.values()), "| tests", test_fn, "in", len(test_files), "files | mcp", bool(mcp_files), "| skill", len(skill_md), "| chat_hits", len(chat_hits), "| secrets", list(secrets) or "-", "| commits", len(commits))

if __name__ == "__main__":
    main()
