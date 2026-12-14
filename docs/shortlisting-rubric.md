# Shortlisting rubric (stage 1: before the take-home)

Scores every applicant out of 100 from LinkedIn screener data, resumes and cover letters, to decide who gets the take-home invite.

| Dimension | Max | Key Signals Checked |
| :--- | :---: | :--- |
| **Backend & Cloud DB** | 30 | Python/FastAPI (or Node.js), Firestore / MongoDB Atlas / Supabase, REST CRUD, OAuth 2.0, Google APIs, conflict/validation logic, `pytest`/automated tests |
| **AI, MCP & Agent Tooling** | 25 | MCP servers, tool-calling agents (`LangGraph`, `Google ADK`), Gemini / Claude APIs, AI coding tools (`Claude Code`, `Cursor`, `Antigravity`, `Copilot`), `SKILL.md` |
| **Frontend & Live Sync** | 20 | Next.js / React, TypeScript, Vercel deployment, real-time sync (WebSockets, SSE, polling, Firestore realtime), Google Sign-In |
| **Cloud Deployment & Readiness** | 15 | Live cloud deployments (Vercel, Cloud Run, Railway, GCP/AWS), internships, screener readiness (`Q2` 40h, `Q3` Cloud API, `Q4` 36h test, `Q5` Cloud DB, early `Q9` test date) |
| **Instruction Following & Writing** | 10 | Uploaded both resume & cover letter to Fillout (`Q1`), specific cover letter vs. generic fluff or pasting a duplicate resume |

## Score bands (December 2026 round, top 50)
| Tier | Ranks | Score | Meaning |
|---|---|---|---|
| 1 | 1-18 | 65-83 | Invite to the take-home immediately |
| 2 | 19-36 | 50-64 | Strong contenders with one or two clear gaps |
| 3 | 37-45 | 41-49 | Specialist backups: strong in one key area, notable gaps elsewhere |
| 4 | 46-50 | provisional | LinkedIn-only standouts: invite only after receiving a resume |

## Filtering rules
These counted against applicants. They were not all hard gates: some shortlisted applicants answered No to Q3 or Q5.

- **Instructions not followed:** no resume and cover letter uploaded to Fillout (including answering Q1 "Yes" without uploading).
- **Screeners failed:** Q2 (40 hours a week), Q3 (cloud API deployment), Q4 (take-home this week), Q5 (cloud database).
- **Role mismatch, even with an upload:** profiles with no AI or software build work, such as pure DevOps/SysAdmin, pure frontend/SEO, cybersecurity/QA, data annotation or analytics only.
- **Weak fit:** no AI/LLM experience, no backend or frontend depth, or no cloud deployments.
- **Late dates:** a late test or start date weakens an otherwise similar profile.

## Checks before inviting
- A resume pasted into the cover letter field, or a document that does not match the applicant, needs verification.
- Unreadable uploads (for example HTTP 403): ask for the files again instead of rejecting.
- Screener answers that contradict the resume, or obvious date typos, should be confirmed.
