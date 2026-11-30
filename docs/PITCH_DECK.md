# Scheme Saathi AI – Round 2 Pitch Deck Outline (8 Slides)

**Team:** BHARAT INNOVATORS  
**Project:** Scheme Saathi AI – Voice-First Government Services for Every Indian  
**Repository:** https://github.com/Amith-Gupta/scheme-saathi-ai

> **Asset Note:** All UI screenshots referenced below are captured directly from the running application in `docs/screenshots/`. No unverified statistics, fake metrics, or external partnerships are included.

---

## Slide 1: Title & Team
- **Title:** **Scheme Saathi AI**
- **Subtitle:** Voice-First Government Services for Every Indian
- **Team:** **BHARAT INNOVATORS**
- **Tagline:** Discover welfare schemes, check deterministic eligibility, and listen to step-by-step guidance in **6 Indian languages**—with zero login or Aadhaar friction.
- **Visual Asset:** `docs/screenshots/01_desktop_home.png` (Hero landing view).

## Slide 2: Problem Statement
- **Core Barrier:** Welfare scheme portals contain valuable benefits, but citizens face three major hurdles:
  1. **Language Barrier:** Many official instructions and forms are primarily in English or complex bureaucratic terminology.
  2. **Digital & Literacy Friction:** Rural and elderly citizens struggle with multi-page portals, filters, and document checklists.
  3. **Eligibility Confusion & Misinformation:** Citizens don't know which schemes fit their age, occupation, state, or income—and generic AI chatbots risk hallucinating fake benefits or unofficial URLs.

## Slide 3: Target Users, Reach & Impact
- **Target Citizen Segments in India:**
  - **Agricultural & Rural Households:** Farmers needing income support & crop protection (PM-KISAN, PM Fasal Bima Yojana, PMAY-Gramin).
  - **Low-Income Families & Senior Citizens 70+:** Healthcare, clean fuel, banking & social pensions (AB PM-JAY ₹5L cover, PM Ujjwala, PM Jan Dhan, NSAP).
  - **Micro-Entrepreneurs, Artisans, Gig & Street Workers:** Collateral-free credit & worker registration (PM Vishwakarma, PM MUDRA, PM SVANidhi, e-Shram).
  - **Women, Students & Youth:** Maternity nutrition, girl-child savings, rooftop solar & scholarships (PMMVY, Sukanya Samriddhi, National Scholarship Portal, PM Surya Ghar).
- **Accessible Reach:** Voice + text UI across **6 Indian languages** (`en`, `hi`, `te`, `ta`, `kn`, `ml`) lowering barriers for first-time smartphone users without login or Aadhaar friction.

## Slide 4: Our Solution
- **Voice-First Multilingual Assistant:** Speak or type in **Telugu (తెలుగు), Hindi (हिन्दी), Tamil (தமிழ்), Kannada (ಕನ್ನಡ), Malayalam (മലയാളം), or English**.
- **Two-Stage Discovery:**
  1. **Conversational AI Assistant** (`POST /api/chat`) for natural voice/text discovery and follow-up Q&A.
  2. **Guided Profile Wizard & Deterministic Checker** (`POST /api/discover`, `POST /api/eligibility`) for transparent pass/fail rule evaluation.
- **Strict Grounding & Transparency:** Every response links to verified official portals and clearly badges illustrative state records as **`[SAMPLE DEMO]`**.

## Slide 5: Product Workflow & Real Screenshots
- **3-Step Citizen Journey:**
  1. **Select Language:** `docs/screenshots/02_desktop_language.png` (6 Indian languages with `*-IN` speech locales).
  2. **Speak / Chat or Answer Simple Profile Questions:** `docs/screenshots/06_desktop_chat_te.png` (Telugu voice/text + Gemini AI) & `docs/screenshots/03_desktop_profile.png` (Privacy-first Profile Wizard).
  3. **View Matched Schemes & Official Steps:** `docs/screenshots/04_desktop_results.png` (Ranked matches) & `docs/screenshots/05_desktop_details.png` (Eligibility breakdown, documents, audio playback, official portal link).
- **Mobile-Ready Experience:** `docs/screenshots/07_mobile_chat.png`, `docs/screenshots/08_mobile_chat_drawer.png`, `docs/screenshots/09_mobile_home.png` (`375px` responsive layout).

## Slide 6: Technical Architecture & AI Implementation
- **Frontend:** React 19 + Vite 8 + Tailwind CSS v4 + Web Speech API (`SpeechRecognition` STT & `speechSynthesis` TTS).
- **Backend:** Python 3.10 + Flask 3.1 REST API + Gunicorn + SQLite (`schemes` + `chat_messages` session persistence).
- **Hybrid AI & Deterministic Pipeline:**
  - **Deterministic Eligibility Engine (`eligibility.py`):** Evaluates age (including AB PM-JAY 70+ rule & SSY `<10` rule), state, rural/urban, gender, income threshold, and occupation synonyms.
  - **Grounded RAG (`llm_service.py`):** Retrieves top SQLite matches and constrains **Google Gemini (`gemini-3.5-flash-lite`)** (or OpenAI-compatible APIs) strictly to verified `SCHEME_CONTEXT`.
  - **Resilient Local Fallback:** Automatically switches to **Grounded Local Mode** with 6-language templates if an external LLM key is absent or unavailable, with API key redaction in warnings.

## Slide 7: Dependencies, Cost Model & Resilient Fallbacks
- **Core Stack & External Dependencies:**
  - **Frontend:** React 19, Vite 8, Tailwind CSS v4, Web Speech API (`SpeechRecognition` & `speechSynthesis`) — zero licensing cost.
  - **Backend & Storage:** Flask 3.1, Gunicorn, SQLite (`scheme_saathi.db` with persistent volume), containerizable via `docker-compose.yml`.
  - **LLM Grounding:** Google Gemini API (`gemini-3.5-flash-lite`) or any OpenAI-compatible endpoint strictly constrained to SQLite `SCHEME_CONTEXT`.
- **Resilient Fallbacks & Cost Control:**
  - **Zero-Key Fallback:** When `LLM_API_KEY` is blank, timed out, or rate-limited, the backend automatically operates in **Grounded Local Mode** with deterministic SQLite matching and 6-language templates at **₹0 LLM API cost**.
  - **Browser Speech Fallback:** Unsupported browsers fall back cleanly to full text input/output + per-message playback notices without blocking workflows.
  - **Opt-In Profile Isolation:** Saved profile context is never silently forced onto general or group-specific searches (`My Profile Mode` vs `General Search Mode`).

## Slide 8: Launch Plan & Current Verified Status
- **Current Verified Scope:** **17 verified Central Government schemes** + **2 `[SAMPLE DEMO]` state templates** across **6 Indian languages**, passing **13/13 backend `pytest` tests**, `oxlint` (0 errors), and production Vite build.
- **3-Phase Launch Plan:**
  1. **Phase 1 – Production Pilot (Immediate):** Deploy Dockerized Flask + React stack (`ap-south-1`), connect community volunteers & student testers across Telugu, Hindi, and Tamil regions.
  2. **Phase 2 – State Catalog & Speech Expansion:** Onboard verified state-level welfare feeds alongside server-side regional STT/TTS (e.g., Bhashini / Whisper) for non-Chrome mobile browsers.
  3. **Phase 3 – Civic Center Distribution:** Enable offline-capable PWA caching and Assisted Gram Sachivalayam / Common Service Center (CSC) kiosk workflows.
- **Conclusion:** **Scheme Saathi AI** — *Empowering every Indian citizen to discover and access rightful government benefits in their own voice and language.*

---

## Assets Checklist for Slide Export (PDF)
- [x] `docs/screenshots/01_desktop_home.png` – Landing hero
- [x] `docs/screenshots/02_desktop_language.png` – 6-language selector
- [x] `docs/screenshots/03_desktop_profile.png` – Profile wizard
- [x] `docs/screenshots/04_desktop_results.png` – Scheme matches & filters
- [x] `docs/screenshots/05_desktop_details.png` – Eligibility breakdown & official link
- [x] `docs/screenshots/06_desktop_chat_te.png` – Telugu AI conversation
- [x] `docs/screenshots/07_mobile_chat.png` – Mobile 375px chat view
- [x] `docs/screenshots/08_mobile_chat_drawer.png` – Mobile 375px navigation drawer
- [x] `docs/screenshots/09_mobile_home.png` – Mobile 375px home view
- [x] Exported deck slides into `docs/Scheme_Saathi_AI_Pitch_Deck.pdf`
