"""Configurable LLM integration with strict RAG grounding and multilingual local fallback."""

import json
import re
from typing import Any, Dict, List, Optional, Tuple
import requests

from .eligibility import discover_schemes, evaluate_scheme_eligibility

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
        "general_intro": "Here are the schemes matching your search ({group_label}):",
        "general_info_banner": "General Scheme Search Mode: These results are general information for {group_label}, not personal eligibility confirmation.",
        "personal_not_eligible_banner": "Personal Eligibility Note: Based on your registered profile, you are not personally eligible for {group_label}-restricted schemes (shown for general information only).",
        "pwd_no_schemes": "The current Scheme Saathi AI database does not yet include schemes specifically reserved for persons with disabilities (PwD/Divyang). Rather than guessing, please check official disability welfare schemes on https://www.myscheme.gov.in or https://depwd.gov.in.",
        "past_not_found": "I could not find a matching previous conversation in your saved chat history. Please select a past chat from the sidebar or tell me the scheme name and details you would like to continue with.",
        "no_registered_profile": "No registered profile details were found yet. Please fill out your profile in 'Your needs / Profile' or share your age, occupation, gender, and state so I can check personalized eligibility.",
        "past_intro": "Continuing from your earlier conversation:",
        "sample_warn": "Note: Schemes marked [SAMPLE DEMO] are illustrative placeholders only.",
        "docs_label": "Required documents",
        "apply_label": "How to apply",
        "benefits_label": "Key benefits",
        "elig_label": "Eligibility note",
        "personal_status_label": "Your profile status",
        "not_eligible_short": "Not eligible for your registered profile (General info only)",
        "likely_eligible_short": "Likely eligible for your profile",
        "needs_verify_short": "Needs official portal verification",
        "official_label": "Official portal",
        "no_match": "I could not find an exact match in the current database. Please check myscheme.gov.in or tell me your age, occupation, and state.",
        "follow_up": "You can ask me about required documents, eligibility criteria, or step-by-step application for any of these schemes.",
        "groups": {
            "women": "Women-Specific Schemes",
            "farmers": "Farmer & Agriculture Schemes",
            "students": "Student & Education Schemes",
            "senior_citizens": "Senior Citizen & Pension Schemes",
            "artisans": "Artisan & Skill Schemes",
            "vendors": "Street Vendor & Micro-Business Schemes",
            "pwd": "Persons with Disabilities (PwD) Schemes",
        },
    },
    "hi": {
        "intro": "आपके प्रश्न और प्रोफ़ाइल के आधार पर, यहाँ सबसे उपयुक्त सरकारी योजनाएँ हैं:",
        "general_intro": "आपकी खोज ({group_label}) से संबंधित सरकारी योजनाएँ यहाँ हैं:",
        "general_info_banner": "सामान्य योजना खोज मोड: ये परिणाम {group_label} के लिए सामान्य जानकारी हैं, आपकी व्यक्तिगत पात्रता की पुष्टि नहीं।",
        "personal_not_eligible_banner": "व्यक्तिगत पात्रता सूचना: आपकी पंजीकृत प्रोफ़ाइल के अनुसार आप {group_label}-विशिष्ट योजनाओं के लिए व्यक्तिगत रूप से पात्र नहीं हैं (केवल सामान्य जानकारी के लिए दिखाया गया है)।",
        "pwd_no_schemes": "वर्तमान स्कीम साथी AI डेटाबेस में अभी दिव्यांगजनों (PwD) के लिए विशेष रूप से आरक्षित योजनाएँ शामिल नहीं हैं। सटीक और आधिकारिक योजनाओं के लिए कृपया https://www.myscheme.gov.in या https://depwd.gov.in देखें।",
        "past_not_found": "आपकी सहेजी गई चैट हिस्ट्री में इससे मिलती-जुलती पिछली बातचीत नहीं मिली। कृपया साइडबार से पिछली चैट चुनें या वह योजना व विवरण बताएं जिस पर आप आगे जानकारी चाहते हैं।",
        "no_registered_profile": "अभी कोई पंजीकृत प्रोफ़ाइल विवरण नहीं मिला है। कृपया 'प्रोफ़ाइल' में अपना विवरण भरें या अपनी आयु, व्यवसाय और राज्य बताएं ताकि मैं व्यक्तिगत पात्रता जांच सकूं।",
        "past_intro": "आपकी पिछली बातचीत के आधार पर आगे की जानकारी:",
        "sample_warn": "नोट: [SAMPLE DEMO] चिह्नित योजनाएँ केवल उदाहरण के लिए हैं।",
        "docs_label": "आवश्यक दस्तावेज़",
        "apply_label": "आवेदन प्रक्रिया",
        "benefits_label": "मुख्य लाभ",
        "elig_label": "पात्रता जानकारी",
        "personal_status_label": "आपकी प्रोफ़ाइल स्थिति",
        "not_eligible_short": "आपकी पंजीकृत प्रोफ़ाइल के लिए पात्र नहीं (केवल सामान्य जानकारी)",
        "likely_eligible_short": "आपकी प्रोफ़ाइल के लिए संभावित रूप से पात्र",
        "needs_verify_short": "आधिकारिक पोर्टल पर सत्यापन आवश्यक",
        "official_label": "आधिकारिक वेबसाइट",
        "no_match": "डेटाबेस में सटीक मिलान नहीं मिला। कृपया अपनी आयु, व्यवसाय और राज्य बताएं या myscheme.gov.in देखें।",
        "follow_up": "आप इनमें से किसी भी योजना के दस्तावेज़, पात्रता या आवेदन प्रक्रिया के बारे में पूछ सकते हैं।",
        "groups": {
            "women": "महिला-विशिष्ट योजनाएँ",
            "farmers": "किसान एवं कृषि योजनाएँ",
            "students": "छात्र एवं शिक्षा योजनाएँ",
            "senior_citizens": "वरिष्ठ नागरिक एवं पेंशन योजनाएँ",
            "artisans": "कारीगर एवं कौशल योजनाएँ",
            "vendors": "स्ट्रीट वेंडर एवं व्यवसाय योजनाएँ",
            "pwd": "दिव्यांगजन (PwD) योजनाएँ",
        },
    },
    "te": {
        "intro": "మీ ప్రశ్న మరియు వివరాల ఆధారంగా, మీకు సరిపోయే ప్రధాన ప్రభుత్వ పథకాలు ఇవి:",
        "general_intro": "మీరు అడిగిన శోధన ({group_label}) ప్రకారం ఉన్న ప్రభుత్వ పథకాలు ఇవి:",
        "general_info_banner": "సాధారణ పథక శోధన మోడ్: ఇవి {group_label} గురించి సాధారణ సమాచారం మాత్రమే, మీ వ్యక్తిగత అర్హత నిర్ధారణ కాదు.",
        "personal_not_eligible_banner": "వ్యక్తిగత అర్హత గమనిక: మీ నమోదైన ప్రొఫైల్ ప్రకారం మీరు {group_label} ప్రత్యేక పథకాలకు వ్యక్తిగతంగా అర్హులు కారు (సాధారణ సమాచారం కోసం మాత్రమే చూపబడింది).",
        "pwd_no_schemes": "ప్రస్తుత స్కీమ్ సాథీ AI డేటాబేస్‌లో దివ్యాంగుల (PwD) కోసం ప్రత్యేకంగా ఉన్న పథకాలు ఇంకా చేర్చబడలేదు. ఖచ్చితమైన అధికారిక పథకాల కోసం దయచేసి https://www.myscheme.gov.in లేదా https://depwd.gov.in చూడండి.",
        "past_not_found": "మీరు సేవ్ చేసిన చాట్ హిస్టరీలో దీనికి సంబంధించిన గత సంభాషణ కనిపించలేదు. దయచేసి సైడ్‌బార్ నుండి పాత చాట్ ఎంచుకోండి లేదా మీరు కొనసాగించాలనుకునే పథకం మరియు వివరాలు చెప్పండి.",
        "no_registered_profile": "ఇంకా నమోదైన ప్రొఫైల్ వివరాలు లేవు. దయచేసి మీ ప్రొఫైల్ నింపండి లేదా వ్యక్తిగత అర్హత తనిఖీ కోసం మీ వయసు, వృత్తి మరియు రాష్ట్రం చెప్పండి.",
        "past_intro": "మీ మునుపటి సంభాషణ ఆధారంగా కొనసాగింపు:",
        "sample_warn": "గమనిక: [SAMPLE DEMO] అని ఉన్న పథకాలు కేవలం డెమో ఉదాహరణలు మాత్రమే.",
        "docs_label": "అవసరమైన పత్రాలు",
        "apply_label": "దరఖాస్తు విధానం",
        "benefits_label": "ముఖ్య ప్రయోజనాలు",
        "elig_label": "అర్హత వివరాలు",
        "personal_status_label": "మీ ప్రొఫైల్ స్థితి",
        "not_eligible_short": "మీ నమోదైన ప్రొఫైల్‌కు అర్హత లేదు (సాధారణ సమాచారం మాత్రమే)",
        "likely_eligible_short": "మీ ప్రొఫైల్‌కు అర్హత ఉండే అవకాశం ఉంది",
        "needs_verify_short": "అధికారిక పోర్టల్‌లో ధృవీకరణ అవసరం",
        "official_label": "అధికారిక వెబ్‌సైట్",
        "no_match": "ప్రస్తుత డేటాబేస్‌లో ఖచ్చితమైన పథకం కనిపించలేదు. దయచేసి మీ వయసు, వృత్తి మరియు రాష్ట్రం చెప్పండి లేదా myscheme.gov.in చూడండి.",
        "follow_up": "ఈ పథకాలలో ఏదైనా పత్రాలు, అర్హత లేదా దరఖాస్తు విధానం గురించి నన్ను అడగండి.",
        "groups": {
            "women": "మహిళల ప్రత్యేక పథకాలు",
            "farmers": "రైతు & వ్యవసాయ పథకాలు",
            "students": "విద్యార్థి & విద్యా పథకాలు",
            "senior_citizens": "వయోవృద్ధులు & పెన్షన్ పథకాలు",
            "artisans": "చేతివృత్తి & నైపుణ్య పథకాలు",
            "vendors": "వీధి వ్యాపారులు & సూక్ష్మ వ్యాపార పథకాలు",
            "pwd": "దివ్యాంగుల (PwD) పథకాలు",
        },
    },
    "ta": {
        "intro": "உங்கள் கேள்வி மற்றும் விவரங்களின் அடிப்படையில் பொருத்தமான அரசுத் திட்டங்கள்:",
        "general_intro": "உங்கள் தேடலுக்கு ({group_label}) பொருந்தும் அரசுத் திட்டங்கள்:",
        "general_info_banner": "பொதுத் திட்ட தேடல் முறை: இவை {group_label} பற்றிய பொதுத் தகவல்கள் மட்டுமே, தனிப்பட்ட தகுதி உறுதிப்படுத்தல் அல்ல.",
        "personal_not_eligible_banner": "தனிப்பட்ட தகுதி குறிப்பு: உங்கள் பதிவு செய்யப்பட்ட சுயவிவரத்தின்படி {group_label} சிறப்புத் திட்டங்களுக்கு நீங்கள் தனிப்பட்ட முறையில் தகுதியற்றவர் (பொதுத் தகவலுக்காக மட்டுமே காட்டப்படுகிறது).",
        "pwd_no_schemes": "தற்போதைய ஸ்கீம் சாத்தி AI தரவுத்தளத்தில் மாற்றுத்திறனாளிகளுக்கான (PwD) சிறப்புத் திட்டங்கள் இன்னும் சேர்க்கப்படவில்லை. அதிகாரப்பூர்வ விவரங்களுக்கு https://www.myscheme.gov.in அல்லது https://depwd.gov.in பார்க்கவும்.",
        "past_not_found": "உங்கள் சேமிக்கப்பட்ட உரையாடல் வரலாற்றில் இதற்கான முந்தைய உரையாடல் கிடைக்கவில்லை. பக்கப் பட்டியில் இருந்து பழைய உரையாடலைத் தேர்ந்தெடுக்கவும் அல்லது திட்டத்தின் பெயரைக் கூறவும்.",
        "no_registered_profile": "பதிவு செய்யப்பட்ட சுயவிவர விவரங்கள் எதுவும் இல்லை. தனிப்பட்ட தகுதியைச் சரிபார்க்க உங்கள் சுயவிவரத்தை நிரப்பவும் அல்லது வயது, தொழில் மற்றும் மாநிலத்தைக் கூறவும்.",
        "past_intro": "உங்கள் முந்தைய உரையாடலின் தொடர்ச்சியாக:",
        "sample_warn": "குறிப்பு: [SAMPLE DEMO] எனக் குறிக்கப்பட்டவை மாதிரி தரவுகள் மட்டுமே.",
        "docs_label": "தேவையான ஆவணங்கள்",
        "apply_label": "விண்ணப்பிக்கும் முறை",
        "benefits_label": "முக்கிய நன்மைகள்",
        "elig_label": "தகுதி விவரம்",
        "personal_status_label": "உங்கள் சுயவிவர நிலை",
        "not_eligible_short": "உங்கள் பதிவு செய்யப்பட்ட சுயவிவரத்திற்கு தகுதியில்லை (பொதுத் தகவல் மட்டும்)",
        "likely_eligible_short": "உங்கள் சுயவிவரத்திற்கு தகுதியிருக்கலாம்",
        "needs_verify_short": "அதிகாரப்பூர்வ தளத்தில் சரிபார்ப்பு தேவை",
        "official_label": "அதிகாரப்பூர்வ தளம்",
        "no_match": "தற்போதைய தரவுத்தளத்தில் சரியான பொருத்தம் இல்லை. உங்கள் வயது, தொழில் மற்றும் மாநிலத்தைக் கூறவும் அல்லது myscheme.gov.in பார்க்கவும்.",
        "follow_up": "இந்தத் திட்டங்களின் ஆவணங்கள், தகுதி அல்லது விண்ணப்ப முறை பற்றி கேட்கலாம்.",
        "groups": {
            "women": "மகளிர் சிறப்புத் திட்டங்கள்",
            "farmers": "விவசாயம் மற்றும் விவசாயி திட்டங்கள்",
            "students": "மாணவர் மற்றும் கல்வித் திட்டங்கள்",
            "senior_citizens": "மூத்த குடிமக்கள் மற்றும் ஓய்வூதியத் திட்டங்கள்",
            "artisans": "கைவினைஞர் மற்றும் திறன் திட்டங்கள்",
            "vendors": "தெருவோர வியாபாரி மற்றும் சிறு தொழில் திட்டங்கள்",
            "pwd": "மாற்றுத்திறனாளிகள் (PwD) திட்டங்கள்",
        },
    },
    "kn": {
        "intro": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಮತ್ತು ವಿವರಗಳ ಆಧಾರದ ಮೇಲೆ ಸೂಕ್ತ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು ಇಲ್ಲಿವೆ:",
        "general_intro": "ನಿಮ್ಮ ಹುಡುಕಾಟಕ್ಕೆ ({group_label}) ಹೊಂದಾಣಿಕೆಯಾಗುವ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು ಇಲ್ಲಿವೆ:",
        "general_info_banner": "ಸಾಮಾನ್ಯ ಯೋಜನೆ ಹುಡುಕಾಟ ಮೋಡ್: ಈ ಫಲಿತಾಂಶಗಳು {group_label} ಕುರಿತ ಸಾಮಾನ್ಯ ಮಾಹಿತಿ ಮಾತ್ರ, ವೈಯಕ್ತಿಕ ಅರ್ಹತೆ ದೃಢೀಕರಣವಲ್ಲ.",
        "personal_not_eligible_banner": "ವೈಯಕ್ತಿಕ ಅರ್ಹತೆ ಸೂಚನೆ: ನಿಮ್ಮ ನೋಂದಾಯಿತ ಪ್ರೊಫೈಲ್ ಪ್ರಕಾರ ನೀವು {group_label} ವಿಶೇಷ ಯೋಜನೆಗಳಿಗೆ ವೈಯಕ್ತಿಕವಾಗಿ ಅರ್ಹರಲ್ಲ (ಸಾಮಾನ್ಯ ಮಾಹಿತಿಗಾಗಿ ಮಾತ್ರ ತೋರಿಸಲಾಗಿದೆ).",
        "pwd_no_schemes": "ಪ್ರಸ್ತುತ ಸ್ಕೀಮ್ ಸಾಥಿ AI ಡೇಟಾಬೇಸ್‌ನಲ್ಲಿ ದಿವ್ಯಾಂಗರಿಗೆ (PwD) ಮೀಸಲಾದ ವಿಶೇಷ ಯೋಜನೆಗಳು ಇನ್ನೂ ಸೇರಿಲ್ಲ. ಅಧಿಕೃತ ಯೋಜನೆಗಳಿಗಾಗಿ ದಯವಿಟ್ಟು https://www.myscheme.gov.in ಅಥವಾ https://depwd.gov.in ನೋಡಿ.",
        "past_not_found": "ನಿಮ್ಮ ಉಳಿಸಿದ ಚಾಟ್ ಇತಿಹಾಸದಲ್ಲಿ ಹೊಂದಾಣಿಕೆಯ ಹಿಂದಿನ ಸಂಭಾಷಣೆ ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಸೈಡ್‌ಬಾರ್‌ನಿಂದ ಹಳೆಯ ಚಾಟ್ ಆಯ್ಕೆಮಾಡಿ ಅಥವಾ ಯೋಜನೆಯ ಹೆಸರನ್ನು ತಿಳಿಸಿ.",
        "no_registered_profile": "ಇನ್ನೂ ಯಾವುದೇ ನೋಂದಾಯಿತ ಪ್ರೊಫೈಲ್ ವಿವರಗಳು ಲಭ್ಯವಿಲ್ಲ. ವೈಯಕ್ತಿಕ ಅರ್ಹತೆ ಪರಿಶೀಲಿಸಲು ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರೊಫೈಲ್ ಭರ್ತಿ ಮಾಡಿ ಅಥವಾ ವಯಸ್ಸು, ವೃತ್ತಿ ಮತ್ತು ರಾಜ್ಯವನ್ನು ತಿಳಿಸಿ.",
        "past_intro": "ನಿಮ್ಮ ಹಿಂದಿನ ಸಂಭಾಷಣೆಯ ಮುಂದುವರಿಕೆಯಾಗಿ:",
        "sample_warn": "ಸೂಚನೆ: [SAMPLE DEMO] ಎಂದು ಗುರುತಿಸಲಾದ ಯೋಜನೆಗಳು ಕೇವಲ ಮಾದರಿ ಉದಾಹರಣೆಗಳಾಗಿವೆ.",
        "docs_label": "ಅಗತ್ಯ ದಾಖಲೆಗಳು",
        "apply_label": "ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ",
        "benefits_label": "ಪ್ರಮುಖ ಪ್ರಯೋಜನಗಳು",
        "elig_label": "ಅರ್ಹತೆ ವಿವರ",
        "personal_status_label": "ನಿಮ್ಮ ಪ್ರೊಫೈಲ್ ಸ್ಥಿತಿ",
        "not_eligible_short": "ನಿಮ್ಮ ನೋಂದಾಯಿತ ಪ್ರೊಫೈಲ್‌ಗೆ ಅರ್ಹವಲ್ಲ (ಸಾಮಾನ್ಯ ಮಾಹಿತಿ ಮಾತ್ರ)",
        "likely_eligible_short": "ನಿಮ್ಮ ಪ್ರೊಫೈಲ್‌ಗೆ ಅರ್ಹವಾಗುವ ಸಾಧ್ಯತೆಯಿದೆ",
        "needs_verify_short": "ಅಧಿಕೃತ ಪೋರ್ಟಲ್ ಪರಿಶೀಲನೆ ಅಗತ್ಯ",
        "official_label": "ಅಧಿಕೃತ ಜಾಲತಾಣ",
        "no_match": "ಪ್ರಸ್ತುತ ಡೇಟಾಬೇಸ್‌ನಲ್ಲಿ ನಿಖರ ಹೊಂದಾಣಿಕೆ ಸಿಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ವಯಸ್ಸು, ವೃತ್ತಿ ಮತ್ತು ರಾಜ್ಯವನ್ನು ತಿಳಿಸಿ ಅಥವಾ myscheme.gov.in ನೋಡಿ.",
        "follow_up": "ಈ ಯೋಜನೆಗಳ ದಾಖಲೆಗಳು, ಅರ್ಹತೆ ಅಥವಾ ಅರ್ಜಿ ಪ್ರಕ್ರಿಯೆಯ ಬಗ್ಗೆ ಕೇಳಬಹುದು.",
        "groups": {
            "women": "ಮಹಿಳಾ ವಿಶೇಷ ಯೋಜನೆಗಳು",
            "farmers": "ರೈತ ಮತ್ತು ಕೃಷಿ ಯೋಜನೆಗಳು",
            "students": "ವಿದ್ಯಾರ್ಥಿ ಮತ್ತು ಶಿಕ್ಷಣ ಯೋಜನೆಗಳು",
            "senior_citizens": "ಹಿರಿಯ ನಾಗರಿಕ ಮತ್ತು ಪಿಂಚಣಿ ಯೋಜನೆಗಳು",
            "artisans": "ಕುಶಲಕರ್ಮಿ ಮತ್ತು ಕೌಶಲ್ಯ ಯೋಜನೆಗಳು",
            "vendors": "ಬೀದಿ ವ್ಯಾಪಾರಿ ಮತ್ತು ಸಣ್ಣ ವ್ಯಾಪಾರ ಯೋಜನೆಗಳು",
            "pwd": "ದಿವ್ಯಾಂಗರ (PwD) ಯೋಜನೆಗಳು",
        },
    },
    "ml": {
        "intro": "നിങ്ങളുടെ ചോദ്യവും വിവരങ്ങളും അടിസ്ഥാനമാക്കി ഏറ്റവും അനുയോജ്യമായ സർക്കാർ പദ്ധതികൾ:",
        "general_intro": "നിങ്ങളുടെ തിരയലിന് ({group_label}) അനുയോജ്യമായ സർക്കാർ പദ്ധതികൾ ഇവയാണ്:",
        "general_info_banner": "പൊതു പദ്ധതി തിരയൽ മോഡ്: ഇവ {group_label} സംബന്ധിച്ച പൊതുവായ വിവരങ്ങൾ മാത്രമാണ്, വ്യക്തിഗത യോഗ്യതാ സ്ഥിരീകരണമല്ല.",
        "personal_not_eligible_banner": "വ്യക്തിഗത യോഗ്യതാ കുറിപ്പ്: നിങ്ങളുടെ രജിസ്റ്റർ ചെയ്ത പ്രൊഫൈൽ പ്രകാരം {group_label} പ്രത്യേക പദ്ധതികൾക്ക് നിങ്ങൾ വ്യക്തിപരമായി യോഗ്യനല്ല (പൊതു വിവരത്തിനായി മാത്രം നൽകുന്നു).",
        "pwd_no_schemes": "നിലവിലെ സ്കീം സാഥി AI ഡാറ്റാബേസിൽ ഭിന്നശേഷിക്കാർക്കുള്ള (PwD) പ്രത്യേക പദ്ധതികൾ ഇതുവരെ ഉൾപ്പെടുത്തിയിട്ടില്ല. ഔദ്യോഗിക പദ്ധതികൾക്കായി ദയവായി https://www.myscheme.gov.in അല്ലെങ്കിൽ https://depwd.gov.in സന്ദർശിക്കുക.",
        "past_not_found": "നിങ്ങളുടെ സേവ് ചെയ്ത ചാറ്റ് ചരിത്രത്തിൽ ഇതുമായി ബന്ധപ്പെട്ട മുൻ സംഭാഷണം കണ്ടെത്താനായില്ല. ദയവായി സൈഡ്‌ബാറിൽ നിന്ന് പഴയ ചാറ്റ് തിരഞ്ഞെടുക്കുകയോ പദ്ധതിയുടെ പേര് നൽകുകയോ ചെയ്യുക.",
        "no_registered_profile": "രജിസ്റ്റർ ചെയ്ത പ്രൊഫൈൽ വിവരങ്ങളൊന്നും കണ്ടെത്തിയില്ല. വ്യക്തിഗത യോഗ്യത പരിശോധിക്കാൻ ദയവായി പ്രൊഫൈൽ പൂരിപ്പിക്കുക അല്ലെങ്കിൽ പ്രായം, തൊഴിൽ, സംസ്ഥാനം എന്നിവ നൽകുക.",
        "past_intro": "നിങ്ങളുടെ മുൻ സംഭാഷണത്തിന്റെ തുടർച്ചയായി:",
        "sample_warn": "ശ്രദ്ധിക്കുക: [SAMPLE DEMO] എന്ന് രേഖപ്പെടുത്തിയവ ഉദാഹരണങ്ങൾ മാത്രമാണ്.",
        "docs_label": "ആവശ്യമായ രേഖകൾ",
        "apply_label": "അപേക്ഷിക്കേണ്ട വിധം",
        "benefits_label": "പ്രധാന ആനുകൂല്യങ്ങൾ",
        "elig_label": "യോഗ്യതാ വിവരങ്ങൾ",
        "personal_status_label": "നിങ്ങളുടെ പ്രൊഫൈൽ നില",
        "not_eligible_short": "നിങ്ങളുടെ രജിസ്റ്റർ ചെയ്ത പ്രൊഫൈലിന് യോഗ്യമല്ല (പൊതു വിവരം മാത്രം)",
        "likely_eligible_short": "നിങ്ങളുടെ പ്രൊഫൈലിന് യോഗ്യതയുണ്ടാകാം",
        "needs_verify_short": "ഔദ്യോഗിക പോർട്ടലിൽ പരിശോധന ആവശ്യമാണ്",
        "official_label": "ഔദ്യോഗിക വെബ്സൈറ്റ്",
        "no_match": "നിലവിലെ ഡാറ്റാബേസിൽ കൃത്യമായ പദ്ധതി കണ്ടെത്താനായില്ല. നിങ്ങളുടെ പ്രായം, തൊഴിൽ, സംസ്ഥാനം എന്നിവ നൽകുക അല്ലെങ്കിൽ myscheme.gov.in സന്ദർശിക്കുക.",
        "follow_up": "ഈ പദ്ധതികളുടെ രേഖകൾ, യോഗ്യത, അപേക്ഷാ നടപടിക്രമം എന്നിവയെക്കുറിച്ച് ചോദിക്കാം.",
        "groups": {
            "women": "വനിതാ പ്രത്യേക പദ്ധതികൾ",
            "farmers": "കർഷക & കാർഷിക പദ്ധതികൾ",
            "students": "വിദ്യാർത്ഥി & വിദ്യാഭ്യാസ പദ്ധതികൾ",
            "senior_citizens": "മുതിർന്ന പൗരന്മാർ & പെൻഷൻ പദ്ധതികൾ",
            "artisans": "കരകൗശല & നൈപുണ്യ പദ്ധതികൾ",
            "vendors": "തെരുവോര കച്ചവട & ചെറുകിട ബിസിനസ് പദ്ധതികൾ",
            "pwd": "ഭിന്നശേഷി (PwD) പദ്ധതികൾ",
        },
    },
}

QUERY_SYNONYMS = {
    "pm-kisan": ["kisan", "farmer", "farming", "agriculture", "crop", "కిసాన్", "రైతు", "किसान", "खेती", "விவசாய", "ರೈತ", "കർഷക"],
    "pm-fasal-bima-yojana": ["fasal", "bima", "pmfby", "crop insurance", "insurance", "farmer", "పంట బీమా", "ఫసల్", "फसल बीमा", "பயிர் காப்பீடு", "ಬೆಳೆ ವಿಮೆ", "വിള ഇൻഷുറൻസ്"],
    "ayushman-bharat-pmjay": ["ayushman", "pmjay", "health", "hospital", "medical", "insurance", "ఆరోగ్య", "ఆసుపత్రి", "आयुष्मान", "स्वास्थ्य", "अस्पताल", "மருத்துவ", "ಆರೋಗ್ಯ", "ആരോഗ്യ"],
    "pm-vishwakarma": ["vishwakarma", "artisan", "carpenter", "tailor", "potter", "blacksmith", "barber", "toolkit", "విశ్వకర్మ", "చేతివృత్తి", "विश्वकर्मा", "कारीगर", "கைவினை", "ವಿಶ್ವಕರ್ಮ", "വിശ്വകർമ്മ"],
    "pm-mudra-yojana": ["mudra", "business", "loan", "shop", "shishu", "kishore", "tarun", "ముద్ర", "వ్యాపార", "రుణం", "मुद्रा", "व्यापार", "ऋण", "முத்ரா", "ಕಿಶೋರ್", "മുദ്ര"],
    "pm-ujjwala-yojana": ["ujjwala", "lpg", "gas", "cylinder", "cooking", "stove", "women", "woman", "female", "mahila", "ఉజ్వల", "గ్యాస్", "మహిళ", "उज्ज्वला", "गैस", "महिला", "எரிவாயு", "மகளிர்", "ಉಜ್ವಲ", "ಮಹಿಳೆ", "ഉജ്ജ്വല", "സ്ത്രീ"],
    "atal-pension-yojana": ["atal", "pension", "retirement", "old age", "పెన్షన్", "पेंशन", "ஓய்வூதியம்", "ಪಿಂಚಣಿ", "പെൻഷൻ"],
    "pm-svanidhi": ["svanidhi", "street vendor", "vendor", "hawker", "వీధి వ్యాపారి", "स्वनिधि", "रेहड़ी", "தெருவோர", "ಬೀದಿ ವ್ಯಾಪಾರಿ", "തെരുവോര"],
    "pm-awas-yojana": ["awas", "house", "housing", "home", "pucca", "urban", "pmay-u", "ఆవాస్", "ఇల్లు", "आवास", "मकान", "घर", "வீடு", "ಮನೆ", "വീട്"],
    "pm-awas-yojana-gramin": ["gramin", "rural house", "pmay-g", "awas", "kutcha", "గ్రామీణ ఆవాస్", "ग्रामीण आवास", "கிராமப்புற வீடு", "ಗ್ರಾಮೀಣ ಆವಾಸ್", "ഗ്രാമീണ ഭവനം"],
    "pm-jan-dhan-yojana": ["jan dhan", "jandhan", "pmjdy", "bank account", "zero balance", "rupay", "జన్ ధన్", "జన ధన్", "जन धन", "ஜன் தன்", "ಜನ್ ಧನ್", "ജൻ ധൻ"],
    "pm-surya-ghar": ["surya", "solar", "rooftop", "bijli", "electricity", "muft", "సూర్య ఘర్", "సోలార్", "सूर्य घर", "सोलर", "बिजली", "சூர்ய கர்", "ಸೂರ್ಯ ಘರ್", "സൂര്യ ഘർ"],
    "e-shram": ["eshram", "e-shram", "uan", "unorganised", "unorganized", "worker", "gig", "labour", "labor", "ఇ-శ్రమ్", "ई-श्रम", "श्रमिक", "இ-ஷ்ரம்", "ಇ-ಶ್ರಮ್", "ഇ-ശ്രം"],
    "pm-matru-vandana-yojana": ["matru", "vandana", "pmmvy", "maternity", "pregnant", "pregnancy", "mother", "women", "మాతృ", "గర్భిణీ", "मातृ", "गर्भवती", "மகப்பேறு", "ಮಾತೃ", "ഗർഭിണി"],
    "nsap-social-assistance": ["nsap", "ignoaps", "ignwps", "igndps", "widow", "disability", "disabled", "divyang", "bpl pension", "old age pension", "దివ్యాంగ", "వితంతు", "दिव्यांग", "विधवा", "மாற்றுத்திறனாளி", "ಅಂಗವಿಕಲ", "ഭിന്നശേഷി"],
    "national-scholarship-portal": ["scholarship", "scholarships", "student", "college", "school", "education", "study", "nsp", "స్కాలర్", "విద్యార్థి", "छात्रवृत्ति", "छात्र", "உதவித்தொகை", "ವಿದ್ಯಾರ್ಥಿ", "സ്കോളർഷിപ്പ്"],
    "sukanya-samriddhi-yojana": ["sukanya", "girl", "daughter", "child", "saving", "women", "female", "mahila", "సుకన్య", "ఆడపిల్ల", "మహిళ", "सुकन्या", "बेटी", "महिला", "பெண் குழந்தை", "மகளிர்", "ಸುಕನ್ಯಾ", "ಮಹಿಳೆ", "സുകന്യ", "സ്ത്രീ"],
}

GROUP_KEYWORDS = {
    "pwd": [
        "disabilit", "disabled", "divyang", "handicapped", "pwbd", "pwd", "differently abled",
        "దివ్యాంగ", "వికలాంగ", "వైకల్య",
        "दिव्यांग", "विकलांग", "निःशक्त",
        "மாற்றுத்திறனாளி", "ஊனமுற்ற",
        "ಅಂಗವಿಕಲ", "ದಿವ್ಯಾಂಗ",
        "ഭിന്നശേഷി", "വികലാംഗ",
    ],
    "women": [
        "women", "woman", "female", "ladies", "mahila", "girl child", "girl", "daughter",
        "మహిళ", "ఆడపిల్ల", "బాలిక", "స్త్రీ",
        "महिला", "लड़की", "बेटी", "बालिका", "नारी",
        "பெண்", "மகளிர்", "சிறுமி",
        "ಮಹಿಳೆ", "ಹೆಣ್ಣು", "ಬಾಲಕಿ",
        "സ്ത്രീ", "വനിത", "പെൺകുട്ടി",
    ],
    "farmers": [
        "farmer", "farming", "agriculture", "crop", "cultivator",
        "రైతు", "వ్యవసాయ", "పంట",
        "किसान", "खेती", "कृषि",
        "விவசாய", "விவசாயி",
        "ರೈತ", "ಕೃಷಿ",
        "കർഷക", "കൃഷി",
    ],
    "students": [
        "student", "scholarship", "college", "school", "education", "study",
        "విద్యార్థి", "స్కాలర్", "విద్య",
        "छात्र", "छात्रवृत्ति", "विद्यार्थी", "शिक्षा",
        "மாணவ", "உதவித்தொகை", "கல்வி",
        "ವಿದ್ಯಾರ್ಥಿ", "ವಿದ್ಯಾರ್ಥಿವೇತನ", "ಶಿಕ್ಷಣ",
        "വിദ്യാർത്ഥി", "സ്കോളർഷിപ്പ്", "വിദ്യാഭ്യാസം",
    ],
    "senior_citizens": [
        "senior citizen", "senior", "elderly", "old age", "70+", "60+", "pension",
        "వయోవృద్ధ", "వృద్ధాప్య", "పెన్షన్",
        "वरिष्ठ नागरिक", "बुजुर्ग", "पेंशन",
        "மூத்த குடிமகன்", "முதியோர்", "ஓய்வூதியம்",
        "ಹಿರಿಯ ನಾಗರಿಕ", "ವೃದ್ಧಾಪ್ಯ", "ಪಿಂಚಣಿ",
        "മുതിർന്ന പൗരൻ", "വയോജന", "പെൻഷൻ",
    ],
    "artisans": [
        "artisan", "craftsperson", "carpenter", "tailor", "potter", "blacksmith", "vishwakarma",
        "చేతివృత్తి", "విశ్వకర్మ",
        "कारीगर", "विश्वकर्मा",
        "கைவினை", "விஸ்வகர்மா",
        "ಕುಶಲಕರ್ಮಿ", "ವಿಶ್ವಕರ್ಮ",
        "കരകൗശല", "വിശ്വകർമ്മ",
    ],
    "vendors": [
        "street vendor", "vendor", "hawker", "svanidhi",
        "వీధి వ్యాపారి", "స్వనిధి",
        "रेहड़ी", "स्ट्रीट वेंडर", "स्वनिधि",
        "தெருவோர", "ஸ்வநிதி",
        "ಬೀದಿ ವ್ಯಾಪಾರಿ", "ಸ್ವನಿಧಿ",
        "തെരുവോര", "സ്വനിധി",
    ],
}

PERSONAL_ELIGIBILITY_PHRASES = [
    "i am eligible", "am i eligible", "schemes for me", "eligible for me",
    "my eligibility", "what can i apply", "can i apply", "check my",
    "registered profile", "my profile", "profile details", "personalized", "personalised",
    "based on my profile", "using my profile",
    "నాకు అర్హత", "నాకు ఏ పథకాలు", "నేను ఏ పథకాలకు", "నా ప్రొఫైల్", "నమోదైన ప్రొఫైల్",
    "मैं पात्र", "मेरे लिए", "मैं किन योजनाओं", "मेरी प्रोफ़ाइल", "पंजीकृत प्रोफ़ाइल",
    "எனக்கு தகுதி", "நான் எந்தத் திட்டங்களுக்கு", "என் சுயவிவரம்",
    "ನನಗೆ ಅರ್ಹತೆ", "ನಾನು ಯಾವ ಯೋಜನೆಗಳಿಗೆ", "ನನ್ನ ಪ್ರೊಫೈಲ್",
    "എനിക്ക് യോഗ്യത", "എനിക്ക് ഏതൊക്കെ പദ്ധതികൾ", "എന്റെ പ്രൊഫൈൽ",
]

PAST_REFERENCE_PHRASES = [
    "earlier", "previous chat", "previous conversation", "last time", "last chat",
    "last conversation", "continue what we discussed", "discussed earlier",
    "mentioned in my previous", "shared earlier", "asked you about", "talked about",
    "we discussed", "remember what i", "before in chat",
    "గత సంభాషణ", "ముందు చాట్", "ఇంతకు ముందు", "గతంలో", "కిందటిసారి", "ముందు అడిగాను", "ముందు చెప్పిన", "కొనసాగించు", "కొనసాగించండి",
    "पिछली बातचीत", "पिछली चैट", "पहले बताया", "पहले पूछा", "पिछली बार", "पहले साझा", "जारी रख",
    "முந்தைய உரையாடல்", "முன்பு கேட்டேன்", "முன்பு சொன்ன", "கடந்த முறை", "தொடரவும்",
    "ಹಿಂದಿನ ಸಂಭಾಷಣೆ", "ಹಿಂದಿನ ಚಾಟ್", "ಮೊದಲು ಕೇಳಿದ", "ಮೊದಲು ಹೇಳಿದ", "ಕಳೆದ ಬಾರಿ", "ಮುಂದುವರಿಸಿ",
    "മുൻ സംഭാഷണം", "കഴിഞ്ഞ തവണ", "നേരത്തെ ചോദിച്ച", "നേരത്തെ പറഞ്ഞ", "തുടരുക",
]

FIRST_PERSON_PREFIXES = [
    "i am ", "i'm ", "నేను ", "मैं ", "நான் ", "ನಾನು ", "ഞാൻ ",
]


def detect_explicit_profile_request(message: str) -> bool:
    """Return True only when the user explicitly requests personalized/registered-profile checks."""
    lower = (message or "").lower()
    return any(phrase in lower for phrase in PERSONAL_ELIGIBILITY_PHRASES)


def detect_past_conversation_reference(message: str) -> bool:
    """Return True when the user explicitly refers to a previous conversation."""
    lower = (message or "").lower()
    return any(phrase in lower for phrase in PAST_REFERENCE_PHRASES)


def _has_meaningful_profile(profile: Optional[Dict[str, Any]]) -> bool:
    if not profile:
        return False
    return bool(
        profile.get("age")
        or (profile.get("gender") and str(profile.get("gender")).strip().lower() not in {"", "any"})
        or profile.get("occupation")
        or profile.get("state")
        or (profile.get("rural_urban") and str(profile.get("rural_urban")).strip().lower() not in {"", "any"})
        or profile.get("annual_income_inr")
    )


def detect_search_context(message: str, user_profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Separate explicit group-specific search queries from registered profile eligibility mode."""
    lower = message.lower().strip()
    has_profile = _has_meaningful_profile(user_profile)

    requested_group: Optional[str] = None
    for group_key in ("pwd", "women", "farmers", "students", "senior_citizens", "artisans", "vendors"):
        if any(kw in lower for kw in GROUP_KEYWORDS[group_key]):
            requested_group = group_key
            break

    is_personal_elig_query = any(phrase in lower for phrase in PERSONAL_ELIGIBILITY_PHRASES)
    is_first_person = any(lower.startswith(p) or f" {p}" in lower for p in FIRST_PERSON_PREFIXES)

    # Explicit group searches override the registered profile unless the user is purely asking
    # about their own personal eligibility without naming a specific target group.
    if requested_group == "pwd":
        mode = "general_group_search"
    elif requested_group == "women":
        mode = "general_group_search"
    elif requested_group and (not is_personal_elig_query or not is_first_person or has_profile):
        # If the user has a registered profile and asks e.g. "Show farmer schemes", or asks
        # third-person "farmer schemes" / "student schemes", treat as general group search.
        # Only stay in my_profile when the user has NO registered profile and states "I am a farmer..."
        if is_first_person and not has_profile:
            mode = "my_profile"
        else:
            mode = "general_group_search"
    else:
        mode = "my_profile"

    return {
        "mode": mode,
        "requested_group": requested_group if mode == "general_group_search" else None,
        "has_registered_profile": has_profile,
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


def _filter_schemes_for_group(
    all_schemes: List[Dict[str, Any]],
    requested_group: str,
) -> List[Dict[str, Any]]:
    """Filter schemes strictly by target group without inventing or misclassifying neutral schemes."""
    filtered: List[Dict[str, Any]] = []
    for scheme in all_schemes:
        rules = scheme.get("eligibility_rules", {})
        rule_gender = (rules.get("gender") or "any").lower()
        rule_occs = [o.lower() for o in rules.get("occupations", ["all"])]
        cat = scheme.get("category", "")

        if requested_group == "pwd":
            # NSAP includes IGNDPS (Indira Gandhi National Disability Pension Scheme for 80%+ severe disability, BPL)
            if scheme["slug"] == "nsap-social-assistance":
                filtered.append(scheme)
        elif requested_group == "women":
            # Only return schemes exclusively targeted at women / girl children / mothers (never gender='any')
            if rule_gender == "female":
                filtered.append(scheme)
        elif requested_group == "farmers":
            if cat == "Agriculture" or (
                "all" not in rule_occs and any(o in rule_occs for o in ("farmer", "agriculture", "landholding farmer"))
            ):
                filtered.append(scheme)
        elif requested_group == "students":
            if cat == "Education & Scholarships" or (
                "all" not in rule_occs and any(o in rule_occs for o in ("student", "youth", "job seeker"))
            ):
                filtered.append(scheme)
        elif requested_group == "senior_citizens":
            if scheme["slug"] in {"ayushman-bharat-pmjay", "atal-pension-yojana", "nsap-social-assistance"}:
                filtered.append(scheme)
        elif requested_group == "artisans":
            if cat == "Artisans & Skills" or ("all" not in rule_occs and "artisan" in rule_occs):
                filtered.append(scheme)
        elif requested_group == "vendors":
            if any(o in rule_occs for o in ("street vendor", "vendor", "hawker")):
                filtered.append(scheme)

    return filtered


def _profile_matches_group(user_profile: Dict[str, Any], requested_group: str) -> bool:
    """Check whether the user's registered profile aligns with the requested group."""
    gender = (user_profile.get("gender") or "").strip().lower()
    occ = (user_profile.get("occupation") or "").strip().lower()
    if requested_group == "women":
        return gender == "female"
    if requested_group == "farmers":
        return "farmer" in occ or "agri" in occ
    if requested_group == "students":
        return "student" in occ
    if requested_group == "artisans":
        return any(w in occ for w in ("artisan", "tailor", "carpenter", "potter"))
    if requested_group == "vendors":
        return "vendor" in occ or "business" in occ
    if requested_group == "senior_citizens":
        try:
            return int(user_profile.get("age") or 0) >= 60
        except (TypeError, ValueError):
            return False
    return False


def _extract_profile_from_past_sessions(past_sessions: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
    """Extract non-sensitive profile hints (age, occupation) from retrieved past user messages."""
    merged: Dict[str, Any] = {}
    if not past_sessions:
        return merged
    for sess in past_sessions:
        for msg in sess.get("messages", []):
            if msg.get("role") == "user":
                hints = extract_profile_hints(msg.get("content", ""), merged)
                for k in ("age", "occupation"):
                    if hints.get(k) and not merged.get(k):
                        merged[k] = hints[k]
    return merged


def _extract_slugs_from_past_sessions(past_sessions: Optional[List[Dict[str, Any]]]) -> List[str]:
    slugs: List[str] = []
    if not past_sessions:
        return slugs
    for sess in past_sessions:
        for msg in sess.get("messages", []):
            for slug in msg.get("matched_slugs", []):
                if slug not in slugs:
                    slugs.append(slug)
    return slugs


def retrieve_schemes_with_context(
    all_schemes: List[Dict[str, Any]],
    message: str,
    user_profile: Optional[Dict[str, Any]] = None,
    language: str = "en",
    top_k: int = 3,
    use_profile: bool = False,
    past_sessions: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Retrieve schemes under cleanly separated General Search vs Opt-in My Profile contexts."""
    registered_profile = dict(user_profile or {})
    explicit_profile_req = detect_explicit_profile_request(message)
    should_use_registered = bool(use_profile) or explicit_profile_req

    past_profile = _extract_profile_from_past_sessions(past_sessions)
    past_slugs = _extract_slugs_from_past_sessions(past_sessions)

    active_registered = dict(registered_profile) if should_use_registered else {}
    if past_profile:
        for k, v in past_profile.items():
            if not active_registered.get(k):
                active_registered[k] = v

    ctx = detect_search_context(message, active_registered)
    tpl = MULTILINGUAL_TEMPLATES.get(language, MULTILINGUAL_TEMPLATES["en"])
    has_active_profile = _has_meaningful_profile(active_registered)

    # 1. Explicit group-specific search (e.g., women, farmers, students, senior citizens, PwD)
    if ctx["mode"] == "general_group_search":
        group_key = ctx["requested_group"] or "general"
        group_label = tpl["groups"].get(group_key, group_key.replace("_", " ").title())
        group_schemes = _filter_schemes_for_group(all_schemes, group_key)

        enriched_results: List[Dict[str, Any]] = []
        any_personal_not_eligible = False
        profile_applied = should_use_registered and has_active_profile
        any_profile_conflict = profile_applied and not _profile_matches_group(active_registered, group_key)

        for scheme in group_schemes:
            item = dict(scheme)
            if profile_applied:
                personal_assess = evaluate_scheme_eligibility(item, active_registered)
                if personal_assess["status"] == "not_eligible":
                    any_personal_not_eligible = True
            else:
                personal_assess = {
                    "status": "needs_verification",
                    "score": 50,
                    "passed_checks": [],
                    "failed_checks": [],
                    "verification_needed": item.get("eligibility_rules", {}).get("criteria_list", []),
                    "exclusions": item.get("eligibility_rules", {}).get("exclusions", []),
                }

            is_general_only = (
                (not profile_applied)
                or (personal_assess["status"] == "not_eligible")
                or any_profile_conflict
            )
            item["eligibility_assessment"] = personal_assess
            item["search_context"] = "general_search"
            item["general_info_only"] = is_general_only
            item["requested_group"] = group_key
            enriched_results.append(item)

        enriched_results.sort(key=lambda x: (1 if x["is_sample"] else 0, x["id"]))
        selected = enriched_results[:top_k]

        if group_key == "pwd" and not selected:
            notice = tpl["pwd_no_schemes"]
        elif profile_applied and (
            any_personal_not_eligible or (group_key == "women" and (active_registered.get("gender") or "").lower() == "male")
        ):
            notice = tpl["personal_not_eligible_banner"].format(group_label=group_label)
        else:
            notice = tpl["general_info_banner"].format(group_label=group_label)

        context_meta = {
            "mode": "general_group_search",
            "requested_group": group_key,
            "group_label": group_label,
            "has_registered_profile": _has_meaningful_profile(registered_profile),
            "profile_used": profile_applied,
            "personal_profile_not_eligible": any_personal_not_eligible,
            "general_info_only": any(s.get("general_info_only") for s in selected) if selected else True,
            "context_notice": notice,
        }
        return selected, context_meta

    # 2. Check if personalization is actually requested or inline profile hints exist
    inline_hints = extract_profile_hints(message, {})
    inline_only_profile = {k: v for k, v in inline_hints.items() if k != "requirement"}
    has_inline_profile = _has_meaningful_profile(inline_only_profile)
    use_my_profile_mode = should_use_registered or has_inline_profile or bool(past_profile)

    lower = message.lower()
    explicit_hits: Dict[str, int] = {}
    for slug, keywords in QUERY_SYNONYMS.items():
        hits = sum(1 for kw in keywords if kw in lower)
        if hits > 0:
            explicit_hits[slug] = hits

    if not use_my_profile_mode:
        # General Scheme Lookup Mode (do NOT silently inject registered profile!)
        ranked = discover_schemes(all_schemes, {"requirement": message[:180]}, include_not_eligible=True)
        for item in ranked:
            bonus = explicit_hits.get(item["slug"], 0) * 45
            if item["short_name"].lower() in lower:
                bonus += 60
            if item["slug"] in past_slugs:
                bonus += 40
            item["_chat_rank"] = item["eligibility_assessment"]["score"] + bonus
            item["search_context"] = "general_search"
            item["general_info_only"] = True

        ranked.sort(key=lambda x: (-x["_chat_rank"], 1 if x["is_sample"] else 0))
        selected = [s for s in ranked if s["_chat_rank"] >= 55][:top_k] or ranked[:top_k]
        for s in selected:
            s.pop("_chat_rank", None)

        context_meta = {
            "mode": "general_search",
            "requested_group": None,
            "group_label": None,
            "has_registered_profile": _has_meaningful_profile(registered_profile),
            "profile_used": False,
            "personal_profile_not_eligible": False,
            "general_info_only": True,
            "context_notice": None,
        }
        return selected, context_meta

    # 3. My Profile Eligibility Mode (opt-in registered profile OR inline/past user details)
    effective_profile = extract_profile_hints(message, active_registered)
    eligible_ranked = discover_schemes(all_schemes, effective_profile, include_not_eligible=False)
    if not eligible_ranked:
        eligible_ranked = discover_schemes(all_schemes, effective_profile, include_not_eligible=True)

    for item in eligible_ranked:
        bonus = explicit_hits.get(item["slug"], 0) * 35
        if item["short_name"].lower() in lower:
            bonus += 45
        if item["slug"] in past_slugs:
            bonus += 35
        status_bonus = 20 if item["eligibility_assessment"]["status"] == "likely_eligible" else 0
        item["_chat_rank"] = item["eligibility_assessment"]["score"] + bonus + status_bonus
        item["search_context"] = "my_profile"
        item["general_info_only"] = False

    eligible_ranked.sort(
        key=lambda x: (
            -x["_chat_rank"],
            1 if x["is_sample"] else 0,
        )
    )
    selected = [s for s in eligible_ranked if s["_chat_rank"] >= 55][:top_k]
    if not selected:
        selected = eligible_ranked[:top_k]
    for s in selected:
        s.pop("_chat_rank", None)

    context_meta = {
        "mode": "my_profile",
        "requested_group": None,
        "group_label": None,
        "has_registered_profile": _has_meaningful_profile(registered_profile),
        "profile_used": bool(should_use_registered and has_active_profile) or bool(past_profile),
        "personal_profile_not_eligible": False,
        "general_info_only": False,
        "context_notice": None,
    }
    return selected, context_meta


def retrieve_relevant_schemes(
    all_schemes: List[Dict[str, Any]],
    message: str,
    profile: Dict[str, Any],
    top_k: int = 3,
) -> List[Dict[str, Any]]:
    """Backwards-compatible helper returning only the matched scheme list."""
    selected, _ = retrieve_schemes_with_context(all_schemes, message, profile, top_k=top_k)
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
                "target_gender": s.get("eligibility_rules", {}).get("gender", "any"),
                "verification_status": s["verification_status"],
                "verification_note": s["verification_note"],
                "official_url": s["official_url"],
                "summary": s["summary"],
                "benefits": s["benefits"],
                "eligibility_rules": s["eligibility_rules"].get("criteria_list", []),
                "exclusions": s["eligibility_rules"].get("exclusions", []),
                "documents": s["documents"],
                "application_steps": s["application_steps"],
                "search_context": s.get("search_context", "my_profile"),
                "general_info_only": s.get("general_info_only", False),
                "personal_profile_assessment": s.get("eligibility_assessment"),
            }
        )
    return json.dumps(compact, ensure_ascii=False, indent=2)


def _build_system_prompt(
    language: str,
    profile: Dict[str, Any],
    schemes_context: str,
    search_context_meta: Optional[Dict[str, Any]] = None,
    past_sessions: Optional[List[Dict[str, Any]]] = None,
) -> str:
    lang_label = LANGUAGE_LABELS.get(language, "English")
    ctx_meta = search_context_meta or {"mode": "general_search"}
    if ctx_meta.get("mode") == "general_group_search":
        context_instructions = (
            f"\nSEARCH MODE: GENERAL SCHEME SEARCH (Requested Group: {ctx_meta.get('requested_group')}).\n"
            "CRITICAL CONTEXT RULES:\n"
            "- Present the schemes in SCHEME_CONTEXT strictly for the requested group.\n"
            "- NEVER classify a scheme with target_gender == 'any' as women-only.\n"
            "- Do NOT claim the user is personally eligible unless profile_used is true and personal_profile_assessment shows eligibility.\n"
            "- If general_info_only is true or status == 'not_eligible', explicitly state that these results are GENERAL INFORMATION ONLY.\n"
        )
    elif ctx_meta.get("mode") == "general_search":
        context_instructions = (
            "\nSEARCH MODE: GENERAL SCHEME INFORMATION (Registered profile NOT applied).\n"
            "- Provide accurate general information about the scheme(s) in SCHEME_CONTEXT.\n"
            "- Do NOT assume or inject registered profile attributes (age, gender, occupation, state) into the answer.\n"
        )
    else:
        context_instructions = (
            "\nSEARCH MODE: MY PROFILE ELIGIBILITY MODE (Personalized).\n"
            "- Evaluate eligibility against USER PROFILE CONTEXT and personal_profile_assessment.\n"
            "- Clearly distinguish likely_eligible, needs_verification, and not_eligible.\n"
        )

    past_block = ""
    if past_sessions:
        past_block = f"\nRELEVANT PAST CONVERSATION CONTEXT:\n{json.dumps(past_sessions, ensure_ascii=False, indent=2)}\n"

    return (
        "You are Scheme Saathi AI, a helpful, trustworthy Indian government services voice assistant.\n"
        f"CRITICAL LANGUAGE REQUIREMENT: You MUST respond completely in {lang_label}.\n"
        "STRICT FACTUAL GROUNDING RULES:\n"
        "1. Rely ONLY on the verified/sample scheme records provided in SCHEME_CONTEXT below (and RELEVANT PAST CONVERSATION CONTEXT if provided).\n"
        "2. NEVER fabricate eligibility criteria, rupee benefit amounts, deadlines, URLs, or past discussions.\n"
        "3. If a scheme has verification_status == 'sample_demo', explicitly label it as SAMPLE DEMO data.\n"
        "4. Always share the official government URL from SCHEME_CONTEXT when recommending a scheme.\n"
        "5. Keep responses clear, warm, structured, and easy to listen to via text-to-speech (avoid complex tables).\n"
        "6. If user details (age, occupation, state, income) are missing for final verification, tell them what to verify on the official portal.\n"
        f"{context_instructions}{past_block}\n"
        f"USER PROFILE CONTEXT (only populated when personalized mode is active): {json.dumps(profile, ensure_ascii=False)}\n\n"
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
    search_context_meta: Optional[Dict[str, Any]] = None,
    past_sessions: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """Deterministic, strictly grounded response when no external LLM API key is configured."""
    tpl = MULTILINGUAL_TEMPLATES.get(language, MULTILINGUAL_TEMPLATES["en"])
    ctx_meta = search_context_meta or {}

    if ctx_meta.get("requested_group") == "pwd" and not schemes:
        return tpl["pwd_no_schemes"]

    if not schemes:
        return tpl["no_match"]

    intent = _detect_intent(message)
    lines: List[str] = []

    if past_sessions:
        lines.append(tpl["past_intro"])
    if ctx_meta.get("mode") == "general_group_search" and ctx_meta.get("group_label"):
        lines.append(tpl["general_intro"].format(group_label=ctx_meta["group_label"]))
        if ctx_meta.get("context_notice"):
            lines.append(ctx_meta["context_notice"])
        lines.append("")
    else:
        lines.extend([tpl["intro"], ""])

    has_sample = any(s["is_sample"] for s in schemes)

    for idx, scheme in enumerate(schemes[:2], start=1):
        name = scheme.get("localized_name") or scheme["name"]
        summary = scheme.get("localized_summary") or scheme["summary"]
        sample_tag = " [SAMPLE DEMO]" if scheme["is_sample"] else ""
        lines.append(f"{idx}. {name}{sample_tag}")
        lines.append(f"   {summary}")

        assess = scheme.get("eligibility_assessment") or {}
        if ctx_meta.get("profile_used"):
            if assess.get("status") == "not_eligible":
                lines.append(f"   • {tpl['personal_status_label']}: {tpl['not_eligible_short']}")
            elif assess.get("status") == "likely_eligible":
                lines.append(f"   • {tpl['personal_status_label']}: {tpl['likely_eligible_short']}")
            else:
                lines.append(f"   • {tpl['personal_status_label']}: {tpl['needs_verify_short']}")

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
    use_profile: bool = False,
    past_sessions: Optional[List[Dict[str, Any]]] = None,
    past_referenced: bool = False,
) -> Tuple[str, List[Dict[str, Any]], str, Optional[str], Dict[str, Any]]:
    """Generate a grounded multilingual reply using configured LLM or local fallback.

    Returns: (reply_text, matched_schemes, mode, warning_message, search_context_meta)
    """
    tpl = MULTILINGUAL_TEMPLATES.get(language, MULTILINGUAL_TEMPLATES["en"])
    registered_profile = dict(user_profile or {})

    # Rule 7 (Part 2): If user referred to a past conversation that cannot be found, ask clearly instead of inventing
    if past_referenced and not past_sessions:
        empty_meta = {
            "mode": "general_search",
            "requested_group": None,
            "group_label": None,
            "has_registered_profile": _has_meaningful_profile(registered_profile),
            "profile_used": False,
            "personal_profile_not_eligible": False,
            "general_info_only": True,
            "context_notice": None,
            "past_context_used": {"referenced": True, "found": False, "source_session_ids": []},
        }
        return tpl["past_not_found"], [], "grounded_local", None, empty_meta

    # If user explicitly asks to check their registered profile, ensure one exists (or details in message/past)
    explicit_profile_req = detect_explicit_profile_request(message)
    if explicit_profile_req and not _has_meaningful_profile(registered_profile):
        inline_only = {k: v for k, v in extract_profile_hints(message, {}).items() if k != "requirement"}
        past_only = _extract_profile_from_past_sessions(past_sessions)
        if not _has_meaningful_profile(inline_only) and not _has_meaningful_profile(past_only):
            no_prof_meta = {
                "mode": "my_profile",
                "requested_group": None,
                "group_label": None,
                "has_registered_profile": False,
                "profile_used": False,
                "personal_profile_not_eligible": False,
                "general_info_only": False,
                "context_notice": tpl["no_registered_profile"],
                "past_context_used": {
                    "referenced": past_referenced,
                    "found": bool(past_sessions),
                    "source_session_ids": [p["session_id"] for p in (past_sessions or [])],
                },
            }
            return tpl["no_registered_profile"], [], "grounded_local", None, no_prof_meta

    matched_schemes, search_context_meta = retrieve_schemes_with_context(
        all_schemes,
        message,
        registered_profile,
        language=language,
        top_k=3,
        use_profile=use_profile,
        past_sessions=past_sessions,
    )
    search_context_meta["past_context_used"] = {
        "referenced": past_referenced,
        "found": bool(past_sessions),
        "source_session_ids": [p["session_id"] for p in (past_sessions or [])],
    }

    # Never invent schemes when database has no records for an explicit group
    if search_context_meta.get("requested_group") == "pwd" and not matched_schemes:
        reply = _build_local_grounded_reply(language, message, matched_schemes, search_context_meta, past_sessions)
        return reply, matched_schemes, "grounded_local", None, search_context_meta

    if search_context_meta.get("profile_used"):
        prompt_profile = registered_profile
    elif search_context_meta["mode"] == "my_profile":
        prompt_profile = extract_profile_hints(message, _extract_profile_from_past_sessions(past_sessions))
    else:
        prompt_profile = {}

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
        system_prompt = _build_system_prompt(
            language, prompt_profile, schemes_context, search_context_meta, past_sessions=past_sessions
        )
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
            return reply, matched_schemes, f"llm:{provider}:{model}", None, search_context_meta
        except Exception as exc:
            reply = _build_local_grounded_reply(language, message, matched_schemes, search_context_meta, past_sessions)
            safe_err = _sanitize_error_message(exc, api_key)
            warning = (
                f"Configured LLM provider ({provider}) was unavailable ({safe_err}); "
                "responded using Grounded Local Mode from verified SQLite records."
            )
            return reply, matched_schemes, "grounded_local_fallback", warning, search_context_meta

    reply = _build_local_grounded_reply(language, message, matched_schemes, search_context_meta, past_sessions)
    return reply, matched_schemes, "grounded_local", None, search_context_meta
