# AI Engineer hiring pipeline

Claude Code skills, scripts and rubrics for screening internship applicants and evaluating their take-home submissions. Contains no applicant data.

## Contents
| Path | What it is |
|---|---|
| `CLAUDE.md` | Agent instructions and evaluation rules |
| `.claude/skills/fetch-applicant-emails/` | Read submission emails from Gmail and extract repo, Vercel and video links |
| `.claude/skills/fetch-applicant-repos/` | Clone repos, check live URLs, download demo videos |
| `.claude/skills/evaluate-submissions/` | Score code, video, report, deployment and resume; rank and report |
| `scripts/` | Download resumes and cover letters from Fillout and LinkedIn exports |
| `docs/` | Take-home brief, shortlisting rubric, interview questionnaire |

## Setup
Replace `<hiring-mailbox@yourcompany.com>`, `<github-username>` and `yourcompany.com` (the `--own-domain` default in `process_threads.py`) with your own values.

## Requirements
Python 3, `git`, `gh` (logged in), `ffmpeg`/`ffprobe`, `pdftotext`, the Antigravity CLI (`agy`) for video analysis, and either the Gmail connector or Claude in Chrome. `yt-dlp` and `gdown` are installed into `~/.cache/applicant-tools/` on first use.

## Input files (place in the repo root; all gitignored)
- `shortlisted_top_50_applicants.csv`, `filtered_out_applicants.csv`
- `linkedin_applicants_cloud-native-ai-engineer-internship_2026-12-03.csv`
- `Fillout Resume and Cover Letter Uploads - Ai Engineer Intern results.csv`
- `Fillout - Cloud Native - AI Engineer Internship - Filtered Results.csv`

File names and the assessment email subject are specific to the December 2026 round; change them in the scripts and skills for a new one.

## Known gap
`get_resume.py` reads `downloaded_documents/extracted_candidates.json` (resume text per candidate). The step that produced it was not saved as a script, so for a new round ask Claude to extract the text from the downloaded files. Without it, only the filtered-results PDFs are matched.
