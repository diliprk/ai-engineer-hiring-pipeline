# Rubric (100 points). Owner-defined criteria, weights proposed by Claude: adjust here and in rank.py `W`.

| Component | Pts | How it is scored |
|---|---|---|
| **Speed** | 10 | `invite_sent` -> `submitted_at` (both in `meta.json`, IST). <=12 h = 10, linear to 4 at 48 h, >48 h = 0. Computed by `rank.py`. |
| **Video / presentation** | 25 | Antigravity (`agy`, Gemini) watches the video + audio and returns scores 0-10 for clarity of explanation (20%), coverage of required flows (60%: was everything asked for shown AND explained), split-screen layout (10%), polish (10%). **No voice-over at all => video capped at 5/25 (owner rule).** Text-to-speech, AI-generated narration/slides and AI-made videos are NOT penalised (owner: a plus); content and completeness are what matter. Required flows: voice add/edit/remove via MCP, cross-user conflict + alternative slot, manual conflict in the Vercel UI, both calendars live. |
| **AI Code Evaluation & Testing Report** | 15 | completeness of the 3 required parts (assistants+prompting, bugs from AI code + fixes, automated test results) /6; specificity (real, named bugs and fixes, not generic) /5; test evidence (counts, commands, real output) /4. Read the report in the repo/PDF. |
| **Codebase** | 40 | backend + conflict engine /15 (half-open overlap incl. back-to-back, tz-aware, who holds the slot, >=2 alternative slots in working hours, Google Calendar sync, DB metadata); MCP + SKILL.md /10 (tools for add/edit/remove/find slots, auth to backend, remote /mcp or stdio, per-user keys); frontend /8 (calendar day/week, 3-5 s polling + refresh, create/edit/delete, conflict banner with one-click slots, Google sign-in, **no AI chatbot = hard requirement**); engineering /7 (tests actually present, CI, no committed secrets, README). Use `analyze_repo.py` metrics, then read the conflict engine and MCP server yourself. Never run candidate code. |
| **Live deployment & security** | 10 | URLs up /3; auth enforced, no unintended open data /3; latency and cold start /2; reviewer access instructions /2. Read-only GET probes only. |

Hard rules / flags (do not silently adjust; report them):
- AI chatbot in the frontend => disqualifying flag.
- Secrets committed (not `.env.example` placeholders) => flag and deduct from engineering/deployment.
- Repo not accessible to `<github-username>` => cannot score code/report/deployment (0), flag as incomplete.
- Submitted after 48 h of the candidate's own invite => speed 0, flag.
- Video metadata (Drive createdTime) older than the assessment => flag for human verification, do not accuse.

## Availability (informational column, not scored)
`meta.json` carries `study_status` (Still studying / Completed / Unknown) and `study_source`, taken from the Fillout "Degree Status" / "final semester" fields (match by email or LinkedIn URL; fall back to LinkedIn education years). rank.py shows it as the "Studying?" column. Owner's reasoning: a student may take breaks for academic work, a graduate is fully free. Not part of the 100 points; use it as a tie-breaker or a question for the interview.

## Resume relevancy (separate table, /100, not part of the submission score)
Owner's question: does the resume suggest the person is good at these? Each dimension 0-10 from the resume only, weights in `rank.py` `RW`:
| Dimension | Weight | What earns points |
|---|---|---|
| Backend & APIs | 20 | FastAPI/Node/Spring services, auth, DBs, shipped APIs, professional backend work |
| Cloud deployment | 20 | Real deployments: AWS/GCP/Vercel/Railway, Docker/K8s, Terraform/IaC, CI/CD, DR, DevOps roles |
| Front-end build | 15 | React/Next.js/TypeScript apps actually shipped, responsive UI, state/data handling |
| Front-end aesthetics | 10 | Evidence of polished, good-looking UIs: live deployed apps, portfolio site, design systems/Tailwind/animation, design awards. Resumes rarely show this, so most score low; absence of evidence is not absence of skill |
| Software testing | 20 | pytest/JUnit/Vitest/Playwright with counts or coverage, QA/test internships, load/property tests |
| Payment gateways | 15 | Real Stripe/Razorpay/PayPal-style integrations with server-side verification (deployed beats toy; crypto-only or 'finance app' without a gateway scores low) |
Anchors: 9-10 = strong shipped evidence with numbers; 6-8 = solid project or job evidence; 3-5 = mentioned, thin or basic; 1-2 = a keyword only; 0 = nothing. No resume on file => n/a (not 0).
