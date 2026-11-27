"""Configurable LLM integration with strict RAG grounding and multilingual local fallback."""

import json
import re
from typing import Any, Dict, List, Optional, Tuple
import requests

from .eligibility import discover_schemes

LANGUAGE_LABELS = {
    "en": "English",
    "hi": "Hindi (हिन्दी)",
    "te": "Telugu (తెలుగు)",
    "ta": "Tamil (தமிழ்)",
    "kn": "Kannada (ಕನ್ನಡ)",
    "ml": "Malayalam (മലയാളം)",
}

MULTILINGUAL_TEMPLATES = {
    "en": {
        "intro": "Based on your question and profile, here are the most relevant government schemes:",
        "sample_warn": "Note: Schemes marked [SAMPLE DEMO] are illustrative placeholders only.",
        "docs_label": "Required documents",
        "apply_label": "How to apply",
        "benefits_label": "Key benefits",
        "elig_label": "Eligibility note",
        "official_label": "Official portal",
        "no_match": "I could not find an exact match in the current database. Please check myscheme.gov.in or tell me your age, occupation, and state.",
        "follow_up": "You can ask me about required documents, eligibility criteria, or step-by-step application for any of these schemes.",
    },
    "hi": {
        "intro": "आपके प्रश्न और प्रोफ़ाइल के आधार पर, यहाँ सबसे उपयुक्त सरकारी योजनाएँ हैं:",
        "sample_warn": "नोट: [SAMPLE DEMO] चिह्नित योजनाएँ केवल उदाहरण के लिए हैं।",
        "docs_label": "आवश्यक दस्तावेज़",
        "apply_label": "आवेदन प्रक्रिया",
        "benefits_label": "मुख्य लाभ",
        "elig_label": "पात्रता जानकारी",
        "official_label": "आधिकारिक वेबसाइट",
        "no_match": "डेटाबेस में सटीक मिलान नहीं मिला। कृपया अपनी आयु, व्यवसाय और राज्य बताएं या myscheme.gov.in देखें।",
        "follow_up": "आप इनमें से किसी भी योजना के दस्तावेज़, पात्रता या आवेदन प्रक्रिया के बारे में पूछ सकते हैं।",
    },
    "te": {
        "intro": "మీ ప్రశ్న మరియు వివరాల ఆధారంగా, మీకు సరిపోయే ప్రధాన ప్రభుత్వ పథకాలు ఇవి:",
        "sample_warn": "గమనిక: [SAMPLE DEMO] అని ఉన్న పథకాలు కేవలం డెమో ఉదాహరణలు మాత్రమే.",
        "docs_label": "అవసరమైన పత్రాలు",
        "apply_label": "దరఖాస్తు విధానం",
        "benefits_label": "ముఖ్య ప్రయోజనాలు",
        "elig_label": "అర్హత వివరాలు",
        "official_label": "అధికారిక వెబ్‌సైట్",
        "no_match": "ప్రస్తుత డేటాబేస్‌లో ఖచ్చితమైన పథకం కనిపించలేదు. దయచేసి మీ వయసు, వృత్తి మరియు రాష్ట్రం చెప్పండి లేదా myscheme.gov.in చూడండి.",
        "follow_up": "ఈ పథకాలలో ఏదైనా పత్రాలు, అర్హత లేదా దరఖాస్తు విధానం గురించి నన్ను అడగండి.",
    },
    "ta": {
        "intro": "உங்கள் கேள்வி மற்றும் விவரங்களின் அடிப்படையில் பொருத்தமான அரசுத் திட்டங்கள்:",
        "sample_warn": "குறிப்பு: [SAMPLE DEMO] எனக் குறிக்கப்பட்டவை மாதிரி தரவுகள் மட்டுமே.",
        "docs_label": "தேவையான ஆவணங்கள்",
        "apply_label": "விண்ணப்பிக்கும் முறை",
        "benefits_label": "முக்கிய நன்மைகள்",
        "elig_label": "தகுதி விவரம்",
        "official_label": "அதிகாரப்பூர்வ தளம்",
        "no_match": "தற்போதைய தரவுத்தளத்தில் சரியான பொருத்தம் இல்லை. உங்கள் வயது, தொழில் மற்றும் மாநிலத்தைக் கூறவும் அல்லது myscheme.gov.in பார்க்கவும்.",
        "follow_up": "இந்தத் திட்டங்களின் ஆவணங்கள், தகுதி அல்லது விண்ணப்ப முறை பற்றி கேட்கலாம்.",
    },
    "kn": {
        "intro": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಮತ್ತು ವಿವರಗಳ ಆಧಾರದ ಮೇಲೆ ಸೂಕ್ತ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು ಇಲ್ಲಿವೆ:",
        "sample_warn": "ಸೂಚನೆ: [SAMPLE DEMO] ಎಂದು ಗುರುತಿಸಲಾದ ಯೋಜನೆಗಳು ಕೇವಲ ಮಾದರಿ ಉದಾಹರಣೆಗಳಾಗಿವೆ.",
        "docs_label": "ಅಗತ್ಯ ದಾಖಲೆಗಳು",
        "apply_label": "ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ",
        "benefits_label": "ಪ್ರಮುಖ ಪ್ರಯೋಜನಗಳು",
        "elig_label": "ಅರ್ಹತೆ ವಿವರ",
        "official_label": "ಅಧಿಕೃತ ಜಾಲತಾಣ",
        "no_match": "ಪ್ರಸ್ತುತ ಡೇಟಾಬೇಸ್‌ನಲ್ಲಿ ನಿಖರ ಹೊಂದಾಣಿಕೆ ಸಿಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ವಯಸ್ಸು, ವೃತ್ತಿ ಮತ್ತು ರಾಜ್ಯವನ್ನು ತಿಳಿಸಿ ಅಥವಾ myscheme.gov.in ನೋಡಿ.",
        "follow_up": "ಈ ಯೋಜನೆಗಳ ದಾಖಲೆಗಳು, ಅರ್ಹತೆ ಅಥವಾ ಅರ್ಜಿ ಪ್ರಕ್ರಿಯೆಯ ಬಗ್ಗೆ ಕೇಳಬಹುದು.",
    },
    "ml": {
        "intro": "നിങ്ങളുടെ ചോദ്യവും വിവരങ്ങളും അടിസ്ഥാനമാക്കി ഏറ്റവും അനുയോജ്യമായ സർക്കാർ പദ്ധതികൾ:",
        "sample_warn": "ശ്രദ്ധിക്കുക: [SAMPLE DEMO] എന്ന് രേഖപ്പെടുത്തിയവ ഉദാഹരണങ്ങൾ മാത്രമാണ്.",
        "docs_label": "ആവശ്യമായ രേഖകൾ",
        "apply_label": "അപേക്ഷിക്കേണ്ട വിധം",
        "benefits_label": "പ്രധാന ആനുകൂല്യങ്ങൾ",
        "elig_label": "യോഗ്യതാ വിവരങ്ങൾ",
        "official_label": "ഔദ്യോഗിക വെബ്സൈറ്റ്",
        "no_match": "നിലവിലെ ഡാറ്റാബേസിൽ കൃത്യമായ പദ്ധതി കണ്ടെത്താനായില്ല. നിങ്ങളുടെ പ്രായം, തൊഴിൽ, സംസ്ഥാനം എന്നിവ നൽകുക അല്ലെങ്കിൽ myscheme.gov.in സന്ദർശിക്കുക.",
        "follow_up": "ഈ പദ്ധതികളുടെ രേഖകൾ, യോഗ്യത, അപേക്ഷാ നടപടിക്രമം എന്നിവയെക്കുറിച്ച് ചോദിക്കാം.",
    },
}

QUERY_SYNONYMS = {
    "pm-kisan": ["kisan", "farmer", "farming", "agriculture", "crop", "కిసాన్", "రైతు", "किसान", "खेती", "விவசாய", "ರೈತ", "കർഷക"],
    "ayushman-bharat-pmjay": ["ayushman", "pmjay", "health", "hospital", "medical", "insurance", "ఆరోగ్య", "ఆసుపత్రి", "आयुष्मान", "स्वास्थ्य", "अस्पताल", "மருத்துவ", "ಆರೋಗ್ಯ", "ആരോഗ്യ"],
    "pm-vishwakarma": ["vishwakarma", "artisan", "carpenter", "tailor", "potter", "blacksmith", "barber", "toolkit", "విశ్వకర్మ", "చేతివృత్తి", "विश्वकर्मा", "कारीगर", "கைவினை", "ವಿಶ್ವಕರ್ಮ", "വിശ്വകർമ്മ"],
    "pm-mudra-yojana": ["mudra", "business", "loan", "shop", "shishu", "kishore", "tarun", "ముద్ర", "వ్యాపార", "రుణం", "मुद्रा", "व्यापार", "ऋण", "முத்ரா", "ಕಿಶೋರ್", "മുദ്ര"],
    "pm-ujjwala-yojana": ["ujjwala", "lpg", "gas", "cylinder", "cooking", "stove", "ఉజ్వల", "గ్యాస్", "उज्ज्वला", "गैस", "எரிவாயு", "ಉಜ್ವಲ", "ഉജ്ജ്വല"],
    "atal-pension-yojana": ["atal", "pension", "retirement", "old age", "పెన్షన్", "पेंशन", "ஓய்வூதியம்", "ಪಿಂಚಣಿ", "പെൻഷൻ"],
    "pm-svanidhi": ["svanidhi", "street vendor", "vendor", "hawker", "వీధి వ్యాపారి", "स्वनिधि", "रेहड़ी", "தெருவோர", "ಬೀದಿ ವ್ಯಾಪಾರಿ", "തെരുവോര"],
    "pm-awas-yojana": ["awas", "house", "housing", "home", "pucca", "ఆవాస్", "ఇల్లు", "आवास", "मकान", "घर", "வீடு", "ಮನೆ", "വീട്"],
    "national-scholarship-portal": ["scholarship", "student", "college", "school", "education", "study", "స్కాలర్", "విద్యార్థి", "छात्रवृत्ति", "छात्र", "உதவித்தொகை", "ವಿದ್ಯಾರ್ಥಿ", "സ്കോളർഷിപ്പ്"],
    "sukanya-samriddhi-yojana": ["sukanya", "girl", "daughter", "child", "saving", "సుకన్య", "ఆడపిల్ల", "सुकन्या", "बेटी", "பெண் குழந்தை", "ಸುಕನ್ಯಾ", "സുകന്യ"],
}


def extract_profile_hints(message: str, base_profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Merge explicit UI profile fields with light hints detected from user text."""
    profile = dict(base_profile or {})
    lower = message.lower()

    if not profile.get("age"):
        age_match = re.search(r"\b(\d{1,2})\s*(?:years?|yrs?|yo|వయసు|साल|वर्ष|வயது|ವರ್ಷ|വയസ്സ്)\b", lower)
        if age_match:
            age_num = int(age_match.group(1))
            if 1 <= age_num <= 110:
                profile["age"] = age_num

    if not profile.get("occupation"):
        occ_map = {
            "farmer": ["farmer", "farming", "agriculture", "రైతు", "किसान", "விவசாயி", "ರೈತ", "കർഷകൻ"],
            "student": ["student", "college", "school", "విద్యార్థి", "छात्र", "மாணவர்", "ವಿದ್ಯಾರ್ಥಿ", "വിദ്യാർത്ഥി"],
            "street vendor": ["street vendor", "hawker", "వీధి వ్యాపారి", "रेहड़ी"],
            "artisan": ["carpenter", "tailor", "potter", "artisan", "blacksmith", "mason", "చేతివృత్తి", "कारीगर"],
            "business": ["shop", "business", "entrepreneur", "వ్యాపారం", "व्यापार"],
        }
        for occ, keywords in occ_map.items():
            if any(kw in lower for kw in keywords):
                profile["occupation"] = occ
                break

    if not profile.get("requirement"):
        profile["requirement"] = message[:180]

    return profile


def retrieve_relevant_schemes(
    all_schemes: List[Dict[str, Any]],
    message: str,
    profile: Dict[str, Any],
    top_k: int = 3,
) -> List[Dict[str, Any]]:
    """Find top relevant schemes combining keyword matches and deterministic eligibility."""
    lower = message.lower()
    explicit_hits: Dict[str, int] = {}

    for slug, keywords in QUERY_SYNONYMS.items():
        hits = sum(1 for kw in keywords if kw in lower)
        if hits > 0:
            explicit_hits[slug] = hits

    ranked = discover_schemes(all_schemes, profile, include_not_eligible=True)
    for item in ranked:
        bonus = explicit_hits.get(item["slug"], 0) * 35
        if item["short_name"].lower() in lower:
            bonus += 45
        item["_chat_rank"] = item["eligibility_assessment"]["score"] + bonus

    ranked.sort(
        key=lambda x: (
            -x["_chat_rank"],
            1 if x["is_sample"] else 0,
        )
    )
    selected = [s for s in ranked if s["_chat_rank"] >= 55][:top_k]
    if not selected:
        selected = ranked[:top_k]
    for s in selected:
        s.pop("_chat_rank", None)
    return selected


def _build_grounding_context(schemes: List[Dict[str, Any]]) -> str:
    compact = []
    for s in schemes:
        compact.append(
            {
                "slug": s["slug"],
                "name": s["name"],
                "ministry": s["ministry"],
                "category": s["category"],
                "verification_status": s["verification_status"],
                "verification_note": s["verification_note"],
                "official_url": s["official_url"],
                "summary": s["summary"],
                "benefits": s["benefits"],
                "eligibility_rules": s["eligibility_rules"].get("criteria_list", []),
                "exclusions": s["eligibility_rules"].get("exclusions", []),
                "documents": s["documents"],
                "application_steps": s["application_steps"],
                "profile_assessment": s.get("eligibility_assessment"),
            }
        )
    return json.dumps(compact, ensure_ascii=False, indent=2)


def _build_system_prompt(language: str, profile: Dict[str, Any], schemes_context: str) -> str:
    lang_label = LANGUAGE_LABELS.get(language, "English")
    return (
        "You are Scheme Saathi AI, a helpful, trustworthy Indian government services voice assistant.\n"
        f"CRITICAL LANGUAGE REQUIREMENT: You MUST respond completely in {lang_label}.\n"
        "STRICT FACTUAL GROUNDING RULES:\n"
        "1. Rely ONLY on the verified/sample scheme records provided in SCHEME_CONTEXT below.\n"
        "2. NEVER fabricate eligibility criteria, rupee benefit amounts, deadlines, or URLs.\n"
        "3. If a scheme has verification_status == 'sample_demo', explicitly label it as SAMPLE DEMO data.\n"
        "4. Always share the official government URL from SCHEME_CONTEXT when recommending a scheme.\n"
        "5. Keep responses clear, warm, structured, and easy to listen to via text-to-speech (avoid complex tables).\n"
        "6. If user details (age, occupation, state, income) are missing for final verification, tell them what to verify on the official portal.\n\n"
        f"USER PROFILE CONTEXT: {json.dumps(profile, ensure_ascii=False)}\n\n"
        f"SCHEME_CONTEXT:\n{schemes_context}"
    )


def _call_gemini(
    api_key: str,
    model: str,
    system_prompt: str,
    history: List[Dict[str, Any]],
    user_message: str,
    timeout: int,
) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    contents = []
    for turn in history[-6:]:
        role = "model" if turn["role"] == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": turn["content"]}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 900,
        },
    }
    resp = requests.post(url, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise ValueError("Gemini API returned no candidates")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(part.get("text", "") for part in parts).strip()
    if not text:
        raise ValueError("Gemini API returned empty text")
    return text


def _call_openai_compatible(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    history: List[Dict[str, Any]],
    user_message: str,
    timeout: int,
) -> str:
    url = f"{base_url}/chat/completions"
    messages = [{"role": "system", "content": system_prompt}]
    for turn in history[-6:]:
        role = "assistant" if turn["role"] == "assistant" else "user"
        messages.append({"role": role, "content": turn["content"]})
    messages.append({"role": "user", "content": user_message})

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 900,
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    choices = data.get("choices") or []
    if not choices:
        raise ValueError("OpenAI-compatible API returned no choices")
    text = (choices[0].get("message", {}).get("content") or "").strip()
    if not text:
        raise ValueError("OpenAI-compatible API returned empty text")
    return text


def _detect_intent(message: str) -> Dict[str, bool]:
    lower = message.lower()
    return {
        "wants_docs": any(w in lower for w in ["document", "doc", "aadhaar", "paper", "kyc", "పత్రా", "दस्तावेज़", "ஆவண", "ದಾಖಲೆ", "രേഖ"]),
        "wants_apply": any(w in lower for w in ["apply", "register", "how to", "step", "portal", "దరఖాస్తు", "आवेदन", "விண்ணப்ப", "ಅರ್ಜಿ", "അപേക്ഷ"]),
        "wants_elig": any(w in lower for w in ["eligib", "qualify", "who can", "criteria", "అర్హత", "पात्र", "தகுதி", "ಅರ್ಹತೆ", "യോഗ്യത"]),
    }


def _build_local_grounded_reply(
    language: str,
    message: str,
    schemes: List[Dict[str, Any]],
) -> str:
    """Deterministic, strictly grounded response when no external LLM API key is configured."""
    tpl = MULTILINGUAL_TEMPLATES.get(language, MULTILINGUAL_TEMPLATES["en"])
    if not schemes:
        return tpl["no_match"]

    intent = _detect_intent(message)
    lines: List[str] = [tpl["intro"], ""]
    has_sample = any(s["is_sample"] for s in schemes)

    for idx, scheme in enumerate(schemes[:2], start=1):
        name = scheme.get("localized_name") or scheme["name"]
        summary = scheme.get("localized_summary") or scheme["summary"]
        sample_tag = " [SAMPLE DEMO]" if scheme["is_sample"] else ""
        lines.append(f"{idx}. {name}{sample_tag}")
        lines.append(f"   {summary}")

        benefits_list = scheme.get("localized_benefits") or scheme["benefits"]
        if idx == 1 or intent["wants_elig"] or intent["wants_docs"] or intent["wants_apply"]:
            lines.append(f"   • {tpl['benefits_label']}: {benefits_list[0]}")

        if idx == 1 and (intent["wants_elig"] or not (intent["wants_docs"] or intent["wants_apply"])):
            elig_crit = scheme.get("localized_criteria") or scheme["eligibility_rules"].get("criteria_list", [])
            if elig_crit:
                lines.append(f"   • {tpl['elig_label']}: {elig_crit[0]}")

        if intent["wants_docs"] or idx == 1:
            docs_list = scheme.get("localized_documents") or scheme["documents"]
            docs_preview = ", ".join(docs_list[:4])
            lines.append(f"   • {tpl['docs_label']}: {docs_preview}")

        if intent["wants_apply"] or idx == 1:
            steps_list = scheme.get("localized_application_steps") or scheme["application_steps"]
            steps_preview = " → ".join(steps_list[:3])
            lines.append(f"   • {tpl['apply_label']}: {steps_preview}")

        lines.append(f"   • {tpl['official_label']}: {scheme['official_url']}")
        lines.append("")

    if has_sample:
        lines.append(tpl["sample_warn"])
    lines.append(tpl["follow_up"])
    return "\n".join(lines).strip()


def _sanitize_error_message(exc: Exception, api_key: str) -> str:
    """Redact API keys and query-string secrets from exception text before returning warnings."""
    msg = str(exc) or type(exc).__name__
    if api_key:
        msg = msg.replace(api_key, "***")
    msg = re.sub(r"([?&]key=)[^&\s]+", r"\1***", msg, flags=re.IGNORECASE)
    return msg


def generate_assistant_response(
    config: Any,
    all_schemes: List[Dict[str, Any]],
    message: str,
    language: str,
    history: List[Dict[str, Any]],
    user_profile: Optional[Dict[str, Any]] = None,
) -> Tuple[str, List[Dict[str, Any]], str, Optional[str]]:
    """Generate a grounded multilingual reply using configured LLM or local fallback.

    Returns: (reply_text, matched_schemes, mode, warning_message)
    """
    profile = extract_profile_hints(message, user_profile)
    matched_schemes = retrieve_relevant_schemes(all_schemes, message, profile, top_k=3)

    def _cfg(key: str, default: Any = "") -> Any:
        if isinstance(config, dict):
            return config.get(key, default)
        return getattr(config, key, default)

    api_key = str(_cfg("LLM_API_KEY", "") or "").strip()
    provider = str(_cfg("LLM_PROVIDER", "gemini") or "gemini").strip().lower()
    model = str(_cfg("LLM_MODEL", "gemini-3.5-flash-lite") or "gemini-3.5-flash-lite").strip()
    base_url = str(_cfg("LLM_BASE_URL", "https://api.openai.com/v1") or "https://api.openai.com/v1").strip().rstrip("/")
    timeout = int(_cfg("LLM_TIMEOUT_SECONDS", 25) or 25)

    if api_key:
        schemes_context = _build_grounding_context(matched_schemes)
        system_prompt = _build_system_prompt(language, profile, schemes_context)
        try:
            if provider == "gemini":
                reply = _call_gemini(api_key, model, system_prompt, history, message, timeout)
            elif provider in {"openai", "openai_compatible"}:
                effective_url = "https://api.openai.com/v1" if provider == "openai" else base_url
                reply = _call_openai_compatible(
                    effective_url, api_key, model, system_prompt, history, message, timeout
                )
            else:
                raise ValueError(f"Unsupported LLM_PROVIDER '{provider}'")
            return reply, matched_schemes, f"llm:{provider}:{model}", None
        except Exception as exc:
            reply = _build_local_grounded_reply(language, message, matched_schemes)
            safe_err = _sanitize_error_message(exc, api_key)
            warning = (
                f"Configured LLM provider ({provider}) was unavailable ({safe_err}); "
                "responded using Grounded Local Mode from verified SQLite records."
            )
            return reply, matched_schemes, "grounded_local_fallback", warning

    reply = _build_local_grounded_reply(language, message, matched_schemes)
    return reply, matched_schemes, "grounded_local", None
