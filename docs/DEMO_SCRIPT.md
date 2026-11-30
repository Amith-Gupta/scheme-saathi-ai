# Scheme Saathi AI – YouTube Demo Script (Max 3 Minutes)

**Target Duration:** ~2 minutes 45 seconds (under 3:00 limit)  
**Team:** BHARAT INNOVATORS  
**Recommended Setup:** Chrome or Edge (for Web Speech API voice input), Flask backend (`:5000`) + React/Vite frontend (`:5173` or live URL), microphone enabled.

---

## [0:00 – 0:25] 1. Problem Introduction & Homepage
- **Screen:** Homepage (`HeroLanding`) at `1440×900` (Screenshot reference: `docs/screenshots/01_desktop_home.png`).
- **Action:** Briefly highlight the hero section, "6 Languages · Voice & Text · Simple Explanations · Official Source Links", and the live `AI Ready` status indicator in the navbar.
- **Narration:**  
  *"Across India, millions of citizens miss out on welfare schemes like PM-KISAN, Ayushman Bharat, or scholarships—not because they aren't eligible, but because government portals are text-heavy, English-first, and hard to navigate. Meet **Scheme Saathi AI**—a voice-first public service assistant built by Team Bharat Innovators for every Indian, with no account or Aadhaar required."*

## [0:25 – 0:45] 2. Multilingual Language Selection (6 Indian Languages)
- **Action:** Click **"Start a conversation"** → open **Language Selection** (`docs/screenshots/02_desktop_language.png`). Select **Telugu (తెలుగు)** (or switch briefly between Hindi, Tamil, Kannada, Malayalam, and Telugu) to show the entire UI translating live and the speech locale updating to `te-IN`. Click **Continue to Assistant**.
- **Narration:**  
  *"Citizens start simply by choosing their preferred language—Telugu, Hindi, Tamil, Kannada, Malayalam, or English. Every label, prompt, and scheme explanation adapts immediately, along with speech recognition and voice playback configured for Indian regional accents."*

## [0:45 – 1:25] 3. Voice Interaction & AI-Powered Assistance
- **Action:** In **Chat Assistant** (`docs/screenshots/06_desktop_chat_te.png`):
  1. Tap the **Microphone button** and speak in Telugu (e.g., *"నేను 35 ఏళ్ల రైతును, నాకు ఏ పథకాలు అందుబాటులో ఉన్నాయి?"*) — show live interim speech transcription and auto-submission.
  2. Show the **Gemini AI** response grounded strictly in curated SQLite scheme records, displaying clickable scheme chips (`PM-KISAN`, `Sample State Farmer`, `AB PM-JAY`), and let **Text-to-Speech (Listen / Auto-voice)** read out the response.
  3. *(Optional 5-sec highlight)* Mention **Grounded Local Mode**: if the external LLM is unavailable or unconfigured, the backend automatically responds from verified SQLite templates in all 6 languages without failing.
- **Narration:**  
  *"Here, a farmer speaks naturally in Telugu. Web Speech API transcribes the voice query, and our Flask backend retrieves matching schemes from SQLite and passes them to Gemini AI under strict grounding rules—no fabricated rupee amounts or fake links. Scheme Saathi replies in simple Telugu and speaks the guidance aloud."*

## [1:25 – 1:55] 4. User Profile & Deterministic Scheme Recommendations
- **Action:** Click **"Answer a few questions"** → **Profile Wizard** (`docs/screenshots/03_desktop_profile.png`). Select Age Group (`26–40 years`), State (`Telangana`), Rural (`Rural (Gramin)`), Occupation (`Farmer`), and Needs (`Agriculture`, `Healthcare`). Click **"Find my scheme matches"** → **Results Page** (`docs/screenshots/04_desktop_results.png`).
- **Narration:**  
  *"For deeper filtering, users can fill in a quick privacy-first profile—no Aadhaar or login needed. Clicking 'Find my scheme matches' runs our deterministic eligibility engine across curated Central schemes and clearly badged `[SAMPLE DEMO]` state templates, ranking likely eligible matches first."*

## [1:55 – 2:25] 5. Eligibility Details & Official Portal Handoff
- **Action:** Click **"View details"** on **PM-KISAN** → **Scheme Details Page** (`docs/screenshots/05_desktop_details.png`). Show:
  - Live **"Check against my profile"** breakdown (`Available in Telangana`, `Applicable to rural residents`, `Occupation 'farmer' aligns...`).
  - Localized Benefits, Required Documents, 5-step Application Procedure, and the **Official `.gov.in` Portal** button (`https://pmkisan.gov.in`).
  - Click **"Listen"** or **"Ask AI about this scheme"** to show seamless continuity.
- **Narration:**  
  *"Opening PM-KISAN shows a transparent checklist: why the user likely qualifies, what land and e-KYC checks require official portal verification, exact required documents, step-by-step application instructions, and a direct verified link to `pmkisan.gov.in`."*

## [2:25 – 2:50] 6. Mobile Accessibility, Social Impact & Conclusion
- **Action:** Briefly switch to mobile view (`375px` width, `docs/screenshots/07_mobile_chat.png` & `08_mobile_chat_drawer.png`) showing the mobile chat drawer (`New conversation`, `Update profile`, `Recent sessions`) and bottom mobile navigation (`docs/screenshots/09_mobile_home.png`).
- **Narration:**  
  *"Designed mobile-first for smartphone users across rural and urban India, Scheme Saathi AI bridges language and digital literacy barriers—turning complex welfare portals into an accessible, trustworthy voice conversation in 6 Indian languages. Thank you!"*
