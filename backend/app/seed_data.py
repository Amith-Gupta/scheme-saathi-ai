"""Curated dataset of Indian government schemes with official links and clear sample labeling."""

from .scheme_translations import SCHEME_DETAIL_TRANSLATIONS

SUPPORTED_LANGUAGES = [
    {
        "code": "en",
        "name": "English",
        "native_name": "English",
        "speech_lang": "en-IN",
    },
    {
        "code": "hi",
        "name": "Hindi",
        "native_name": "हिन्दी",
        "speech_lang": "hi-IN",
    },
    {
        "code": "te",
        "name": "Telugu",
        "native_name": "తెలుగు",
        "speech_lang": "te-IN",
    },
    {
        "code": "ta",
        "name": "Tamil",
        "native_name": "தமிழ்",
        "speech_lang": "ta-IN",
    },
    {
        "code": "kn",
        "name": "Kannada",
        "native_name": "ಕನ್ನಡ",
        "speech_lang": "kn-IN",
    },
    {
        "code": "ml",
        "name": "Malayalam",
        "native_name": "മലയാളം",
        "speech_lang": "ml-IN",
    },
]

SCHEMES_SEED_DATA = [
    {
        "slug": "pm-kisan",
        "name": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        "short_name": "PM-KISAN",
        "ministry": "Ministry of Agriculture & Farmers Welfare",
        "category": "Agriculture",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against official portal pmkisan.gov.in. Always confirm final land record eligibility and e-KYC on the official portal.",
        "official_url": "https://pmkisan.gov.in",
        "summary": "Direct income support of ₹6,000 per year in three equal installments of ₹2,000 to eligible landholding farmer families across India.",
        "benefits": [
            "₹6,000 per year financial assistance paid directly via Direct Benefit Transfer (DBT).",
            "Disbursed in three equal 4-monthly installments of ₹2,000 each into Aadhaar-seeded bank accounts.",
            "Covers both rural and urban landholding farmer families who meet state land-record criteria.",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": None,
            "occupations": ["farmer", "agriculture", "landholding farmer"],
            "gender": "any",
            "rural_urban": "both",
            "max_annual_income_inr": None,
            "requires_land_holding": True,
            "criteria_list": [
                "Applicant family (husband, wife, and minor children) must own cultivable land as per state/UT land records.",
                "Mandatory Aadhaar e-KYC and Aadhaar-seeded bank account enabled for DBT.",
            ],
            "exclusions": [
                "Institutional landholders.",
                "Serving or retired officers/employees of Central/State ministries, departments, or PSUs (excluding Multi-Tasking Staff / Group D).",
                "Income tax payers in the last assessment year.",
                "Registered professionals (doctors, engineers, lawyers, CAs, architects) and pensioners receiving ₹10,000+ monthly pension (excluding MTS).",
            ],
        },
        "documents": [
            "Aadhaar Card (mandatory for authentication and e-KYC)",
            "Proof of cultivable land ownership (Khatauni / Khasra / Land Title Deed)",
            "Bank Account Passbook (Aadhaar-linked and DBT-enabled)",
            "Identity/Address proof (Voter ID, Ration Card, or Driving License)",
            "Active mobile number linked with Aadhaar for OTP verification",
        ],
        "application_steps": [
            "Visit the official portal pmkisan.gov.in and open the 'Farmers Corner' section.",
            "Click 'New Farmer Registration' and choose Rural or Urban Farmer Registration.",
            "Enter your Aadhaar number, mobile number, state, and verify via Aadhaar OTP.",
            "Fill in personal, bank, and landholding details (survey/khata number) and upload supporting land documents.",
            "Submit the form for verification by State/District nodal officers and complete e-KYC.",
        ],
        "translations": {
            "hi": {
                "name": "प्रधानमंत्री किसान सम्मान निधि (PM-KISAN)",
                "summary": "पात्र भूमिधारक किसान परिवारों को तीन समान किस्तों (₹2,000 प्रत्येक) में प्रति वर्ष ₹6,000 की सीधी आय सहायता।",
            },
            "te": {
                "name": "ప్రధానమంత్రి కిసాన్ సమ్మాన్ నిధి (PM-KISAN)",
                "summary": "అర్హులైన భూమి కలిగిన రైతు కుటుంబాలకు సంవత్సరానికి ₹6,000 ఆర్థిక సహాయం (మూడు విడతల్లో ₹2,000 చొప్పున) నేరుగా బ్యాంకు ఖాతాలోకి జమ అవుతుంది.",
            },
            "ta": {
                "name": "பிரதமர் கிசான் சம்மான் நிதி (PM-KISAN)",
                "summary": "தகுதியுள்ள நிலம் வைத்திருக்கும் விவசாய குடும்பங்களுக்கு ஆண்டுக்கு ₹6,000 நேரடி நிதி உதவி (3 தவணைகளில் தலா ₹2,000).",
            },
            "kn": {
                "name": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (PM-KISAN)",
                "summary": "ಅರ್ಹ ಭೂಮಾಲೀಕ ರೈತ ಕುಟುಂಬಗಳಿಗೆ ವರ್ಷಕ್ಕೆ ₹6,000 ನೇರ ಆರ್ಥಿಕ ನೆರವು (ಮೂರು ಕಂತುಗಳಲ್ಲಿ ತಲಾ ₹2,000).",
            },
            "ml": {
                "name": "പ്രധാനമന്ത്രി കിസാൻ സമ്മാൻ നിധി (PM-KISAN)",
                "summary": "അർഹരായ കൃഷിഭൂമിയുള്ള കർഷക കുടുംബങ്ങൾക്ക് വർഷം ₹6,000 നേരിട്ടുള്ള ധനസഹായം (മൂന്ന് ഗഡുക്കളായി ₹2,000 വീതം).",
            },
        },
    },
    {
        "slug": "ayushman-bharat-pmjay",
        "name": "Ayushman Bharat – Pradhan Mantri Jan Arogya Yojana (AB PM-JAY)",
        "short_name": "AB PM-JAY",
        "ministry": "Ministry of Health & Family Welfare (National Health Authority)",
        "category": "Healthcare",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against official portals pmjay.gov.in and beneficiary.nha.gov.in. Eligibility depends on SECC/state database records or age 70+ senior citizen expansion.",
        "official_url": "https://pmjay.gov.in",
        "summary": "Cashless health insurance cover of up to ₹5 lakh per family per year for secondary and tertiary hospitalization at empanelled public and private hospitals.",
        "benefits": [
            "Health coverage of ₹5,00,000 per family per year for secondary and tertiary care hospitalization.",
            "Cashless and paperless treatment at empanelled government and private hospitals across India.",
            "All senior citizens aged 70 years and above are eligible for ₹5 lakh coverage irrespective of socio-economic status or income.",
        ],
        "eligibility_rules": {
            "min_age": None,
            "max_age": None,
            "occupations": ["all", "daily wage", "laborer", "artisan", "vendor", "domestic worker", "farmer", "senior citizen"],
            "gender": "any",
            "rural_urban": "both",
            "max_annual_income_inr": None,
            "criteria_list": [
                "Rural families meeting SECC deprivation criteria (e.g., kutcha one-room house, no adult 16–59, SC/ST households, landless manual casual laborers).",
                "Urban households belonging to 11 defined occupational categories (street vendors, construction workers, domestic workers, transport workers, artisans, etc.).",
                "Senior citizens aged 70 years and above are eligible regardless of income.",
            ],
            "exclusions": [
                "Families not listed in eligible SECC/State beneficiary databases (unless covered under the 70+ senior citizen expansion or state extension).",
            ],
        },
        "documents": [
            "Aadhaar Card (mandatory for e-KYC authentication)",
            "Ration Card or Government Family ID (to verify family linkage)",
            "Identity Proof (Voter ID, PAN Card, or Driving License)",
            "Mobile number linked with Aadhaar for OTP verification",
            "Age proof (Aadhaar) for senior citizens aged 70+",
        ],
        "application_steps": [
            "Visit the official beneficiary portal beneficiary.nha.gov.in (or pmjay.gov.in).",
            "Log in with your mobile number and verify using the OTP.",
            "Select State, District, and search by Aadhaar number, Name, Family ID, or Ration Card.",
            "If eligible, complete Aadhaar OTP or biometric e-KYC to generate and download your Ayushman Card.",
            "Alternatively, visit a Common Service Centre (CSC) or Ayushman Mitra desk at an empanelled hospital.",
        ],
        "translations": {
            "hi": {
                "name": "आयुष्मान भारत – प्रधानमंत्री जन आरोग्य योजना (PM-JAY)",
                "summary": "पात्र परिवारों और 70+ वरिष्ठ नागरिकों को प्रति वर्ष ₹5 लाख तक का कैशलेस अस्पताल उपचार कवरेज।",
            },
            "te": {
                "name": "ఆయుష్మాన్ భారత్ – ప్రధానమంత్రి జన ఆరోగ్య యోజన (PM-JAY)",
                "summary": "అర్హులైన కుటుంబాలు మరియు 70 ఏళ్లు పైబడిన సీనియర్ సిటిజన్లకు సంవత్సరానికి ₹5 లక్షల వరకు నగదు రహిత ఆసుపత్రి వైద్య బీమా.",
            },
            "ta": {
                "name": "ஆயுஷ்மான் பாரத் – பிரதமர் ஜன் ஆரோக்ய யோஜனா (PM-JAY)",
                "summary": "தகுதியுள்ள குடும்பங்கள் மற்றும் 70+ மூத்த குடிமக்களுக்கு ஆண்டுக்கு ₹5 லட்சம் வரை பணமில்லா மருத்துவக் காப்பீடு.",
            },
            "kn": {
                "name": "ಆಯುಷ್ಮಾನ್ ಭಾರತ್ – ಪ್ರಧಾನ ಮಂತ್ರಿ ಜನ ಆರೋಗ್ಯ ಯೋಜನೆ (PM-JAY)",
                "summary": "ಅರ್ಹ ಕುಟುಂಬಗಳು ಮತ್ತು 70+ ಹಿರಿಯ ನಾಗರಿಕರಿಗೆ ವರ್ಷಕ್ಕೆ ₹5 ಲಕ್ಷದವರೆಗೆ ನಗದು ರಹಿತ ಆಸ್ಪತ್ರೆ ಚಿಕಿತ್ಸಾ ವಿಮೆ.",
            },
            "ml": {
                "name": "ആയുഷ്മാൻ ഭാരത് – പ്രധാനമന്ത്രി ജൻ ആരോഗ്യ യോജന (PM-JAY)",
                "summary": "അർഹരായ കുടുംബങ്ങൾക്കും 70+ മുതിർന്ന പൗരന്മാർക്കും വർഷം ₹5 ലക്ഷം വരെ പണരഹിത ആശുപത്രി ചികിത്സാ പരിരക്ഷ.",
            },
        },
    },
    {
        "slug": "pm-vishwakarma",
        "name": "PM Vishwakarma Yojana",
        "short_name": "PM Vishwakarma",
        "ministry": "Ministry of Micro, Small & Medium Enterprises (MSME)",
        "category": "Artisans & Skills",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against official portal pmvishwakarma.gov.in and myscheme.gov.in.",
        "official_url": "https://pmvishwakarma.gov.in",
        "summary": "End-to-end support for traditional artisans and craftspeople across 18 trades including recognition ID, ₹500/day training stipend, ₹15,000 toolkit grant, and collateral-free loans at 5% interest.",
        "benefits": [
            "PM Vishwakarma Digital Certificate and Artisan ID Card.",
            "Skill upgradation training (5–7 days basic, optional 15 days advanced) with ₹500 per day stipend.",
            "Toolkit incentive grant up to ₹15,000 via e-RUPI voucher.",
            "Collateral-free enterprise loan up to ₹3 lakh (₹1 lakh Tranche 1 + ₹2 lakh Tranche 2) at a concessional 5% fixed interest rate.",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": None,
            "occupations": [
                "artisan",
                "craftsperson",
                "carpenter",
                "blacksmith",
                "goldsmith",
                "potter",
                "tailor",
                "mason",
                "barber",
                "cobbler",
                "washerman",
                "sculptor",
                "weaver",
            ],
            "gender": "any",
            "rural_urban": "both",
            "max_annual_income_inr": None,
            "criteria_list": [
                "Must be an unorganized-sector self-employed artisan or craftsperson aged 18+ working in one of the 18 traditional trades (carpenter, blacksmith, potter, mason, tailor, barber, cobbler, goldsmith, etc.).",
                "Limited to one member per family (husband, wife, and unmarried children).",
                "Should not have availed similar credit-linked schemes (PMEGP, PM SVANidhi, MUDRA) in the past 5 years unless fully repaid.",
            ],
            "exclusions": [
                "Persons in government service and their immediate family members.",
            ],
        },
        "documents": [
            "Aadhaar Card (linked with active mobile number)",
            "Bank Account Passbook / Account details for stipend and loan",
            "Ration Card (to verify family composition; self-declaration if unavailable)",
            "Self-declaration of engagement in one of the 18 eligible trades",
        ],
        "application_steps": [
            "Visit the official portal pmvishwakarma.gov.in or go to your nearest Common Service Centre (CSC).",
            "Authenticate using Aadhaar biometric or OTP verification.",
            "Select your traditional trade, enter bank and family details, and submit registration.",
            "Verification occurs at Gram Panchayat / ULB, District Implementation Committee, and Screening Committee levels.",
            "After approval, receive your Vishwakarma ID, attend skill training, claim the ₹15,000 toolkit voucher, and apply for credit.",
        ],
        "translations": {
            "hi": {
                "name": "पीएम विश्वकर्मा योजना",
                "summary": "18 पारंपरिक व्यवसायों के कारीगरों को ₹500/दिन प्रशिक्षण स्टाइपेंड, ₹15,000 टूलकिट अनुदान और 5% ब्याज पर ₹3 लाख तक का ऋण।",
            },
            "te": {
                "name": "పీఎం విశ్వకర్మ యోజన",
                "summary": "18 సంప్రదాయ వృత్తి కళాకారులకు రోజుకు ₹500 శిక్షణ భత్యం, ₹15,000 టూల్‌కిట్ గ్రాంట్ మరియు 5% వడ్డీతో ₹3 లక్షల వరకు పూచీకత్తు లేని రుణం.",
            },
            "ta": {
                "name": "பிரதமர் விஸ்வகர்மா திட்டம்",
                "summary": "18 பாரம்பரிய கைவினைஞர்களுக்கு நாள் ஒன்றுக்கு ₹500 பயிற்சி உதவித்தொகை, ₹15,000 கருவித்தொகுப்பு மானியம் மற்றும் 5% வட்டியில் ₹3 லட்சம் வரை கடன்.",
            },
            "kn": {
                "name": "ಪಿಎಂ ವಿಶ್ವಕರ್ಮ ಯೋಜನೆ",
                "summary": "18 ಸಾಂಪ್ರದಾಯಿಕ ಕುಶಲಕರ್ಮಿಗಳಿಗೆ ದಿನಕ್ಕೆ ₹500 ತರಬೇತಿ ಭತ್ಯೆ, ₹15,000 ಟೂಲ್‌ಕಿಟ್ ಅನುದಾನ ಮತ್ತು 5% ಬಡ್ಡಿಯಲ್ಲಿ ₹3 ಲಕ್ಷದವರೆಗೆ ಸಾಲ.",
            },
            "ml": {
                "name": "പി.എം. വിശ്വകർമ്മ യോജന",
                "summary": "18 പരമ്പരാഗത കൈത്തൊഴിലാളികൾക്ക് പ്രതിദിനം ₹500 പരിശീലന സ്റ്റൈപ്പൻഡ്, ₹15,000 ടൂൾകിറ്റ് ഗ്രാന്റ്, 5% പലിശയിൽ ₹3 ലക്ഷം വരെ വായ്പ.",
            },
        },
    },
    {
        "slug": "pm-mudra-yojana",
        "name": "Pradhan Mantri MUDRA Yojana (PMMY)",
        "short_name": "PM MUDRA",
        "ministry": "Ministry of Finance",
        "category": "Business & Loans",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against mudra.org.in, jansamarth.in, and myscheme.gov.in. Final loan sanction depends on bank/lender underwriting.",
        "official_url": "https://www.mudra.org.in",
        "summary": "Collateral-free micro-enterprise loans up to ₹10 lakh (and up to ₹20 lakh under Tarun Plus for repeat borrowers) for non-farm manufacturing, trading, services, and allied agriculture businesses.",
        "benefits": [
            "Shishu: Loans up to ₹50,000 for startups and early-stage micro-units.",
            "Kishore: Loans from ₹50,001 to ₹5,00,000 for growing businesses.",
            "Tarun: Loans from ₹5,00,001 to ₹10,00,000 (plus Tarun Plus up to ₹20 lakh for borrowers who repaid an earlier Tarun loan).",
            "Collateral-free credit with zero security/third-party guarantee required.",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": None,
            "occupations": ["entrepreneur", "business", "shopkeeper", "self-employed", "vendor", "dairy", "artisan", "service provider"],
            "gender": "any",
            "rural_urban": "both",
            "max_annual_income_inr": None,
            "criteria_list": [
                "Non-corporate, non-farm small/micro enterprises in manufacturing, trading, services, or allied agriculture (dairy, poultry, etc.).",
                "Applicant must not be a bank/financial institution defaulter and must have a viable business plan.",
            ],
            "exclusions": [
                "Direct crop cultivation loans (covered under agricultural credit/KCC rather than MUDRA).",
                "Existing loan defaulters.",
            ],
        },
        "documents": [
            "Aadhaar Card and PAN Card",
            "Address proof (Voter ID, Electricity/Water bill, or Aadhaar)",
            "Udyam Registration Certificate (URC) or business registration/license (if applicable)",
            "Bank statements (6–12 months for Kishore/Tarun) and business plan/quotation for equipment",
            "Passport-size photographs and SC/ST/OBC certificate if applicable",
        ],
        "application_steps": [
            "Check eligibility and apply online via the national credit portal jansamarth.in or approach any public/private bank, RRB, or MFI.",
            "Select the appropriate loan category (Shishu, Kishore, or Tarun) based on business stage.",
            "Submit KYC documents, Udyam details, and business plan to the chosen lender.",
            "Complete bank verification to receive collateral-free loan disbursement.",
        ],
        "translations": {
            "hi": {
                "name": "प्रधानमंत्री मुद्रा योजना (PMMY)",
                "summary": "लघु एवं सूक्ष्म व्यवसायों के लिए शिशु (₹50,000), किशोर (₹5 लाख) और तरुण (₹10 लाख तक) श्रेणी में बिना गारंटी के व्यवसाय ऋण।",
            },
            "te": {
                "name": "ప్రధానమంత్రి ముద్రా యోజన (PMMY)",
                "summary": "చిన్న వ్యాపారాలు, దుకాణదారులు మరియు స్వయం ఉపాధి కోసం పూచీకత్తు లేకుండా శిశు (₹50,000), కిషోర్ (₹5 లక్షలు), తరుణ్ (₹10 లక్షల వరకు) వ్యాపార రుణాలు.",
            },
            "ta": {
                "name": "பிரதமர் முத்ரா யோஜனா (PMMY)",
                "summary": "சிறு வணிகங்களுக்கு பிணையற்ற கடன்: சிசு (₹50,000), கிஷோர் (₹5 லட்சம்), தருண் (₹10 லட்சம் வரை).",
            },
            "kn": {
                "name": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಮುದ್ರಾ ಯೋಜನೆ (PMMY)",
                "summary": "ಸಣ್ಣ ಉದ್ಯಮಗಳಿಗೆ ಭದ್ರತೆ ರಹಿತ ಸಾಲ: ಶಿಶು (₹50,000), ಕಿಶೋರ್ (₹5 ಲಕ್ಷ), ತರುಣ್ (₹10 ಲಕ್ಷದವರೆಗೆ).",
            },
            "ml": {
                "name": "പ്രധാനമന്ത്രി മുദ്ര യോജന (PMMY)",
                "summary": "ചെറുകിട സംരംഭങ്ങൾക്ക് ഈടില്ലാത്ത വായ്പ: ശിശു (₹50,000), കിഷോർ (₹5 ലക്ഷം), തരുൺ (₹10 ലക്ഷം വരെ).",
            },
        },
    },
    {
        "slug": "pm-ujjwala-yojana",
        "name": "Pradhan Mantri Ujjwala Yojana (PMUY)",
        "short_name": "PM Ujjwala",
        "ministry": "Ministry of Petroleum & Natural Gas",
        "category": "Energy & Welfare",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against official portal pmuy.gov.in.",
        "official_url": "https://www.pmuy.gov.in",
        "summary": "Deposit-free LPG cooking gas connection along with free first refill and double-burner hot plate for adult women from poor and deprived households.",
        "benefits": [
            "Deposit-free LPG connection (covers cylinder security deposit, pressure regulator, Suraksha hose, and DGCC book).",
            "Free double-burner gas stove (hot plate) and free first LPG refill.",
            "Simplified migrant self-declaration option under Ujjwala 2.0 without requiring local address proof.",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": None,
            "occupations": ["all", "homemaker", "laborer", "farmer", "domestic worker", "migrant worker"],
            "gender": "female",
            "rural_urban": "both",
            "max_annual_income_inr": None,
            "criteria_list": [
                "Applicant must be an adult woman aged 18 years or above.",
                "No existing LPG connection from any Oil Marketing Company in the same household.",
                "Belongs to an eligible deprived household (SC/ST, PMAY-G, AAY, MBC, Tea Tribes, Forest Dwellers, SECC, or submitting poor household declaration).",
            ],
            "exclusions": [
                "Male applicants.",
                "Households that already hold an active LPG connection.",
            ],
        },
        "documents": [
            "Aadhaar Card of the adult woman applicant (mandatory)",
            "Ration Card or State Government document certifying family composition (plus Aadhaar numbers of adult family members)",
            "Bank Account Passbook / IFSC details for subsidy transfers",
            "Address proof (or Ujjwala 2.0 Annexure-I self-declaration for migrant families)",
            "Filled PMUY KYC application form",
        ],
        "application_steps": [
            "Visit pmuy.gov.in and click 'Apply for New PMUY Connection' (or apply via UMANG app / nearest LPG distributor).",
            "Choose your preferred Oil Marketing Company (Indane, HP Gas, or Bharat Gas).",
            "Submit KYC form, Aadhaar, Ration Card/family declaration, and bank details.",
            "After distributor verification and deduplication check, collect your deposit-free LPG connection and stove.",
        ],
        "translations": {
            "hi": {
                "name": "प्रधानमंत्री उज्ज्वला योजना (PMUY)",
                "summary": "गरीब परिवारों की 18+ वयस्क महिलाओं को बिना सिक्योरिटी डिपॉजिट के मुफ्त एलपीजी गैस कनेक्शन, पहला रिफिल और गैस चूल्हा।",
            },
            "te": {
                "name": "ప్రధానమంత్రి ఉజ్వల యోజన (PMUY)",
                "summary": "అర్హులైన పేద కుటుంబాలలోని 18 ఏళ్లు పైబడిన మహిళలకు డిపాజిట్ లేకుండా ఉచిత LPG గ్యాస్ కనెక్షన్, మొదటి సిలిండర్ మరియు స్టవ్.",
            },
            "ta": {
                "name": "பிரதமர் உஜ்வாலா யோஜனா (PMUY)",
                "summary": "ஏழை குடும்பங்களைச் சேர்ந்த 18+ வயது பெண்களுக்கு வைப்புத்தொகை இல்லாத இலவச எரிவாயு இணைப்பு, முதல் சிலிண்டர் மற்றும் அடுப்பு.",
            },
            "kn": {
                "name": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಉಜ್ವಲ ಯೋಜನೆ (PMUY)",
                "summary": "ಬಡ ಕುಟುಂಬಗಳ 18+ ವಯಸ್ಸಿನ ಮಹಿಳೆಯರಿಗೆ ಠೇವಣಿ ರಹಿತ ಉಚಿತ ಎಲ್‌ಪಿಜಿ ಗ್ಯಾಸ್ ಸಂಪರ್ಕ, ಮೊದಲ ಸಿಲಿಂಡರ್ ಮತ್ತು ಸ್ಟವ್.",
            },
            "ml": {
                "name": "പ്രധാനമന്ത്രി ഉജ്ജ്വല യോജന (PMUY)",
                "summary": "ദരിദ്ര കുടുംബങ്ങളിലെ 18 വയസ്സിന് മുകളിലുള്ള സ്ത്രീകൾക്ക് ഡെപ്പോസിറ്റ് ഇല്ലാതെ സൗജന്യ എൽ.പി.ജി കണക്ഷനും ആദ്യ സിലിണ്ടറും സ്റ്റൗവും.",
            },
        },
    },
    {
        "slug": "atal-pension-yojana",
        "name": "Atal Pension Yojana (APY)",
        "short_name": "Atal Pension (APY)",
        "ministry": "Ministry of Finance (PFRDA)",
        "category": "Pension & Social Security",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against financialservices.gov.in and myscheme.gov.in.",
        "official_url": "https://www.npscra.nsdl.co.in/scheme-details.php",
        "summary": "Government-guaranteed monthly pension scheme of ₹1,000 to ₹5,000 starting at age 60 for citizens aged 18–40 with a savings bank or post office account.",
        "benefits": [
            "Guaranteed minimum monthly pension of ₹1,000, ₹2,000, ₹3,000, ₹4,000, or ₹5,000 from age 60 onwards.",
            "Spouse receives the same pension after the subscriber's lifetime; nominee receives accumulated corpus after both pass away.",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": 40,
            "occupations": ["all", "worker", "farmer", "vendor", "artisan", "self-employed", "student", "private employee"],
            "gender": "any",
            "rural_urban": "both",
            "max_annual_income_inr": None,
            "criteria_list": [
                "Indian citizen aged between 18 and 40 years.",
                "Must hold a savings bank account or post office savings account linked with Aadhaar and mobile number.",
                "Note: Income tax payers are not eligible to join APY (as per updated PFRDA rules).",
            ],
            "exclusions": [
                "Individuals younger than 18 or older than 40 years.",
                "Income tax payers (per applicable PFRDA notification).",
            ],
        },
        "documents": [
            "Aadhaar Card (for KYC and mobile linkage)",
            "Active Savings Bank Account or Post Office Savings Account details",
            "Active mobile number for SMS alerts",
            "Nominee details (name, relationship)",
        ],
        "application_steps": [
            "Visit the bank branch or post office where you hold a savings account (or use net banking / mobile banking).",
            "Fill out the Atal Pension Yojana registration form and choose your target monthly pension (₹1,000–₹5,000).",
            "Authorize auto-debit of monthly/quarterly/half-yearly contributions until age 60.",
            "Receive your PRAN (Permanent Retirement Account Number) confirmation via SMS.",
        ],
        "translations": {
            "hi": {
                "name": "अटल पेंशन योजना (APY)",
                "summary": "18 से 40 वर्ष के नागरिकों के लिए 60 वर्ष की आयु के बाद ₹1,000 से ₹5,000 प्रति माह की गारंटीकृत पेंशन योजना।",
            },
            "te": {
                "name": "అటల్ పెన్షన్ యోజన (APY)",
                "summary": "18 నుండి 40 సంవత్సరాల వయసు గల పౌరులకు 60 ఏళ్ల తర్వాత నెలకు ₹1,000 నుండి ₹5,000 వరకు హామీతో కూడిన పెన్షన్.",
            },
            "ta": {
                "name": "அடல் பென்ஷன் யோஜனா (APY)",
                "summary": "18 முதல் 40 வயதுடைய குடிமக்களுக்கு 60 வயதுக்குப் பிறகு மாதம் ₹1,000 முதல் ₹5,000 வரை உத்தரவாத ஓய்வூதியம்.",
            },
            "kn": {
                "name": "ಅಟಲ್ ಪಿಂಚಣಿ ಯೋಜನೆ (APY)",
                "summary": "18 ರಿಂದ 40 ವರ್ಷದ ನಾಗರಿಕರಿಗೆ 60 ವರ್ಷದ ನಂತರ ತಿಂಗಳಿಗೆ ₹1,000 ರಿಂದ ₹5,000 ವರೆಗೆ ಖಚಿತ ಪಿಂಚಣಿ.",
            },
            "ml": {
                "name": "അടൽ പെൻഷൻ യോജന (APY)",
                "summary": "18 മുതൽ 40 വയസ്സുവരെയുള്ള പൗരന്മാർക്ക് 60 വയസ്സിന് ശേഷം പ്രതിമാസം ₹1,000 മുതൽ ₹5,000 വരെ ഉറപ്പുള്ള പെൻഷൻ.",
            },
        },
    },
    {
        "slug": "pm-svanidhi",
        "name": "PM Street Vendor's AtmaNirbhar Nidhi (PM SVANidhi)",
        "short_name": "PM SVANidhi",
        "ministry": "Ministry of Housing & Urban Affairs (MoHUA)",
        "category": "Business & Loans",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against official portal pmsvanidhi.mohua.gov.in and myscheme.gov.in.",
        "official_url": "https://pmsvanidhi.mohua.gov.in",
        "summary": "Collateral-free working capital micro-loans in progressive tranches (₹10,000 → ₹20,000 → ₹50,000) with 7% interest subsidy and UPI digital cashback for urban street vendors.",
        "benefits": [
            "Collateral-free working capital loans: 1st tranche up to ₹10,000, 2nd up to ₹20,000, 3rd up to ₹50,000.",
            "7% per annum interest subsidy credited quarterly upon timely repayment.",
            "Digital transaction cashback incentives up to ₹1,200 per year (up to ₹100/month).",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": None,
            "occupations": ["street vendor", "vendor", "hawker", "small trader"],
            "gender": "any",
            "rural_urban": "urban",
            "max_annual_income_inr": None,
            "criteria_list": [
                "Street vendors vending in urban areas (or peri-urban areas vending within ULB limits).",
                "Must possess a Certificate of Vending / ULB ID Card, OR be listed in ULB survey, OR hold a Letter of Recommendation (LoR) from ULB/Town Vending Committee.",
            ],
            "exclusions": [
                "Non-vending enterprises or applicants outside ULB/peri-urban vending scope.",
            ],
        },
        "documents": [
            "Aadhaar Card (linked with mobile number for e-KYC)",
            "Voter ID / PAN / Driving License / MNREGA Card (KYC)",
            "Certificate of Vending (CoV), ULB ID Card, OR Letter of Recommendation (LoR) from ULB/TVC",
            "Bank account passbook / details",
        ],
        "application_steps": [
            "Visit pmsvanidhi.mohua.gov.in or approach a nearby Common Service Centre (CSC) / bank.",
            "Select the loan tranche (₹10K, ₹20K, or ₹50K) and verify mobile number via OTP.",
            "Enter Aadhaar and vending category details (or apply for LoR through the portal).",
            "Upload CoV/LoR and bank details and submit to your preferred lender.",
        ],
        "translations": {
            "hi": {
                "name": "पीएम स्वनिधि योजना (PM SVANidhi)",
                "summary": "शहरी रेहड़ी-पटरी विक्रेताओं के लिए ₹10,000 से ₹50,000 तक बिना गारंटी कार्यशील पूंजी ऋण, 7% ब्याज सब्सिडी और डिजिटल कैशबैक।",
            },
            "te": {
                "name": "పీఎం స్వనిధి యోజన (PM SVANidhi)",
                "summary": "పట్టణ వీధి వ్యాపారులకు పూచీకత్తు లేకుండా ₹10,000 నుండి ₹50,000 వరకు వర్కింగ్ క్యాపిటల్ రుణం, 7% వడ్డీ రాయితీ మరియు డిజిటల్ క్యాష్‌బ్యాక్.",
            },
            "ta": {
                "name": "பிரதமர் ஸ்வநிதி திட்டம் (PM SVANidhi)",
                "summary": "நகர்ப்புற தெருவோர வியாபாரிகளுக்கு பிணையற்ற ₹10,000 முதல் ₹50,000 வரை தொழில் மூலதனக் கடன் மற்றும் 7% வட்டி மானியம்.",
            },
            "kn": {
                "name": "ಪಿಎಂ ಸ್ವನಿಧಿ ಯೋಜನೆ (PM SVANidhi)",
                "summary": "ನಗರ ಬೀದಿ ವ್ಯಾಪಾರಿಗಳಿಗೆ ಭದ್ರತೆ ರಹಿತ ₹10,000 ರಿಂದ ₹50,000 ವರೆಗೆ ದುಡಿಯುವ ಬಂಡವಾಳ ಸಾಲ ಮತ್ತು 7% ಬಡ್ಡಿ ಸಹಾಯಧನ.",
            },
            "ml": {
                "name": "പി.എം. സ്വനിധി യോജന (PM SVANidhi)",
                "summary": "നഗരങ്ങളിലെ തെരുവോര കച്ചവടക്കാർക്ക് ഈടില്ലാതെ ₹10,000 മുതൽ ₹50,000 വരെ പ്രവർത്തന മൂലധന വായ്പയും 7% പലിശ സബ്സിഡിയും.",
            },
        },
    },
    {
        "slug": "pm-awas-yojana",
        "name": "Pradhan Mantri Awas Yojana (PMAY – Urban & Gramin)",
        "short_name": "PMAY Housing",
        "ministry": "Ministry of Housing & Urban Affairs / Ministry of Rural Development",
        "category": "Housing",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against myscheme.gov.in and pmaymis.gov.in. Specific subsidy/financial aid depends on Urban (EWS/LIG/MIG) vs Gramin SECC priority.",
        "official_url": "https://pmaymis.gov.in",
        "summary": "Financial assistance and interest subsidy to help eligible houseless families or households in kutcha houses build or acquire an all-weather pucca house.",
        "benefits": [
            "Financial support / interest subsidy for construction or purchase of a pucca all-weather house.",
            "Covers both rural (PMAY-Gramin) and urban (PMAY-Urban / PMAY-U 2.0) eligible families.",
            "Encourages woman ownership/co-ownership of the house.",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": None,
            "occupations": ["all", "laborer", "farmer", "vendor", "worker", "artisan", "homemaker"],
            "gender": "any",
            "rural_urban": "both",
            "max_annual_income_inr": 600000,
            "criteria_list": [
                "Beneficiary family (husband, wife, unmarried children) must NOT own a pucca house anywhere in India.",
                "Must not have availed central/state housing assistance previously.",
                "Urban EWS: annual household income up to ₹3 lakh; LIG: ₹3–6 lakh (higher MIG slabs vary per current guidelines). Gramin: SECC kutcha/houseless priority.",
            ],
            "exclusions": [
                "Families already owning a pucca house in India.",
                "Families who already received government housing assistance.",
            ],
        },
        "documents": [
            "Aadhaar Card of applicant and family members",
            "Income Certificate (for Urban EWS/LIG/MIG verification)",
            "Affidavit/Self-declaration confirming no pucca house ownership in India",
            "Bank account details and land/property ownership papers (if constructing on own land)",
            "Ration Card / Identity Proof",
        ],
        "application_steps": [
            "For Urban: Visit pmaymis.gov.in (or PMAY-U 2.0 portal) or local Urban Local Body (ULB) / CSC.",
            "For Rural (PMAY-G): Contact Gram Panchayat / Block office to check SECC/Awaas+ beneficiary list.",
            "Verify eligibility via Aadhaar and submit income, family, and bank account details.",
            "Track application and geo-tagged construction stage release through the official portal.",
        ],
        "translations": {
            "hi": {
                "name": "प्रधानमंत्री आवास योजना (PMAY – शहरी एवं ग्रामीण)",
                "summary": "जिन परिवारों के पास पक्का मकान नहीं है, उन्हें पक्का घर बनाने या खरीदने के लिए वित्तीय सहायता और ब्याज सब्सिडी।",
            },
            "te": {
                "name": "ప్రధానమంత్రి ఆవాస్ యోజన (PMAY – పట్టణ & గ్రామీణ)",
                "summary": "పక్కా ఇల్లు లేని అర్హులైన కుటుంబాలకు పక్కా ఇల్లు నిర్మించుకోవడానికి లేదా కొనుగోలు చేయడానికి ఆర్థిక సహాయం మరియు వడ్డీ రాయితీ.",
            },
            "ta": {
                "name": "பிரதமர் ஆவாஸ் யோஜனா (PMAY – நகர்ப்புறம் & கிராமப்புறம்)",
                "summary": "சொந்தமாக நிரந்தர வீடு இல்லாத தகுதியுள்ள குடும்பங்களுக்கு வீடு கட்ட நிதி உதவி மற்றும் வட்டி மானியம்.",
            },
            "kn": {
                "name": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ್ ಯೋಜನೆ (PMAY – ನಗರ ಮತ್ತು ಗ್ರಾಮೀಣ)",
                "summary": "ಪಕ್ಕಾ ಮನೆ ಇಲ್ಲದ ಅರ್ಹ ಕುಟುಂಬಗಳಿಗೆ ಪಕ್ಕಾ ಮನೆ ನಿರ್ಮಾಣ ಅಥವಾ ಖರೀದಿಗೆ ಆರ್ಥಿಕ ನೆರವು ಮತ್ತು ಬಡ್ಡಿ ಸಹಾಯಧನ.",
            },
            "ml": {
                "name": "പ്രധാനമന്ത്രി ആവാസ് യോജന (PMAY – നഗര & ഗ്രാമീണ)",
                "summary": "സ്വന്തമായി ഉറപ്പുള്ള വീടില്ലാത്ത അർഹരായ കുടുംബങ്ങൾക്ക് വീട് നിർമ്മിക്കുന്നതിനോ വാങ്ങുന്നതിനോ ധനസഹായം.",
            },
        },
    },
    {
        "slug": "national-scholarship-portal",
        "name": "National Scholarship Portal (NSP) – Central & State Scholarships",
        "short_name": "NSP Scholarships",
        "ministry": "Ministry of Electronics & IT / Ministry of Education / Social Justice",
        "category": "Education & Scholarships",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against official portal scholarships.gov.in. Individual scholarships have distinct income, merit, and community criteria.",
        "official_url": "https://scholarships.gov.in",
        "summary": "Unified national portal for school, college, technical, and postgraduate scholarships with mandatory 14-digit One Time Registration (OTR) via Aadhaar/APAAR.",
        "benefits": [
            "Single-window access to Central, UGC, AICTE, and State scholarships (pre-matric, post-matric, merit-cum-means, Pragati for girls, etc.).",
            "Direct Benefit Transfer (DBT) of tuition/maintenance allowances into student bank accounts.",
        ],
        "eligibility_rules": {
            "min_age": 5,
            "max_age": 35,
            "occupations": ["student"],
            "gender": "any",
            "rural_urban": "both",
            "max_annual_income_inr": 450000,
            "criteria_list": [
                "Must be a regular full-time student enrolled in a recognized school, college, or university.",
                "Requires 14-digit One Time Registration (OTR) using Aadhaar or APAAR ID.",
                "Specific scheme income ceilings (commonly ₹2.5 lakh to ₹4.5 lakh/year) and minimum marks/category rules apply.",
            ],
            "exclusions": [
                "Non-enrolled / part-time correspondence students (for most regular schemes).",
            ],
        },
        "documents": [
            "Aadhaar Card / APAAR ID for One Time Registration (OTR)",
            "Student Bank Account Passbook (Aadhaar-seeded)",
            "Previous year Marksheet / Academic Transcript",
            "Family Annual Income Certificate (issued by competent authority)",
            "Bonafide Student Certificate from School/College & Caste/Domicile Certificate (if applicable)",
        ],
        "application_steps": [
            "Visit scholarships.gov.in and complete One Time Registration (OTR) with Aadhaar face authentication/e-KYC.",
            "Log in with your 14-digit OTR ID and check eligible Central/State scholarship schemes.",
            "Fill in academic, institution, and income details and upload scanned certificates.",
            "Submit and have your institution nodal officer verify your bonafide enrollment.",
        ],
        "translations": {
            "hi": {
                "name": "राष्ट्रीय छात्रवृत्ति पोर्टल (NSP)",
                "summary": "स्कूल, कॉलेज और तकनीकी शिक्षा के छात्रों के लिए वन-टाइम रजिस्ट्रेशन (OTR) आधारित केंद्रीय और राज्य छात्रवृत्तियाँ।",
            },
            "te": {
                "name": "నేషనల్ స్కాలర్‌షిప్ పోర్టల్ (NSP)",
                "summary": "పాఠశాల, కళాశాల మరియు సాంకేతిక విద్యార్థులకు OTR ఆధారిత కేంద్ర మరియు రాష్ట్ర స్కాలర్‌షిప్‌లు నేరుగా బ్యాంకు ఖాతాలోకి.",
            },
            "ta": {
                "name": "தேசிய உதவித்தொகை தளம் (NSP)",
                "summary": "பள்ளி, கல்லூரி மற்றும் தொழில்நுட்ப மாணவர்களுக்கான மத்திய மற்றும் மாநில கல்வி உதவித்தொகைகள்.",
            },
            "kn": {
                "name": "ರಾಷ್ಟ್ರೀಯ ವಿದ್ಯಾರ್ಥಿವೇತನ ಪೋರ್ಟಲ್ (NSP)",
                "summary": "ಶಾಲಾ, ಕಾಲೇಜು ಮತ್ತು ತಾಂತ್ರಿಕ ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ಕೇಂದ್ರ ಮತ್ತು ರಾಜ್ಯ ವಿದ್ಯಾರ್ಥಿವೇತನಗಳು ನೇರವಾಗಿ ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ.",
            },
            "ml": {
                "name": "നാഷണൽ സ്കോളർഷിപ്പ് പോർട്ടൽ (NSP)",
                "summary": "സ്കൂൾ, കോളേജ്, സാങ്കേതിക വിദ്യാർത്ഥികൾക്ക് കേന്ദ്ര-സംസ്ഥാന സ്കോളർഷിപ്പുകൾക്കുള്ള ഏകീകൃത പോർട്ടൽ.",
            },
        },
    },
    {
        "slug": "sukanya-samriddhi-yojana",
        "name": "Sukanya Samriddhi Yojana (SSY)",
        "short_name": "Sukanya Samriddhi",
        "ministry": "Ministry of Finance (National Savings Institute / India Post)",
        "category": "Women & Child",
        "level": "Central",
        "states_eligible": ["All India"],
        "verification_status": "verified_central",
        "verification_note": "Verified against official National Savings Institute (nsiindia.gov.in) and India Post (indiapost.gov.in) guidelines.",
        "official_url": "https://www.nsiindia.gov.in",
        "summary": "High-interest government-backed savings scheme for a girl child opened by parents/guardians before she turns 10 years old, supporting her education and future.",
        "benefits": [
            "Long-term government-backed savings account opened with ₹250 minimum to ₹1.5 lakh maximum deposit per financial year.",
            "Deposits allowed for 15 years; matures after 21 years from opening (or marriage after age 18).",
            "Tax benefits under applicable Income Tax provisions and partial withdrawal allowed for higher education after age 18.",
        ],
        "eligibility_rules": {
            "min_age": 0,
            "max_age": 10,
            "occupations": ["all", "child", "student", "parent"],
            "gender": "female",
            "rural_urban": "both",
            "max_annual_income_inr": None,
            "criteria_list": [
                "Account must be opened by a parent or legal guardian in the name of a resident Indian girl child BEFORE she attains age 10.",
                "Maximum 2 accounts per family (exceptions apply for twins/triplets in 1st or 2nd birth).",
            ],
            "exclusions": [
                "Girl children aged 10 years or above at the time of opening.",
                "Male children.",
            ],
        },
        "documents": [
            "SSY Account Opening Form (Form-1) signed by parent/guardian",
            "Birth Certificate of the girl child (mandatory for age verification)",
            "Identity & Address Proof of parent/guardian (Aadhaar, PAN, Voter ID, or Driving License)",
            "Medical/birth proof if claiming exception for twins/triplets",
        ],
        "application_steps": [
            "Visit any authorized Post Office (indiapost.gov.in) or participating commercial bank branch.",
            "Fill out SSY Form-1 and attach the girl child's birth certificate plus parent's KYC.",
            "Deposit initial amount (minimum ₹250) to activate the account and receive the passbook.",
        ],
        "translations": {
            "hi": {
                "name": "सुकन्या समृद्धि योजना (SSY)",
                "summary": "10 वर्ष से कम उम्र की बालिका के भविष्य और शिक्षा के लिए माता-पिता द्वारा खोली जाने वाली सरकार समर्थित उच्च ब्याज बचत योजना।",
            },
            "te": {
                "name": "సుకన్య సమృద్ధి యోజన (SSY)",
                "summary": "10 సంవత్సరాల లోపు ఆడపిల్లల విద్య మరియు భవిష్యత్తు కోసం తల్లిదండ్రులు పోస్టాఫీసు లేదా బ్యాంకులో ప్రారంభించగల ప్రభుత్వ పొదుపు పథకం.",
            },
            "ta": {
                "name": "சுகன்யா சம்ரித்தி யோஜனா (SSY)",
                "summary": "10 வயதுக்குட்பட்ட பெண் குழந்தையின் கல்வி மற்றும் எதிர்காலத்திற்காக பெற்றோர் தொடங்கும் அரசு ஆதரவு சேமிப்புத் திட்டம்.",
            },
            "kn": {
                "name": "ಸುಕನ್ಯಾ ಸಮೃದ್ಧಿ ಯೋಜನೆ (SSY)",
                "summary": "10 ವರ್ಷದೊಳಗಿನ ಹೆಣ್ಣು ಮಗುವಿನ ಶಿಕ್ಷಣ ಮತ್ತು ಭವಿಷ್ಯಕ್ಕಾಗಿ ಪೋಷಕರು ತೆರೆಯಬಹುದಾದ ಸರ್ಕಾರಿ ಉಳಿತಾಯ ಯೋಜನೆ.",
            },
            "ml": {
                "name": "സുകന്യ സമൃദ്ധി യോജന (SSY)",
                "summary": "10 വയസ്സിന് താഴെയുള്ള പെൺകുട്ടികളുടെ വിദ്യാഭ്യാസത്തിനും ഭാവിക്കുമായി രക്ഷിതാക്കൾക്ക് ആരംഭിക്കാവുന്ന സർക്കാർ സമ്പാദ്യ പദ്ധതി.",
            },
        },
    },
    # Clearly labeled sample/illustrative state-level demo schemes
    {
        "slug": "sample-state-farmer-input-grant",
        "name": "[SAMPLE DEMO] State Farmer Input & Crop Support Grant",
        "short_name": "Sample State Farmer",
        "ministry": "Illustrative State Agriculture Department (Sample Data)",
        "category": "Agriculture",
        "level": "State (Sample)",
        "states_eligible": ["Andhra Pradesh", "Telangana", "Karnataka", "Tamil Nadu", "Kerala"],
        "verification_status": "sample_demo",
        "verification_note": "SAMPLE / ILLUSTRATIVE DATA FOR HACKATHON DEMO ONLY: State agriculture input-support schemes vary significantly by state and budget year (e.g., Rythu Bharosa, Annadata Sukhibhava, Raitha Vidya Nidhi). Verify current rules on your official state portal or myscheme.gov.in.",
        "official_url": "https://www.myscheme.gov.in",
        "summary": "[Sample Demo Record] Illustrative state-level seasonal input assistance template for small and marginal farmers; actual state schemes and amounts must be verified on official state portals.",
        "benefits": [
            "[Sample Placeholder] Represents state-level seasonal crop investment/seed assistance complementing Central PM-KISAN.",
            "Check your official State Agriculture Department portal or myscheme.gov.in for live active schemes and exact per-acre amounts.",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": None,
            "occupations": ["farmer", "agriculture"],
            "gender": "any",
            "rural_urban": "rural",
            "max_annual_income_inr": None,
            "criteria_list": [
                "[Sample Placeholder] Must be a resident farmer in the respective state with valid state land passbook/pattadar details.",
                "Verify exact state residency, tenant-farmer rules, and cut-off dates on your State Government portal.",
            ],
            "exclusions": [
                "Not a live official scheme record — placeholder demonstrating state-level discovery filtering.",
            ],
        },
        "documents": [
            "Aadhaar Card",
            "State Land Record / Pattadar Passbook",
            "Aadhaar-seeded Bank Passbook",
        ],
        "application_steps": [
            "Visit myscheme.gov.in and filter by your State + Agriculture & Rural category.",
            "Alternatively, contact your local Rythu Bharosa Kendra / Krishi Bhavan / Gram Sachivalayam for current state enrollment.",
        ],
        "translations": {
            "hi": {
                "name": "[नमूना डेटा] राज्य किसान इनपुट सहायता योजना",
                "summary": "यह हैकाथॉन डेमो के लिए एक नमूना राज्य-स्तरीय योजना प्रविष्टि है। सटीक राज्य योजनाओं के लिए myscheme.gov.in देखें।",
            },
            "te": {
                "name": "[నమూనా డేటా] రాష్ట్ర రైతు పెట్టుబడి సహాయ పథకం",
                "summary": "ఇది డెమో కోసం చూపబడిన నమూనా రాష్ట్ర స్థాయి పథకం. ఖచ్చితమైన వివరాల కోసం మీ రాష్ట్ర అధికారిక పోర్టల్ లేదా myscheme.gov.in చూడండి.",
            },
            "ta": {
                "name": "[மாதிரி தரவு] மாநில விவசாயி உள்ளீட்டு உதவித் திட்டம்",
                "summary": "இது டெமோவுக்கான மாதிரி மாநிலத் திட்டம் ஆகும். சரியான விவரங்களுக்கு myscheme.gov.in ஐப் பார்க்கவும்.",
            },
            "kn": {
                "name": "[ಮಾದರಿ ಡೇಟಾ] ರಾಜ್ಯ ರೈತ ಇನ್‌ಪುಟ್ ನೆರವು ಯೋಜನೆ",
                "summary": "ಇದು ಡೆಮೊಗಾಗಿ ನೀಡಲಾದ ಮಾದರಿ ರಾಜ್ಯ ಯೋಜನೆಯಾಗಿದೆ. ನಿಖರ ಮಾಹಿತಿಗಾಗಿ myscheme.gov.in ಪರಿಶೀಲಿಸಿ.",
            },
            "ml": {
                "name": "[സാമ്പിൾ ഡാറ്റ] സംസ്ഥാന കർഷക സഹായ പദ്ധതി",
                "summary": "ഇത് ഡെമോയ്ക്കായി നൽകിയിട്ടുള്ള മാതൃകാ സംസ്ഥാന പദ്ധതിയാണ്. കൃത്യമായ വിവരങ്ങൾക്ക് myscheme.gov.in സന്ദർശിക്കുക.",
            },
        },
    },
    {
        "slug": "sample-state-youth-skill-stipend",
        "name": "[SAMPLE DEMO] State Youth Digital & Technical Skill Stipend",
        "short_name": "Sample Skill Stipend",
        "ministry": "Illustrative State Skill Development Mission (Sample Data)",
        "category": "Education & Scholarships",
        "level": "State (Sample)",
        "states_eligible": ["Tamil Nadu", "Andhra Pradesh", "Telangana", "Maharashtra", "Uttar Pradesh", "Karnataka", "Kerala"],
        "verification_status": "sample_demo",
        "verification_note": "SAMPLE / ILLUSTRATIVE DATA FOR HACKATHON DEMO ONLY: State skill-stipend schemes (such as Yuva Nidhi, Naan Mudhalvan, etc.) have state-specific eligibility. Always check myscheme.gov.in or your State Skill Portal.",
        "official_url": "https://www.myscheme.gov.in",
        "summary": "[Sample Demo Record] Illustrative state youth skill-training and job-readiness template; verify actual state youth schemes on official state skill portals or myscheme.gov.in.",
        "benefits": [
            "[Sample Placeholder] Represents state-sponsored vocational training, certification, and placement support for youth/graduates.",
            "Consult myscheme.gov.in for live state-specific skill and unemployment allowance programs.",
        ],
        "eligibility_rules": {
            "min_age": 18,
            "max_age": 35,
            "occupations": ["student", "unemployed", "youth", "job seeker"],
            "gender": "any",
            "rural_urban": "both",
            "max_annual_income_inr": None,
            "criteria_list": [
                "[Sample Placeholder] Youth/students aged 18–35 domiciled in the participating state.",
                "Verify exact educational qualification and income thresholds on your state's official portal.",
            ],
            "exclusions": [
                "Not a live official scheme record — placeholder demonstrating state-level youth discovery.",
            ],
        },
        "documents": [
            "Aadhaar Card & State Domicile Proof",
            "Educational Qualification Certificate / Student ID",
            "Bank Account Passbook",
        ],
        "application_steps": [
            "Visit myscheme.gov.in and filter by your State + Skills & Employment category.",
            "Register on your official State Skill Development Mission portal.",
        ],
        "translations": {
            "hi": {
                "name": "[नमूना डेटा] राज्य युवा कौशल प्रशिक्षण वजीफा योजना",
                "summary": "यह डेमो के लिए एक नमूना राज्य-स्तरीय युवा कौशल योजना प्रविष्टि है। सटीक जानकारी के लिए myscheme.gov.in देखें।",
            },
            "te": {
                "name": "[నమూనా డేటా] రాష్ట్ర యువజన నైపుణ్య అభివృద్ధి పథకం",
                "summary": "ఇది డెమో కోసం చూపబడిన నమూనా రాష్ట్ర స్థాయి యువజన పథకం. ఖచ్చితమైన వివరాల కోసం myscheme.gov.in చూడండి.",
            },
            "ta": {
                "name": "[மாதிரி தரவு] மாநில இளைஞர் திறன் மேம்பாட்டுத் திட்டம்",
                "summary": "இது டெமோவுக்கான மாதிரி மாநில இளைஞர் திட்டம் ஆகும். சரியான விவரங்களுக்கு myscheme.gov.in ஐப் பார்க்கவும்.",
            },
            "kn": {
                "name": "[ಮಾದರಿ ಡೇಟಾ] ರಾಜ್ಯ ಯುವ ಕೌಶಲ್ಯ ತರಬೇತಿ ಯೋಜನೆ",
                "summary": "ಇದು ಡೆಮೊಗಾಗಿ ನೀಡಲಾದ ಮಾದರಿ ರಾಜ್ಯ ಯೋಜನೆಯಾಗಿದೆ. ನಿಖರ ಮಾಹಿತಿಗಾಗಿ myscheme.gov.in ಪರಿಶೀಲಿಸಿ.",
            },
            "ml": {
                "name": "[സാമ്പിൾ ഡാറ്റ] സംസ്ഥാന യുവജന നൈപുണ്യ വികസന പദ്ധതി",
                "summary": "ഇത് ഡെമോയ്ക്കായി നൽകിയിട്ടുള്ള മാതൃകാ സംസ്ഥാന പദ്ധതിയാണ്. കൃത്യമായ വിവരങ്ങൾക്ക് myscheme.gov.in സന്ദർശിക്കുക.",
            },
        },
    },
]

for _scheme in SCHEMES_SEED_DATA:
    _detail_tr = SCHEME_DETAIL_TRANSLATIONS.get(_scheme["slug"], {})
    for _lang_code, _lang_fields in _detail_tr.items():
        _scheme.setdefault("translations", {}).setdefault(_lang_code, {}).update(_lang_fields)

