# Technical Assessment: CloudNative AI (Software) Engineer Internship

**Role:** CloudNative AI (Software) Engineer Intern (Remote) | **Time Limit:** 48 Hours | **Submission Mode:** GitHub + Live Deployment (Vercel + Cloud API/MCP) + Split-Screen Video Demo

---

## 1. Assessment Overview & Objective

Welcome to the take-home technical assessment for the **CloudNative AI (Software) Engineer Internship**. In line with our engineering philosophy—*no interviews, no quizzes, just show us your skills*—this challenge evaluates your ability to build, integrate, and deploy an AI-native cloud application within 48 hours.

You are tasked with building a **Multi-User Shared Google Calendar System with Real-Time Conflict Detection and an AI Skill / MCP Integration**. The solution consists of three connected parts:

* **Backend API & Cloud Database:** Synchronizes CRUD operations with a **Shared Google Calendar** via the Google Calendar API, enforces timezone-aware conflict detection across users, and computes alternative open slots.
* **Custom Frontend Web Application (Deployed on Vercel):** Displays the shared Google Calendar cleanly on your own website, allows manual event creation/editing with real-time conflict warnings, and reflects every change made externally via Google Calendar or the AI agent.
* **AI Skill / MCP Server (Used inside Google Gemini or Claude Desktop / `claude.ai`):** Connects your backend API to **Google Gemini (`gemini.google.com`)** or **Claude Desktop / `claude.ai`** so users can issue **voice commands** (or text) directly inside the Gemini/Claude chat window to **add, edit, and remove** events on the shared Google Calendar, receiving proactive conflict alerts and alternative time slot recommendations.

> **<span style="color: #dc2626;">CRITICAL REQUIREMENT — NO AI CHATBOT IN YOUR FRONTEND:</span>** **<span style="color: #dc2626;">Do NOT build or embed an AI chatbot, chat widget, or LLM prompt box inside your custom frontend website.</span>** Your custom frontend is strictly a visual calendar and manual scheduling UI. All natural-language and voice-command interactions **MUST happen inside the official Google Gemini web/app (`gemini.google.com`) or the Claude Desktop app / `claude.ai`** using your Skill / MCP server.

---

## 2. Test Environment & GCP Setup (Free Tier — No Billing Card Required)

1. **Google Cloud Console Setup (No Billing Account Needed):**
   * Create a new **GCP Project** in the Google Cloud Console.
   * Enable the **Google Calendar API** and configure **OAuth 2.0 credentials** (scopes: `https://www.googleapis.com/auth/calendar.events` and `https://www.googleapis.com/auth/calendar.readonly`).
   * **Note on Billing:** **Standard Tier access to the Google Calendar API in a new GCP project is completely free and does NOT require adding a billing account or credit card** (if usage exceeds free Standard Tier quotas, requests are throttled rather than billed). Free hosting tiers (e.g., Vercel, Railway, MongoDB Atlas free tier, Firebase Spark) are sufficient for this assessment. *Optional:* If you prefer to use paid GCP compute services (such as Cloud Run beyond free limits), you may optionally activate a GCP [free tier \$300 credits](https://docs.cloud.google.com/free/docs/free-cloud-features) trial account (a refundable verification charge—typically ₹2 on a credit card—may apply depending on your payment method).
2. **Shared Google Calendar Provisioning (2 Google Accounts):**
   * Use **at least 2 Google accounts** (e.g., two existing personal Gmail accounts—User A and User B).
   * User A creates a **Shared Google Calendar** in `calendar.google.com` and shares it (with **Make changes to events** permission) with User B.
3. **Multi-User Access Without Password Sharing:**
   * Add both Google accounts as **Test Users** in your GCP OAuth Consent Screen so both users can sign in and **add, edit, and remove** events on the shared calendar—both via your Vercel frontend and via their own **Google Gemini (`gemini.google.com`)** or **Claude Desktop / `claude.ai`** session—triggering cross-user conflict detection when bookings overlap.
   * **<span style="color: #dc2626;">Do NOT submit any Gmail account login credentials or passwords.</span>** Multi-user behavior across both accounts is verified through your video demo.

---

## 3. Functional & Technical Requirements

### 3.1 Backend & Cloud Database (FastAPI / Node.js + Firestore / MongoDB)

* **Tech Stack:** Python (**FastAPI** strongly preferred) or Node.js, backed by a cloud database (**Firebase Firestore** or **MongoDB Atlas**).
* **Google Calendar Sync & State Management:** Implement CRUD endpoints (`GET /events`, `POST /events`, `PATCH /events/{id}`, `DELETE /events/{id}`) that synchronize with the **Google Calendar API** while maintaining event metadata (creator/user identity, timestamps, conflict logs) in your cloud database.
* **Conflict Detection Engine:** Before creating or modifying any event, the backend must check for overlapping time intervals across all users on the shared calendar (accounting for time zones, e.g., IST/UTC, and treating exact back-to-back boundaries like `14:00–15:00` and `15:00–16:00` as non-conflicting).
* **Smart Resolution Logic:** When a conflict is detected (e.g., User B tries to book 2:00 PM–3:00 PM when User A already booked 2:30 PM–3:30 PM), the API must reject or flag the booking, identify **who** holds the conflicting slot, and compute at least **2 alternative available time slots** on the same day within normal working hours (e.g., 9:00 AM–6:00 PM local time, or clearly documented bounds).
* **Live Cloud Deployment & Speed:** Deploy your backend API with HTTPS enabled so both your Vercel frontend and your Skill/MCP server can reach it reliably. Avoid cold-start delays during your demo (note: Render's free tier sleeps and can be very slow to retrieve events—prefer **Vercel Serverless Functions**, **Cloud Run**, **Railway**, or an always-warm instance).

### 3.2 Custom Frontend Web Application (Next.js / React on Vercel)

* **Deployment on Vercel:** Deploy the frontend on **Vercel** for fast page loads and snappy event retrieval/refreshing.
* **Authentication:** Implement Google Sign-In so both Google accounts (User A and User B) can log in seamlessly and clearly attribute ownership on every event.
* **Shared Calendar View & Live Reflection:** Display a clean, interactive calendar interface (day/week view) showing all events from the shared Google Calendar, color-coded or badged by user. Include **automatic polling/revalidation** (e.g., every 3–5 seconds, or WebSockets/SSE/Firestore realtime listeners) plus a manual Refresh button so changes triggered from Gemini/Claude appear automatically on your website.
* **Manual Event Creation, Editing & Removal:** Provide modals/forms to manually create, edit, and delete events (Title, Start Time, End Time, Time Zone, Description).
* **UI Conflict Alert & Suggestions:** If a manual creation or edit overlaps with an existing booking, display a clear visual warning in the UI stating *who* booked the overlapping slot, the conflicting time range, and clickable one-click suggestions for alternative open slots.
* **<span style="color: #dc2626;">Strictly No Frontend AI Chatbot:</span>** **<span style="color: #dc2626;">Your custom frontend must NOT include any AI chat interface, assistant sidebar, or natural-language command box.</span>**

### 3.3 AI Skill & MCP Integration (Google Gemini or Claude Desktop / `claude.ai`)

* **Required Host Platforms (Choose One):**
  * **Option A — Claude Desktop App or `claude.ai`:** Build a custom **Model Context Protocol (MCP)** server (local `stdio` via `claude_desktop_config.json` for Claude Desktop, or a remote HTTPS **Streamable HTTP** `/mcp` endpoint configured as a Custom Connector in `claude.ai`) paired with a `SKILL.md` workflow guide.
  * **Option B — Google Gemini Web/App (`gemini.google.com`):** Build and deploy a remote **Streamable HTTP** MCP server over HTTPS (`/mcp` endpoint) connected to Gemini Apps as a custom app/MCP integration, paired with a `SKILL.md` package (`.agents/skills/<skill-name>/SKILL.md`) so the workflow executes inside the `gemini.google.com` chat window. *(Note: A standalone `SKILL.md` prompt file without an MCP server cannot make HTTP calls from `gemini.google.com` to your backend.)*
* **Mandatory Voice-Command Operations (All 3 Must Be Demoed):**
  Using **voice commands** (via OS voice dictation such as macOS Dictation / Windows Voice Typing, or native voice input in the Gemini/Claude app) inside the Gemini or Claude chat window, each user must be able to:
  1. **Add an event** — e.g., *"Schedule a 1-hour design sync tomorrow at 3 PM IST."*
  2. **Edit an event** — e.g., *"Move my architecture review to 4:30 PM today."*
  3. **Remove an event** — e.g., *"Cancel the design sync tomorrow at 3 PM."*
* **Conversational Conflict Handling:** When an AI-initiated **add** or **edit** triggers a conflict on your backend, the agent must clearly inform the user (e.g., *"That time slot overlaps with User A's booking from 2:30 PM to 3:30 PM IST"*), present the alternative free slots computed by your API, and book the user's chosen alternative in the next turn.
* **Secure MCP-to-Backend Auth:** Authenticate MCP requests to your backend via an environment-configured bearer token / user-scoped API key (never hardcode secrets in Git).

---

## 4. Recommended 48-Hour Execution Timeline

| Time Window | Milestone | Key Deliverables |
| :--- | :--- | :--- |
| **Hours 0 – 2** | GCP & Shared Calendar Setup | Create GCP project (no billing card needed), enable Google Calendar API, set up OAuth 2.0 credentials, create the Shared Google Calendar (shared between User A & User B), and initialize GitHub repo. |
| **Hours 2 – 12** | Backend API & Conflict Engine | Build FastAPI/Node.js CRUD endpoints, integrate Google Calendar API + Firestore/MongoDB, implement timezone-aware overlap detection and working-hours slot suggestions, and write unit tests. |
| **Hours 12 – 22** | Frontend Web App (Vercel) | Build Next.js/React calendar UI (Day/Week view, user badges, manual add/edit/delete, conflict banners, auto-refresh polling) with **zero frontend chatbots**, and deploy to **Vercel**. |
| **Hours 22 – 32** | MCP Server, Skill & Cloud Hosting | Deploy backend/MCP over HTTPS (Streamable HTTP or local `stdio` for Claude Desktop), write `SKILL.md`, connect to **Google Gemini (`gemini.google.com`)** or **Claude Desktop / `claude.ai`**, and test voice commands (Add, Edit, Remove + Conflict resolution). |
| **Hours 32 – 48** | End-to-End Testing, Report & Split-Screen Video | Run 2-user conflict tests across both Google accounts, write the AI Code Evaluation & Testing Report, record the 3–5 minute split-screen voice-narrated demo, and submit. |

---

## 5. Deliverables & Submission Checklist

Ensure all five items below are included before the 48-hour deadline:

1. **GitHub Repository:** Clean, well-documented source code (frontend, backend, MCP server, and `SKILL.md` / plugin config files) with a comprehensive `README.md` setup guide.
2. **Live Application URLs:** Publicly accessible **Vercel** frontend URL and deployed backend/MCP API URL (plus setup instructions for connecting your MCP server / Skill to Gemini or Claude Desktop).
3. **Reviewer Demo Access:** Instructions for reviewers to inspect the live frontend (e.g., shared calendar preview or OAuth test-user onboarding—**never send Gmail account passwords**; multi-user behavior across both accounts is verified in your video walkthrough).
4. **AI Code Evaluation & Testing Report (Markdown/PDF):**
   * Which AI coding assistants you used (e.g., Antigravity CLI, Claude Code, Cursor) and how you prompted them.
   * Edge cases or bugs introduced by AI-generated code (e.g., timezone mismatches, OAuth token refresh issues, sync race conditions) and how you fixed them.
   * Automated unit/integration test results for the conflict detection and slot-suggestion logic.
5. **Split-Screen Video Walkthrough with Voiceover (3–5 Minutes):**
   Record a clear, voice-narrated screen recording (using live mic narration or tools like OpenMontage, ElevenLabs, Descript, Clipchamp, or VEED) arranged in the **exact split-screen layout below** so reviewers can see synchronization across all three surfaces simultaneously:

   ```text
   +-----------------------------------+-----------------------------------+
   |                                   |  TOP-RIGHT:                       |
   |  LEFT HALF:                       |  Official Google Calendar         |
   |  Google Gemini (gemini.google.com)|  (calendar.google.com)            |
   |  OR Claude Desktop / claude.ai    |  showing events added/edited/     |
   |  chat window                      |  removed in real time             |
   |                                   +-----------------------------------+
   |  Candidate uses VOICE COMMANDS    |  BOTTOM-RIGHT:                    |
   |  via their Skill / MCP server to: |  Candidate's Custom Frontend UI   |
   |   1. Add an event                 |  (deployed on Vercel) reflecting  |
   |   2. Edit/reschedule an event     |  the exact same calendar changes  |
   |   3. Remove/delete an event       |  & manual conflict alerts         |
   |   4. Trigger & resolve a conflict |  (NO AI chatbot in this window)   |
   +-----------------------------------+-----------------------------------+
   ```

   * **Must verify in the video:**
     * Both Google accounts (User A & User B) interacting with the shared calendar—showing both people able to **add, edit, and remove** events (via voice commands in Gemini/Claude and/or the Vercel UI).
     * At least one cross-user scheduling conflict triggered between the two accounts and resolved via an AI-suggested alternative slot.
     * Both **Google Calendar (`calendar.google.com`)** (top-right) and your **Vercel custom frontend** (bottom-right) updating accurately to reflect every change.
     * Manual conflict detection working in your Vercel frontend UI.

---

## 6. Evaluation Rubric

| Criteria | Weight | What We Look For |
| :--- | :--- | :--- |
| **Backend & Conflict Logic** | 30% | Accurate Google Calendar API sync, clean FastAPI/Node.js architecture, cloud DB persistence, timezone accuracy, and smart alternative slot generation. |
| **Gemini / Claude Skill & MCP Integration** | 25% | Working MCP server + `SKILL.md` integrated inside `gemini.google.com` or Claude Desktop / `claude.ai`; reliable voice-driven Add, Edit, Remove, and conversational conflict resolution across both users. |
| **Frontend UX (Vercel) & Live Sync** | 20% | Fast Vercel deployment, clean shared calendar UI, manual conflict alerts, automatic reflection of external AI/Google Calendar edits, and **no frontend AI chatbot**. |
| **Cloud Deployment & Security** | 15% | Stable HTTPS deployment with low latency/cold-start avoidance, clean OAuth handling, and zero hardcoded secrets or shared passwords. |
| **Split-Screen Video, Testing & AI Report** | 10% | Clear 3–5 min split-screen narrated video proving end-to-end sync across Gemini/Claude, `calendar.google.com`, and Vercel for both accounts; solid test coverage and thoughtful AI debugging notes. |
