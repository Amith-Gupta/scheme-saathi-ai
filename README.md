# Scheme Saathi AI – Voice-First Government Services for Every Indian

**Developed by Team BHARAT INNOVATORS**

**Scheme Saathi AI** is a voice-first civic assistant MVP designed to help Indian citizens discover central and state welfare schemes, check eligibility deterministically, understand benefits and required documents, and listen to step-by-step guidance in **6 Indian languages**: **English, Hindi (हिन्दी), Telugu (తెలుగు), Tamil (தமிழ்), Kannada (ಕನ್ನಡ), and Malayalam (മലയാളം)**.

---

## Architecture & Tech Stack

- **Frontend:** React 19 + Vite + Tailwind CSS v4 + Lucide Icons
- **Voice Input:** Browser Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) with `en-IN`, `hi-IN`, `te-IN`, `ta-IN`, `kn-IN`, `ml-IN` recognition
- **Voice Output:** Browser Speech Synthesis API (`window.speechSynthesis`) with automatic language voice matching & per-message playback controls
- **Backend:** Python Flask + Flask-CORS REST API
- **Database:** SQLite (`scheme_saathi.db`) storing curated scheme records, multilingual translations, and chat session history
- **AI Engine:** Configurable LLM integration (Google Gemini or any OpenAI-compatible API via environment variables) grounded strictly in SQLite scheme records, with an automatic **Grounded Local SQLite Assistant** fallback when no `LLM_API_KEY` is configured

---

## Folder Structure

```text
scheme-saathi-ai/
├── README.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── run.py
│   ├── app/
│   │   ├── __init__.py        # Flask app factory, CORS, DB setup
│   │   ├── config.py          # Environment-based config (no hardcoded keys)
│   │   ├── db.py              # SQLite schema, seeding & queries
│   │   ├── seed_data.py       # 17 verified Central schemes + 2 clearly labeled [SAMPLE DEMO] state schemes
│   │   ├── eligibility.py     # Deterministic eligibility rule evaluator
│   │   ├── llm_service.py     # Configurable LLM RAG, opt-in profile & group search isolation, multilingual fallback
│   │   └── routes.py          # /api/health, /api/schemes, /api/discover, /api/eligibility, /api/chat, /api/chat/sessions
│   └── tests/
│       └── test_api.py        # Pytest integration suite
└── frontend/
    ├── .env.example
    ├── index.html
    ├── package.json
    ├── vite.config.js         # Proxies /api to http://127.0.0.1:5000 in dev
    └── src/
        ├── App.jsx
        ├── index.css
        ├── constants/languages.js
        ├── hooks/
        │   ├── useSpeechRecognition.js
        │   └── useSpeechSynthesis.js
        ├── services/api.js
        └── components/
            ├── Navbar.jsx
            ├── HeroLanding.jsx
            ├── Footer.jsx
            ├── MobileNav.jsx
            ├── LanguageFlowPage.jsx
            ├── ChatAssistant.jsx
            ├── ProfileWizardPage.jsx
            ├── ResultsPage.jsx
            ├── SchemeCard.jsx
            └── SchemeDetailsPage.jsx
```

---

## Data Verification & Transparency

- **Verified Central Schemes (`verified_central`):** 17 Central welfare schemes curated from verified official portals including `pmkisan.gov.in`, `pmfby.gov.in`, `pmjay.gov.in`, `pmaymis.gov.in`, `pmayg.nic.in`, `pmuy.gov.in`, `nsiindia.gov.in`, `mudra.org.in`, `pmjdy.gov.in`, `npscra.nsdl.co.in`, `scholarships.gov.in`, `pmvishwakarma.gov.in`, `pmsuryaghar.gov.in`, `eshram.gov.in`, `pmmvy.wcd.gov.in`, `nsap.nic.in`, and `pmsvanidhi.mohua.gov.in`.
- **Sample State Data (`sample_demo`):** Two illustrative state-level records (`myscheme.gov.in` reference) are included strictly to demonstrate state-level discovery filtering and are explicitly badged **`[SAMPLE DEMO]`** in both the UI and API responses.
- **No Fabricated Rules & Privacy-First Search:** Eligibility assessment separates verifiable profile checks (age, gender, state, area, occupation, income ceiling) from criteria requiring external portal checks. Saved profile data is opt-in only—general and group-specific queries run in **General Search Mode** unless the user explicitly enables **Use Registered Profile** or submits the Profile Wizard.
- **Voice & Session UX:** Each new browser tab starts a fresh empty chat (`sessionStorage`) while keeping past conversations accessible in SQLite history. **Auto Listen (ON/OFF)** speaks newly generated replies without replaying historical transcripts.

---

## Setup & Running Locally

### 1. Backend (Flask + SQLite)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Optional: add your LLM_API_KEY in .env
python run.py
```

The Flask API starts on `http://127.0.0.1:5000` and automatically initializes `scheme_saathi.db`.

#### Configuring an Optional LLM API Key

Edit `backend/.env` (never commit `.env` or put keys in source code):

```env
# Option A: Google Gemini
LLM_PROVIDER=gemini
LLM_API_KEY=your_gemini_api_key_here
LLM_MODEL=gemini-3.5-flash-lite

# Option B: OpenAI or OpenAI-compatible (Groq / OpenRouter / Ollama)
# LLM_PROVIDER=openai_compatible
# LLM_API_KEY=your_api_key_here
# LLM_MODEL=gpt-4o-mini
# LLM_BASE_URL=https://api.openai.com/v1
```

If `LLM_API_KEY` is left blank, the backend automatically runs in **Grounded Local Mode** using deterministic SQLite retrieval and multilingual templates.

### 2. Frontend (React + Vite + Tailwind)

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in Chrome or Edge (recommended for Web Speech API microphone support).

---

## Running Tests

### Backend Tests

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

### Frontend Lint & Production Build

```bash
cd frontend
npm run lint
npm run build
```

---

## Running with Docker Compose

You can run the full stack cleanly via `docker-compose.yml` without committing any secrets (when `LLM_API_KEY` is blank, the backend automatically operates in **Grounded Local Mode**):

```bash
cp .env.example .env   # Optional: set LLM_API_KEY in .env
docker compose up --build
```

- **Frontend (Nginx + React build):** `http://localhost:8080`
- **Backend API (Gunicorn + Flask + persistent volume):** `http://localhost:5000/api/health`

---

## Production Deployment

### Option A: AWS (`ap-south-1` – Mumbai)

1. **Backend Container (AWS App Runner / ECS / EC2):**
   - Build from `backend/Dockerfile` (`gunicorn "app:create_app()" --bind 0.0.0.0:5000 --workers 1 --threads 4`).
   - Mount persistent storage at `/app/data` (or EBS volume for EC2 / EFS) and set `DATABASE_PATH=/app/data/scheme_saathi.db`.
   - Set environment variables: `FLASK_ENV=production`, `LLM_PROVIDER=gemini`, `LLM_MODEL=gemini-3.5-flash-lite`, `LLM_API_KEY=<secret>`, `CORS_ORIGINS=https://<your-frontend-domain>`.
2. **Frontend Static Site (Amazon S3 + CloudFront or Nginx container):**
   - Build `frontend/` with `VITE_API_BASE_URL=https://<your-backend-domain>` and serve `dist/` with SPA fallback (`index.html`).

### Option B: Render + Vercel

### 1. Backend on Render (Python Web Service)

1. Connect the GitHub repository (`https://github.com/Amith-Gupta/scheme-saathi-ai`) on Render.
2. Set **Root Directory** to `backend`.
3. Set **Build Command**:
   ```bash
   pip install -r requirements.txt
   ```
4. Set **Start Command**:
   ```bash
   gunicorn "app:create_app()" --bind 0.0.0.0:$PORT --workers 1 --threads 4
   ```
5. Set **Health Check Path** to `/api/health`.
6. *(Recommended for persistent chat history)* Attach a **Render Persistent Disk** mounted at `/var/data` and set `DATABASE_PATH=/var/data/scheme_saathi.db`. Keep `--workers 1` to prevent SQLite write lock contention.
7. Configure Render **Environment Variables** (never commit secrets):
   - `FLASK_ENV=production`
   - `LLM_PROVIDER=gemini`
   - `LLM_MODEL=gemini-3.5-flash-lite`
   - `LLM_API_KEY=<your Gemini API key>`
   - `LLM_TIMEOUT_SECONDS=25`
   - `DATABASE_PATH=/var/data/scheme_saathi.db` *(or `scheme_saathi.db` on ephemeral free tier)*
   - `CORS_ORIGINS=https://<your-vercel-domain>.vercel.app,http://localhost:5173`

### 2. Frontend on Vercel (React + Vite)

1. Import the same GitHub repository on Vercel.
2. Set **Root Directory** to `frontend` (Framework Preset: **Vite**).
3. **Build Command:** `npm run build` · **Output Directory:** `dist`.
4. Add Vercel **Environment Variable**:
   - `VITE_API_BASE_URL=https://<your-render-service>.onrender.com` *(no trailing slash)*
5. Deploy Vercel, then ensure `CORS_ORIGINS` on Render includes the final `https://<your-vercel-domain>.vercel.app` origin.


