# Mitradeep Technologies Website

FastAPI + Jinja2 + SQLite web application for **Mitradeep Technologies** featuring:
- **8 Core IT Services** (Web, Mobile Apps, Custom SaaS, AI & Automation, Cloud-Based Solutions, Salesforce & ServiceNow, UI/UX Design, Digital Marketing & SEO)
- **12 Ready-to-Launch White-Label Software Products** with category tabs and live search
- **Reactive UI**: Dark/light theme toggle (saved in `localStorage`), scroll progress bar, scroll-spy nav, interactive hero dashboard tabs, animated stat counters, copy-to-clipboard contact cards, live message counter, and toast notifications
- **WhatsApp Direct Chat** (`+91 88904 27707`, short link `/wa`) & **Mitradeep AI Agent** (`POST /api/chat`, English & Hinglish)
- **Enquiry Form** persisted safely to SQLite (`data/enquiries.db`) with Reference ID
- **Security Hardening**: Strict CSP, CSRF tokens, same-origin checks, `TrustedHostMiddleware`, rate limiting, honeypot spam trap, parameterized SQL, and XSS-safe DOM rendering

## Run Locally (Windows PowerShell)

```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```

Open `http://127.0.0.1:8000`.

## Deploy on Render

This repository includes `render.yaml`, `Procfile`, and `runtime.txt` ready for one-click Blueprint or Web Service deployment on [Render](https://render.com):

1. Push this repo to GitHub.
2. In Render Dashboard, click **New → Blueprint** (or **New → Web Service**).
3. Select the `mitradeep` repository.
4. Render automatically configures Python `3.12.8`, builds `requirements.txt`, starts `uvicorn`, enables `MITRADEEP_HTTPS=1`, includes `RENDER_EXTERNAL_HOSTNAME` in `ALLOWED_HOSTS`, and monitors `/healthz`.

> **Database Note:** Render's Free tier uses an ephemeral filesystem, so `data/enquiries.db` resets on redeploys/restarts. Attach a Render Persistent Disk or connect managed PostgreSQL for permanent production enquiry storage.

## View SQLite Enquiries Locally

```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('data/enquiries.db'); print('\n'.join(str(r) for r in c.execute('SELECT * FROM Contacts ORDER BY Id DESC')))"
```
