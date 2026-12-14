# Interview questionnaire: CloudNative AI (Software) Engineer Internship

Part A is for every candidate. Add a Part B per candidate with gaps and discrepancies found in their email, repo, video and resume.

---

## Part A: General questions (all candidates)

**Availability and logistics**

1. Are you still studying? Which semester are you in, and when do you finish?
2. Does your college allow this internship (for credit, "on duty", or just leave)? Do you need an offer letter or contract signed, and approval from a professor?
3. Do you have to be physically present on campus for project reviews, exams or viva days? How often (weekly, only in April), and which days?
4. Is this internship connected to your final-year project, or is your project already done?
5. What start date works for you (e.g. 14 or 15 December)? Can you do 40 hours a week?

**Skills and experience**

6. If the resume lacks JavaScript or TypeScript: How will you handle end-to-end full-stack work, including building and testing it? What web projects have you done that are not on your resume?
7. Which AI coding tools do you use day to day (Claude Code, Antigravity, Copilot, Cursor)? Which subscription or plan, for how long, and who pays? Which one did you use for this project?
8. Do you know spec-driven development (writing a detailed spec before coding, with tools such as OpenSpec)? Have you used it? How do you plan a new project before you start building?
9. Have you deployed an MCP server before this project, or only used MCP tools inside an IDE (for example Vercel or GitHub connectors in Claude Code)?

**Their submission: ask them to share their entire screen**

10. Where is each part hosted (frontend, FastAPI or other backend, MCP server, database)? How did you set up the cloud account: free tier, trial, or a payment method?
11. How is the Google Calendar set up? Who owns the shared calendar, how did you give the second user access (calendar sharing and the OAuth or GCP project), and which scopes does the app request? Did you hit the "unverified app" warning, and how did you get past it?
12. Frontend: which UI libraries or component sets did you use, and did you tell the AI to use them or did it choose? Why Next.js or React?
13. How did you make the demo video: which tools, which voice (own or text-to-speech), and how did you add subtitles or edits? Could you reproduce it?
14. Show your MCP setup: the connector or plugin configuration, permissions, and the list of tools. Can a second user connect the same way, or is it tied to one account?
15. Live demo, in order:
    1. Create an event by text or voice. Give it a clear name.
    2. Create an overlapping event, show the conflict and the suggested slots, and pick one.
    3. Edit an event, then delete an event.
    4. Repeat the conflict from the second user's account and from the web UI.

**Close**

16. What questions do you have about the work, the team, or the offer?

Tips: ask candidates to name test events clearly, and say up front that they must share their entire screen (window-by-window sharing hides the switching between windows).

### Optional extras

17. Which parts of the code did you write yourself, and which did the AI generate? What did you change by hand? Pick one bug from your AI report: how did you find it, and how did you check the fix?
18. What happens if two users book the same slot at the same moment? Where is that enforced?
19. Why do you compare times in UTC, and why is the interval half-open? What happens when one event ends exactly when the next begins?
