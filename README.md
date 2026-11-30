# 🤝 Scheme Saathi AI

### Voice-First Government Services for Every Indian

<div align="center">

![Scheme Saathi AI](docs/screenshots/home-dashboard.png)

[![Live Frontend](https://img.shields.io/badge/Live%20Frontend-AWS%20Mumbai-orange?style=for-the-badge&logo=amazonaws)](https://n7gquy6zk2.execute-api.ap-south-1.amazonaws.com)
[![Live API](https://img.shields.io/badge/Live%20API-AWS%20EC2-blue?style=for-the-badge&logo=amazonaws)](https://bvrujci425.execute-api.ap-south-1.amazonaws.com/api/health)
[![Backend Tests](https://img.shields.io/badge/Tests-13%2F13%20Passing-brightgreen?style=for-the-badge&logo=pytest)](backend/tests/test_api.py)
[![Languages](https://img.shields.io/badge/Languages-6%20Indian-purple?style=for-the-badge)](frontend/src/constants/languages.js)
[![Docker](https://img.shields.io/badge/Docker-Compose%20Ready-2496ED?style=for-the-badge&logo=docker)](docker-compose.yml)
[![Demo Video](https://img.shields.io/badge/Demo%20Video-YouTube-red?style=for-the-badge&logo=youtube)](https://youtu.be/C4UMD5TVrdI)

</div>

---

## 🎬 Demo Video

[![Scheme Saathi AI – Demo](https://img.youtube.com/vi/C4UMD5TVrdI/maxresdefault.jpg)](https://youtu.be/C4UMD5TVrdI)

▶️ **Watch the full demo:** https://youtu.be/C4UMD5TVrdI

---

## 📌 Problem Statement

Over 500 million Indians are eligible for government welfare schemes — yet most never apply. The barriers are:

- **Language barriers** – documents and portals are mostly in English or Hindi
- **Awareness gap** – citizens don't know what schemes exist for them
- **Complexity** – eligibility criteria and application processes are opaque
- **Digital divide** – rural citizens lack literacy to navigate web forms

---

## 💡 Solution

**Scheme Saathi AI** is a voice-first, multilingual AI assistant that helps every Indian citizen:

1. **Discover** relevant government schemes by simply speaking in their language
2. **Check eligibility** instantly based on age, gender, occupation, state, and income
3. **Understand** scheme benefits and application steps — in their mother tongue
4. **Ask questions** naturally via voice or text, with AI-powered answers grounded in verified scheme data

No login required. No English required. Works on mobile and desktop.

---

## 🎯 Target Users

| User Group | Use Case |
|---|---|
| Rural farmers | Discover PM-KISAN, PMFBY crop insurance, soil health card schemes |
| Women & girls | Find Sukanya Samriddhi, PM Ujjwala, women-exclusive schemes |
| Students | Discover NSP scholarships, skill development, education loans |
| Senior citizens | Check pension eligibility — IGNOAPS, PMVVY |
| Persons with Disabilities | PWD concessions, ADIP scheme, Divyangjan portal |
| Small business owners | MUDRA loans, PM Vishwakarma, PM SVANidhi |

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🎤 **Voice Input** | Web Speech API – speak your query in any supported language |
| 🔊 **Auto Voice Response** | AI reads answers aloud automatically (Auto Listen toggle) |
| 🌐 **6 Indian Languages** | Telugu, Hindi, Tamil, Kannada, Malayalam, English |
| 🤖 **AI Chat Assistant** | Gemini-powered contextual answers; falls back to grounded local mode without key |
| 🔍 **Smart Scheme Discovery** | Eligibility-ranked results with Eligible / Potentially Eligible / Not Eligible badges |
| 👤 **My Profile Mode** | Answers based on your registered profile (age, gender, state, income, occupation) |
| 🔎 **General Search Mode** | Explicitly search for women's schemes, farmer schemes, etc. — ignores your profile |
| 💬 **Chat History** | Per-tab fresh chat; previous conversations accessible via sidebar |
| 📱 **Mobile Responsive** | Fully tested at 375 px viewport |
| 🛡️ **No-Key Fallback** | Full functionality with SQLite-grounded local mode when Gemini key unavailable |
| 🔒 **Secrets in SSM** | Zero secrets in code or environment files |

---

## 🌐 Supported Languages

| Language | Native Name | Code | Speech Locale | Hello |
|---|---|---|---|---|
| Telugu | తెలుగు | `te` | `te-IN` | నమస్కారం |
| Hindi | हिन्दी | `hi` | `hi-IN` | नमस्ते |
| Tamil | தமிழ் | `ta` | `ta-IN` | வணக்கம் |
| Kannada | ಕನ್ನಡ | `kn` | `kn-IN` | ನಮಸ್ಕಾರ |
| Malayalam | മലയാളം | `ml` | `ml-IN` | നമസ്കാരം |
| English | English | `en` | `en-IN` | Hello |

---

## 🏗️ Tech Stack

### Frontend
| Technology | Purpose |
|---|---|
| React 18 + Vite | SPA framework with HMR |
| Web Speech API | Browser-native voice input / synthesis |
| Lucide React | Icon library |
| CSS (custom) | Responsive design system |

### Backend
| Technology | Purpose |
|---|---|
| Python 3.10 + Flask | REST API server |
| SQLite + WAL mode | Scheme database + chat history |
| Google Gemini API | LLM for natural language answers |
| Gunicorn | WSGI production server |

### Infrastructure (Production)
| Service | Role |
|---|---|
| AWS EC2 `t3.micro` | Backend + Nginx (Mumbai `ap-south-1`) |
| AWS EBS `8 GB gp3` | Persistent SQLite database volume |
| AWS API Gateway HTTP API | HTTPS frontend + backend endpoints |
| AWS SSM Parameter Store | Secrets management (never in env files) |
| AWS S3 | Build artifact staging |
| AWS IAM Role | Least-privilege EC2 instance profile |

---

## 🏛️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                       USER BROWSER                       │
│           React SPA  ·  Web Speech API                   │
└──────────────────────────┬──────────────────────────────┘
                           │ HTTPS
                ┌──────────▼──────────┐
                │  AWS API Gateway    │
                │  (HTTP API proxy)   │
                │  Frontend API ID:   │
                │  n7gquy6zk2         │
                └──────────┬──────────┘
                           │ X-Origin-Verify header
                ┌──────────▼──────────────────────┐
                │        AWS EC2 t3.micro          │
                │  ┌────────────────────────────┐  │
                │  │  Nginx (port 80 / 8080)    │  │
                │  │  → Static files (dist/)    │  │
                │  │  → /api/* → Gunicorn:5000  │  │
                │  └────────────┬───────────────┘  │
                │  ┌────────────▼───────────────┐  │
                │  │  Flask + Gunicorn (5000)   │  │
                │  │  Scheme DB (SQLite/EBS)    │  │
                │  │  → Gemini API (optional)   │  │
                │  └────────────────────────────┘  │
                │  ┌────────────────────────────┐  │
                │  │  AWS SSM Parameter Store   │  │
                │  │  LLM key · CORS · Verify   │  │
                │  └────────────────────────────┘  │
                └─────────────────────────────────-┘
```

---

## 🌊 App Workflow

```
User speaks / types
     │
     ▼
Language Selection  →  Profile Setup (optional)
     │
     ▼
Chat Assistant
  ├─ General Search Mode  → group-specific schemes (women, farmers…)
  └─ My Profile Mode      → personalized eligibility from profile
     │
     ▼
Gemini AI (or local grounded fallback)
  → Answers grounded in verified scheme database
     │
     ▼
Voice Response (Auto Listen) + Scheme Cards
     │
     ▼
Scheme Detail  →  Eligibility breakdown  →  How to Apply
```

---

## 🚀 Live Deployment (AWS Production)

| Resource | URL / ID |
|---|---|
| **Frontend (HTTPS)** | https://n7gquy6zk2.execute-api.ap-south-1.amazonaws.com |
| **Backend API (HTTPS)** | https://bvrujci425.execute-api.ap-south-1.amazonaws.com |
| **Health Check** | https://bvrujci425.execute-api.ap-south-1.amazonaws.com/api/health |
| EC2 Instance | `i-0b0ed4689b51820ec` · `t3.micro` · `ap-south-1` |
| Region | Asia Pacific (Mumbai) `ap-south-1` |

### Deployment Architecture

- **Frontend** served by Nginx on EC2 behind API Gateway (HTTP API)
- **Backend** served by Gunicorn on EC2 — same instance
- **Database** persisted on EBS gp3 volume at `/var/lib/scheme-saathi/`
- **Secrets** injected via AWS SSM Parameter Store at startup; never in environment files or UserData
- **Security** enforced via `X-Origin-Verify` header checked by Nginx — raw EC2 access returns HTTP 403
- **SSH** disabled; instance access via AWS SSM Session Manager only

> **Note:** Docker Compose and Dockerfile files are provided in the repository for local/CI use.
> The production environment runs directly on EC2 with Nginx + Gunicorn (Docker Desktop was not
> available on the development machine).

---

## 💻 Local Development

### Prerequisites

- **Python 3.10+** (backend)
- **Node.js 20+** (frontend)
- A **Google Gemini API key** (optional — works without it in local fallback mode)

### 1. Clone the repository

```bash
git clone https://github.com/Amith-Gupta/scheme-saathi-ai.git
cd scheme-saathi-ai
```

### 2. Backend setup

```bash
cd backend

# Create and activate virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and set LLM_API_KEY (or leave blank for local fallback mode)

# Run backend
python run.py
# Backend available at http://127.0.0.1:5000
```

### 3. Frontend setup

```bash
cd frontend
npm install

# Configure environment
cp .env.example .env
# Edit VITE_API_BASE_URL if backend runs on a different address

npm run dev
# Frontend available at http://localhost:5173
```

### 4. Using Docker Compose (alternative)

```bash
# From project root — requires Docker Desktop
cp .env.example .env        # Set LLM_API_KEY in .env
docker-compose up --build
# Frontend → http://localhost:8080
# Backend  → http://localhost:5000
```

---

## ⚙️ Environment Variables

### Backend (`backend/.env`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `LLM_API_KEY` | No | `""` | Google Gemini API key (blank = grounded local mode) |
| `LLM_PROVIDER` | No | `gemini` | LLM provider (`gemini` or `openai`) |
| `LLM_MODEL` | No | `gemini-3.5-flash-lite` | Model name |
| `LLM_BASE_URL` | No | Gemini default | Custom base URL for OpenAI-compatible providers |
| `FLASK_SECRET_KEY` | No | auto-generated | Session secret key |
| `DATABASE_PATH` | No | `scheme_saathi.db` | SQLite database path |
| `CORS_ORIGINS` | No | `*` | Allowed CORS origins |
| `ORIGIN_VERIFY_SECRET` | No | `""` | `X-Origin-Verify` header secret (production) |

### Frontend (`frontend/.env`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `VITE_API_BASE_URL` | No | `""` (same origin) | Backend API base URL |

See [`.env.example`](.env.example), [`backend/.env.example`](backend/.env.example), and [`frontend/.env.example`](frontend/.env.example) for all placeholders.

---

## 🛡️ Running Without a Gemini API Key

Scheme Saathi AI is **fully functional without any API key**.

When `LLM_API_KEY` is blank or missing:

- Backend runs in **Grounded Local Mode**
- Answers are generated from verified scheme data in the SQLite database
- Health endpoint reports: `"llm_configured": false, "mode": "grounded_local"`
- Frontend displays an **"AI service unavailable — using local mode"** notice
- All scheme discovery, eligibility checking, and multilingual support remain active

---

## 📡 API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | Backend health, LLM status, scheme count |
| `GET` | `/api/languages` | Supported languages with BCP-47 speech codes |
| `GET` | `/api/schemes` | List schemes (params: `lang`, `category`, `search`, `include_samples`) |
| `GET` | `/api/schemes/<slug>` | Scheme detail by slug |
| `POST` | `/api/discover` | Discover & rank schemes (profile or general search mode) |
| `POST` | `/api/eligibility` | Detailed eligibility evaluation for a profile |
| `GET` | `/api/chat/sessions` | List chat sessions (param: `client_id`) |
| `GET` | `/api/chat/<session_id>` | Retrieve full chat history for a session |
| `POST` | `/api/chat` | Send a message to the AI assistant |

### Example: Health Check

```bash
curl https://bvrujci425.execute-api.ap-south-1.amazonaws.com/api/health
```

```json
{
  "llm_configured": true,
  "llm_model": "gemini-3.5-flash-lite",
  "llm_provider": "gemini",
  "schemes_loaded": 19,
  "status": "ok"
}
```

### Example: Chat Request

```bash
curl -X POST https://bvrujci425.execute-api.ap-south-1.amazonaws.com/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me schemes for women farmers",
    "language": "en",
    "use_profile": false,
    "session_id": null,
    "client_id": "demo-client-001"
  }'
```

---

## 📁 Project Structure

```
scheme-saathi-ai/
├── backend/
│   ├── app/
│   │   ├── __init__.py          # Flask app factory
│   │   ├── routes.py            # REST API endpoints
│   │   ├── db.py                # SQLite schema, queries, chat history
│   │   ├── llm_service.py       # Gemini integration + local fallback
│   │   ├── eligibility.py       # Scheme matching and eligibility engine
│   │   ├── seed_data.py         # 17 verified Central schemes + 2 demo templates
│   │   └── scheme_translations.py  # 5-language translations for all 19 schemes
│   ├── tests/
│   │   └── test_api.py          # 13 pytest tests (all passing)
│   ├── run.py                   # Development server entry point
│   ├── requirements.txt         # Python dependencies
│   ├── Dockerfile               # Backend container
│   └── .env.example             # Environment variable template
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Root app, screen routing, session management
│   │   ├── components/
│   │   │   ├── Navbar.jsx       # Navigation, language switcher, health indicator
│   │   │   ├── Footer.jsx       # Site footer with links
│   │   │   ├── HeroLanding.jsx  # Home page hero section
│   │   │   ├── ChatAssistant.jsx # AI chat, voice input/output, Auto Listen
│   │   │   ├── ResultsPage.jsx  # Scheme discovery, eligibility badges
│   │   │   ├── SchemeDetailsPage.jsx # Full scheme detail view
│   │   │   ├── LanguageSelection.jsx # Language picker screen
│   │   │   └── ProfileWizard.jsx     # Profile setup wizard
│   │   ├── constants/
│   │   │   └── languages.js     # Language configs, all UI copy in 6 languages
│   │   ├── hooks/
│   │   │   ├── useSpeechRecognition.js  # Web Speech API voice input hook
│   │   │   └── useSpeechSynthesis.js    # Web Speech API voice output hook
│   │   └── services/
│   │       └── api.js           # Backend API client
│   ├── Dockerfile               # Frontend build + Nginx serve
│   ├── nginx.conf               # SPA routing + /api/ proxy
│   └── .env.example             # Frontend environment template
│
├── docs/
│   ├── screenshots/             # App screenshots (desktop + mobile)
│   ├── PITCH_DECK.md            # 8-slide pitch deck
│   ├── Scheme_Saathi_AI_Pitch_Deck.pdf  # Generated PDF pitch deck
│   └── DEMO_SCRIPT.md           # Demo narration script
│
├── docker-compose.yml           # Full-stack local Docker Compose
├── render.yaml                  # Render.com backend deployment config
├── frontend/vercel.json         # Vercel SPA rewrite rules
└── .env.example                 # Root environment template
```

---

## 📸 Screenshots

### Home Dashboard
![Home Dashboard](docs/screenshots/home-dashboard.png)

### Scheme Discovery
![Scheme Discovery](docs/screenshots/scheme-discovery.png)

### Voice Assistant (Chat)
![Voice Assistant](docs/screenshots/06_desktop_chat_te.png)

### Mobile View
![Mobile View](docs/screenshots/mobile-view.png)

### Results with Eligibility Badges
![Results Page](docs/screenshots/04_desktop_results.png)

### Scheme Details
![Scheme Details](docs/screenshots/05_desktop_details.png)

---

## ✅ Test Results

### Backend Tests — 13/13 Passing

```
platform win32 -- Python 3.10.11, pytest-9.2.0
collected 13 items

tests/test_api.py::test_health_and_languages                          PASSED
tests/test_api.py::test_schemes_and_sample_labeling                   PASSED
tests/test_api.py::test_discovery_and_eligibility_rules               PASSED
tests/test_api.py::test_multilingual_chat_and_history                 PASSED
tests/test_api.py::test_chat_sessions_listing_and_ordering            PASSED
tests/test_api.py::test_backend_discovery_search_with_eligibility     PASSED
tests/test_api.py::test_llm_gemini_success_and_grounding              PASSED
tests/test_api.py::test_llm_openai_compatible_success_and_sample_grounding PASSED
tests/test_api.py::test_llm_auth_failure_redacts_secret_and_falls_back    PASSED
tests/test_api.py::test_llm_timeout_and_invalid_responses_fall_back_multilingual PASSED
tests/test_api.py::test_whitespace_api_key_uses_grounded_local_across_all_languages PASSED
tests/test_api.py::test_gender_and_group_search_context_separation    PASSED
tests/test_api.py::test_past_conversation_retrieval_and_isolation      PASSED

========================= 13 passed in 3.59s =========================
```

### Frontend — Zero Lint Errors

```
> oxlint
Found 0 warnings and 0 errors.
Finished in 293ms on 19 files with 104 rules using 12 threads.
```

### Frontend Production Build

```
> vite build
✓ 2168 modules transformed.
dist/index.html                   1.05 kB │ gzip:   0.56 kB
dist/assets/index-*.css          61.52 kB │ gzip:  13.48 kB
dist/assets/index-*.js          426.97 kB │ gzip: 116.20 kB
✓ built in 1.71s
```

### Live AWS E2E (All Pass)

| Test | Result |
|---|---|
| `/api/health` returns `status: ok`, 19 schemes | ✅ PASS |
| CORS header present | ✅ PASS |
| Raw EC2 access blocked (403) | ✅ PASS |
| All 6 languages: te/hi/ta/kn/ml/en | ✅ PASS |
| Profile mode + gender isolation | ✅ PASS |
| EBS chat history survives restart | ✅ PASS |
| No-key fallback (`grounded_local`) | ✅ PASS |
| Mobile 375 px — no overflow, 0 errors | ✅ PASS |

---

## 🔒 Security

| Measure | Implementation |
|---|---|
| **No secrets in code** | All credentials in AWS SSM Parameter Store only |
| **X-Origin-Verify** | Custom header injected by API Gateway; Nginx blocks requests without it |
| **SSH disabled** | EC2 instance access via SSM Session Manager only (port 22 closed) |
| **CORS locked** | CORS origins restricted to frontend API Gateway URL in production |
| **Secret redaction** | LLM service redacts API keys from all log output and error responses |
| **`.env` excluded** | `.gitignore` enforced — never committed |
| **EBS encryption** | Database volume protected by AWS EBS encryption |
| **Least-privilege IAM** | EC2 role scoped to SSM read + scoped S3 staging bucket only |

---

## 🗺️ Future Improvements

- **State-specific scheme databases** — Andhra Pradesh, Telangana, Tamil Nadu, Karnataka
- **Offline PWA support** — scheme data cached for rural low-connectivity areas
- **WhatsApp integration** — reach citizens who don't have browsers
- **Aadhaar-based pre-fill** — auto-fill eligibility from eKYC (with consent)
- **Scheme status tracking** — push notifications for application deadlines
- **Admin panel** — add/update schemes without code changes
- **YouTube channel** — video walkthroughs in each language

---

## 🏆 Hackathon Context

| Field | Details |
|---|---|
| Event | Hackathon Round 2 |
| Project | Scheme Saathi AI – Voice-First Government Services for Every Indian |
| Team | Amith Gupta |
| GitHub | https://github.com/Amith-Gupta/scheme-saathi-ai |
| Live App | https://n7gquy6zk2.execute-api.ap-south-1.amazonaws.com |
| Backend API | https://bvrujci425.execute-api.ap-south-1.amazonaws.com |
| Demo Video | https://youtu.be/C4UMD5TVrdI |
| Original LOC | 15,326 lines (5,641 backend + 784 tests + 8,892 frontend + 9 entrypoint) |
| Docker Compose | ✅ Provided (`docker-compose.yml`) |
| `.env.example` | ✅ All variables documented |
| Starts without key | ✅ Grounded local fallback active |

---

## 🚀 Alternative Deployment Options

| Platform | Config File | Notes |
|---|---|---|
| **Render** (backend) | [`render.yaml`](render.yaml) | Free tier available |
| **Vercel** (frontend) | [`frontend/vercel.json`](frontend/vercel.json) | Zero-config SPA deploy |
| **Docker Compose** | [`docker-compose.yml`](docker-compose.yml) | Full-stack local or VPS |

> **Production** runs on AWS EC2 + API Gateway (see [Live Deployment](#-live-deployment-aws-production) above).

---

<div align="center">

**Made with ❤️ for India**

*Scheme Saathi AI — Voice-First Government Services for Every Indian*

</div>
