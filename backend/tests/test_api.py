"""Backend API, SQLite seeding, eligibility engine, and multilingual chat tests."""

from unittest.mock import MagicMock, patch
import pytest
import requests

from app import create_app


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_schemes.db"
    app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(db_file),
            "LLM_API_KEY": "",
        }
    )
    with app.test_client() as test_client:
        yield test_client


def test_health_and_languages(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert data["schemes_loaded"] >= 10
    assert data["llm_configured"] is False

    lang_res = client.get("/api/languages")
    assert lang_res.status_code == 200
    codes = {lang["code"] for lang in lang_res.get_json()["languages"]}
    assert codes == {"en", "hi", "te", "ta", "kn", "ml"}


def test_schemes_and_sample_labeling(client):
    res = client.get("/api/schemes?lang=te")
    assert res.status_code == 200
    schemes = res.get_json()["schemes"]
    verified = [s for s in schemes if not s["is_sample"]]
    samples = [s for s in schemes if s["is_sample"]]

    assert len(verified) == 17
    assert len(samples) == 2
    verified_slugs = {s["slug"] for s in verified}
    for expected_slug in {
        "pm-kisan",
        "pm-fasal-bima-yojana",
        "ayushman-bharat-pmjay",
        "pm-awas-yojana",
        "pm-awas-yojana-gramin",
        "pm-ujjwala-yojana",
        "sukanya-samriddhi-yojana",
        "pm-mudra-yojana",
        "pm-jan-dhan-yojana",
        "atal-pension-yojana",
        "national-scholarship-portal",
        "pm-vishwakarma",
        "pm-surya-ghar",
        "e-shram",
        "pm-matru-vandana-yojana",
        "nsap-social-assistance",
    }:
        assert expected_slug in verified_slugs
    assert all(s["official_url"].startswith("https://") for s in verified)
    assert all("[SAMPLE DEMO]" in s["name"] for s in samples)

    detail = client.get("/api/schemes/pm-kisan?lang=te")
    assert detail.status_code == 200
    pm_kisan = detail.get_json()["scheme"]
    assert pm_kisan["official_url"] == "https://pmkisan.gov.in"
    assert "కిసాన్" in pm_kisan["localized_name"]

    missing = client.get("/api/schemes/nonexistent")
    assert missing.status_code == 404


def test_discovery_and_eligibility_rules(client):
    # Farmer discovery
    res = client.post(
        "/api/discover",
        json={
            "language": "en",
            "profile": {
                "age": 35,
                "occupation": "farmer",
                "state": "Telangana",
                "rural_urban": "rural",
                "requirement": "crop income support",
            },
        },
    )
    assert res.status_code == 200
    slugs = [s["slug"] for s in res.get_json()["schemes"]]
    assert "pm-kisan" in slugs
    assert slugs[0] == "pm-kisan"

    # PMUY should reject male applicant
    pmuy_res = client.post(
        "/api/eligibility",
        json={
            "slug": "pm-ujjwala-yojana",
            "profile": {"age": 30, "gender": "male"},
        },
    )
    assert pmuy_res.status_code == 200
    assert pmuy_res.get_json()["eligibility_assessment"]["status"] == "not_eligible"

    # AB PM-JAY 70+ expansion
    pmjay_res = client.post(
        "/api/eligibility",
        json={
            "slug": "ayushman-bharat-pmjay",
            "profile": {"age": 72, "annual_income_inr": 900000},
        },
    )
    assert pmjay_res.status_code == 200
    assessment = pmjay_res.get_json()["eligibility_assessment"]
    assert assessment["status"] in {"likely_eligible", "needs_verification"}
    assert any("70+" in check for check in assessment["passed_checks"])

    # Targeted occupation consistency across all non-"all" schemes
    student_farmer_sample = client.post(
        "/api/eligibility",
        json={
            "slug": "sample-state-farmer-input-grant",
            "profile": {"age": 21, "occupation": "student", "state": "Telangana"},
        },
    )
    assert student_farmer_sample.status_code == 200
    assert student_farmer_sample.get_json()["eligibility_assessment"]["status"] == "not_eligible"

    farmer_skill_sample = client.post(
        "/api/eligibility",
        json={
            "slug": "sample-state-youth-skill-stipend",
            "profile": {"age": 25, "occupation": "farmer", "state": "Telangana"},
        },
    )
    assert farmer_skill_sample.status_code == 200
    assert farmer_skill_sample.get_json()["eligibility_assessment"]["status"] == "not_eligible"


def test_multilingual_chat_and_history(client):
    bad_res = client.post("/api/chat", json={"message": "   "})
    assert bad_res.status_code == 400

    res = client.post(
        "/api/chat",
        json={
            "session_id": "test-session-1",
            "language": "te",
            "message": "నేను రైతును, నాకు ఏ పథకాలు అందుబాటులో ఉన్నాయి? పత్రాలు చెప్పండి",
            "profile": {"age": 42, "occupation": "farmer", "state": "Andhra Pradesh"},
        },
    )
    assert res.status_code == 200
    body = res.get_json()
    assert body["language"] == "te"
    assert body["mode"] == "grounded_local"
    assert "pmkisan.gov.in" in body["reply"]
    assert "అవసరమైన పత్రాలు" in body["reply"]

    hist_res = client.get("/api/chat/test-session-1?lang=te")
    assert hist_res.status_code == 200
    messages = hist_res.get_json()["messages"]
    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"
    assert len(messages[1]["matched_schemes"]) >= 1


def test_chat_sessions_listing_and_ordering(client):
    # Empty session list initially
    empty_res = client.get("/api/chat/sessions")
    assert empty_res.status_code == 200
    assert empty_res.get_json() == {"sessions": [], "count": 0}

    # Create two distinct sessions
    client.post(
        "/api/chat",
        json={"session_id": "sess-alpha", "language": "en", "message": "I am a farmer"},
    )
    client.post(
        "/api/chat",
        json={"session_id": "sess-beta", "language": "hi", "message": "छात्रवृत्ति बताएं"},
    )
    # Add a follow-up to sess-alpha so it becomes most recently active
    client.post(
        "/api/chat",
        json={"session_id": "sess-alpha", "language": "en", "message": "What documents are needed?"},
    )

    sessions_res = client.get("/api/chat/sessions")
    assert sessions_res.status_code == 200
    body = sessions_res.get_json()
    assert body["count"] == 2
    assert [s["session_id"] for s in body["sessions"]] == ["sess-alpha", "sess-beta"]
    assert body["sessions"][0]["message_count"] == 4
    assert "farmer" in body["sessions"][0]["title"].lower()
    assert body["sessions"][0]["updated_at"]

    # Retrieve previous session messages
    beta_hist = client.get("/api/chat/sess-beta?lang=hi")
    assert beta_hist.status_code == 200
    beta_msgs = beta_hist.get_json()["messages"]
    assert len(beta_msgs) == 2
    assert beta_msgs[0]["content"] == "छात्रवृत्ति बताएं"


def test_backend_discovery_search_with_eligibility(client):
    # Baseline empty search matches no-search discovery
    base_res = client.post(
        "/api/discover",
        json={"language": "en", "profile": {"age": 72}},
    )
    empty_search_res = client.post(
        "/api/discover",
        json={"language": "en", "search": "   ", "profile": {"age": 72}},
    )
    assert base_res.status_code == 200
    assert empty_search_res.status_code == 200
    assert [s["slug"] for s in empty_search_res.get_json()["schemes"]] == [
        s["slug"] for s in base_res.get_json()["schemes"]
    ]

    # Search for a matching scheme (English + Telugu localized name)
    ayushman_res = client.post(
        "/api/discover",
        json={"language": "en", "search": "Ayushman", "profile": {"age": 72}},
    )
    assert ayushman_res.status_code == 200
    assert [s["slug"] for s in ayushman_res.get_json()["schemes"]] == ["ayushman-bharat-pmjay"]

    telugu_search_res = client.post(
        "/api/discover",
        json={"language": "te", "search": "కిసాన్", "profile": {"occupation": "farmer"}},
    )
    assert telugu_search_res.status_code == 200
    assert "pm-kisan" in [s["slug"] for s in telugu_search_res.get_json()["schemes"]]

    # Search with no matching results
    none_res = client.post(
        "/api/discover",
        json={"language": "en", "search": "xyznonexistent999", "profile": {"age": 30}},
    )
    assert none_res.status_code == 200
    assert none_res.get_json()["count"] == 0

    # Search combined with eligibility filtering (PMUY rejects male, accepts adult female)
    male_ujjwala = client.post(
        "/api/discover",
        json={
            "language": "en",
            "search": "Ujjwala",
            "profile": {"age": 30, "gender": "male"},
            "include_not_eligible": False,
        },
    )
    assert male_ujjwala.status_code == 200
    assert male_ujjwala.get_json()["count"] == 0

    female_ujjwala = client.post(
        "/api/discover",
        json={
            "language": "en",
            "search": "Ujjwala",
            "profile": {"age": 30, "gender": "female"},
            "include_not_eligible": False,
        },
    )
    assert female_ujjwala.status_code == 200
    assert [s["slug"] for s in female_ujjwala.get_json()["schemes"]] == ["pm-ujjwala-yojana"]


def _make_llm_client(tmp_path, extra_config):
    db_file = tmp_path / "test_llm.db"
    cfg = {
        "TESTING": True,
        "DATABASE_PATH": str(db_file),
    }
    cfg.update(extra_config)
    return create_app(cfg).test_client()


def test_llm_gemini_success_and_grounding(tmp_path):
    client = _make_llm_client(
        tmp_path,
        {
            "LLM_PROVIDER": "gemini",
            "LLM_API_KEY": "fake-gemini-test-key",
            "LLM_MODEL": "gemini-2.5-flash",
        },
    )

    health = client.get("/api/health").get_json()
    assert health["llm_configured"] is True
    assert health["llm_provider"] == "gemini"
    assert "LLM_API_KEY" not in str(health)

    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {
                            "text": "PM-KISAN provides ₹6,000 per year. Apply via https://pmkisan.gov.in."
                        }
                    ]
                }
            }
        ]
    }

    with patch("app.llm_service.requests.post", return_value=mock_resp) as mock_post:
        res = client.post(
            "/api/chat",
            json={
                "session_id": "llm-gemini-1",
                "language": "te",
                "message": "I am a farmer needing crop income support",
                "profile": {"age": 38, "occupation": "farmer", "state": "Telangana"},
            },
        )

    assert res.status_code == 200
    body = res.get_json()
    assert body["mode"] == "llm:gemini:gemini-2.5-flash"
    assert body["warning"] is None
    assert "pmkisan.gov.in" in body["reply"]
    assert body["matched_schemes"][0]["slug"] == "pm-kisan"

    called_url = mock_post.call_args[0][0]
    called_payload = mock_post.call_args[1]["json"]
    system_text = called_payload["system_instruction"]["parts"][0]["text"]
    assert "generativelanguage.googleapis.com" in called_url
    assert "Telugu" in system_text
    assert "https://pmkisan.gov.in" in system_text
    assert "₹6,000" in system_text
    assert "NEVER fabricate" in system_text


def test_llm_openai_compatible_success_and_sample_grounding(tmp_path):
    client = _make_llm_client(
        tmp_path,
        {
            "LLM_PROVIDER": "openai_compatible",
            "LLM_API_KEY": "fake-openai-test-key",
            "LLM_MODEL": "gpt-4o-mini",
            "LLM_BASE_URL": "https://example-llm.local/v1",
        },
    )

    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": "AB PM-JAY provides ₹5 lakh health cover at https://pmjay.gov.in."
                }
            }
        ]
    }

    with patch("app.llm_service.requests.post", return_value=mock_resp) as mock_post:
        res = client.post(
            "/api/chat",
            json={
                "session_id": "llm-oai-1",
                "language": "hi",
                "message": "Health insurance for age 72",
                "profile": {"age": 72},
            },
        )

    assert res.status_code == 200
    body = res.get_json()
    assert body["mode"] == "llm:openai_compatible:gpt-4o-mini"
    assert body["warning"] is None
    assert "pmjay.gov.in" in body["reply"]

    called_url = mock_post.call_args[0][0]
    called_headers = mock_post.call_args[1]["headers"]
    called_messages = mock_post.call_args[1]["json"]["messages"]
    assert called_url == "https://example-llm.local/v1/chat/completions"
    assert called_headers["Authorization"] == "Bearer fake-openai-test-key"
    assert "Hindi" in called_messages[0]["content"]
    assert "sample_demo" in called_messages[0]["content"]
    assert "https://pmjay.gov.in" in called_messages[0]["content"]


def test_llm_auth_failure_redacts_secret_and_falls_back(tmp_path):
    secret = "AIzaSyFakeSecretDoNotLeak12345"
    client = _make_llm_client(
        tmp_path,
        {
            "LLM_PROVIDER": "gemini",
            "LLM_API_KEY": secret,
            "LLM_MODEL": "gemini-2.5-flash",
        },
    )

    auth_err = requests.exceptions.HTTPError(
        f"403 Client Error: Forbidden for url: https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={secret}"
    )
    mock_resp = MagicMock()
    mock_resp.raise_for_status.side_effect = auth_err

    with patch("app.llm_service.requests.post", return_value=mock_resp):
        res = client.post(
            "/api/chat",
            json={
                "session_id": "llm-auth-fail",
                "language": "ta",
                "message": "I am a farmer needing crop support",
            },
        )

    assert res.status_code == 200
    body = res.get_json()
    assert body["mode"] == "grounded_local_fallback"
    assert body["warning"] is not None
    assert secret not in body["warning"]
    assert "***" in body["warning"]
    assert "pmkisan.gov.in" in body["reply"]
    assert "தேவையான ஆவணங்கள்" in body["reply"]


def test_llm_timeout_and_invalid_responses_fall_back_multilingual(tmp_path):
    client = _make_llm_client(
        tmp_path,
        {
            "LLM_PROVIDER": "gemini",
            "LLM_API_KEY": "fake-key",
            "LLM_MODEL": "gemini-2.5-flash",
        },
    )

    # 1. Network timeout -> grounded fallback in Kannada
    with patch(
        "app.llm_service.requests.post",
        side_effect=requests.exceptions.Timeout("Read timed out"),
    ):
        timeout_res = client.post(
            "/api/chat",
            json={
                "session_id": "llm-timeout",
                "language": "kn",
                "message": "I am a farmer",
            },
        )

    assert timeout_res.status_code == 200
    t_body = timeout_res.get_json()
    assert t_body["mode"] == "grounded_local_fallback"
    assert "Read timed out" in t_body["warning"]
    assert "pmkisan.gov.in" in t_body["reply"]
    assert "ಅಗತ್ಯ ದಾಖಲೆಗಳು" in t_body["reply"]

    # 2. Unexpected empty candidates payload -> grounded fallback in Malayalam
    empty_resp = MagicMock()
    empty_resp.raise_for_status.return_value = None
    empty_resp.json.return_value = {"candidates": []}

    with patch("app.llm_service.requests.post", return_value=empty_resp):
        invalid_res = client.post(
            "/api/chat",
            json={
                "session_id": "llm-invalid-json",
                "language": "ml",
                "message": "Health insurance for age 72",
            },
        )

    assert invalid_res.status_code == 200
    i_body = invalid_res.get_json()
    assert i_body["mode"] == "grounded_local_fallback"
    assert "pmjay.gov.in" in i_body["reply"]
    assert "ആവശ്യമായ രേഖകൾ" in i_body["reply"]

    # 3. Invalid non-JSON upstream response -> grounded fallback in English
    bad_json_resp = MagicMock()
    bad_json_resp.raise_for_status.return_value = None
    bad_json_resp.json.side_effect = ValueError("Expecting value: line 1 column 1")

    with patch("app.llm_service.requests.post", return_value=bad_json_resp):
        malformed_res = client.post(
            "/api/chat",
            json={
                "session_id": "llm-bad-json",
                "language": "en",
                "message": "PM Vishwakarma loan for carpenter",
            },
        )

    assert malformed_res.status_code == 200
    m_body = malformed_res.get_json()
    assert m_body["mode"] == "grounded_local_fallback"
    assert "pmvishwakarma.gov.in" in m_body["reply"]


def test_whitespace_api_key_uses_grounded_local_across_all_languages(tmp_path):
    client = _make_llm_client(
        tmp_path,
        {
            "LLM_PROVIDER": "gemini",
            "LLM_API_KEY": "   ",
        },
    )
    assert client.get("/api/health").get_json()["llm_configured"] is False

    expected_markers = {
        "en": "Required documents",
        "hi": "आवश्यक दस्तावेज़",
        "te": "అవసరమైన పత్రాలు",
        "ta": "தேவையான ஆவணங்கள்",
        "kn": "ಅಗತ್ಯ ದಾಖಲೆಗಳು",
        "ml": "ആവശ്യമായ രേഖകൾ",
    }

    for lang, marker in expected_markers.items():
        res = client.post(
            "/api/chat",
            json={
                "session_id": f"no-key-{lang}",
                "language": lang,
                "message": "I am a farmer",
            },
        )
        assert res.status_code == 200
        body = res.get_json()
        assert body["mode"] == "grounded_local"
        assert body["warning"] is None
        assert marker in body["reply"]
        assert "https://pmkisan.gov.in" in body["reply"]


def test_gender_and_group_search_context_separation(client):
    # 1. Male profile (default opt-in OFF) + "Show women-only schemes" -> women-only schemes as general info, profile NOT applied
    res_male_women = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-male-women",
            "language": "en",
            "message": "Show me government schemes exclusively for women.",
            "profile": {"age": 35, "gender": "male", "occupation": "farmer", "state": "Telangana"},
        },
    )
    assert res_male_women.status_code == 200
    b1 = res_male_women.get_json()
    assert b1["search_context"]["mode"] == "general_group_search"
    assert b1["search_context"]["requested_group"] == "women"
    assert b1["search_context"]["profile_used"] is False
    slugs1 = [s["slug"] for s in b1["matched_schemes"]]
    assert set(slugs1).issubset({"pm-ujjwala-yojana", "sukanya-samriddhi-yojana", "pm-matru-vandana-yojana"})
    assert "pm-ujjwala-yojana" in slugs1
    assert all(s["general_info_only"] is True for s in b1["matched_schemes"])

    # 1b. Male profile (use_profile=True) + "Show women-only schemes" -> still returns women-only schemes, marks male NOT eligible
    res_male_women_optin = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-male-women-optin",
            "language": "en",
            "message": "Show me government schemes exclusively for women.",
            "profile": {"age": 35, "gender": "male", "occupation": "farmer", "state": "Telangana"},
            "use_profile": True,
        },
    )
    assert res_male_women_optin.status_code == 200
    b1b = res_male_women_optin.get_json()
    assert b1b["search_context"]["profile_used"] is True
    assert b1b["search_context"]["personal_profile_not_eligible"] is True
    assert all(s["general_info_only"] is True for s in b1b["matched_schemes"])
    assert all(s["eligibility_assessment"]["status"] == "not_eligible" for s in b1b["matched_schemes"])
    assert "not personally eligible" in b1b["reply"].lower()

    # 2. Female profile (use_profile=True) + "Show women-only schemes" -> women-specific schemes AND personal eligibility
    res_female_women = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-female-women",
            "language": "en",
            "message": "Show women-only schemes.",
            "profile": {"age": 30, "gender": "female", "state": "Telangana"},
            "use_profile": True,
        },
    )
    assert res_female_women.status_code == 200
    b2 = res_female_women.get_json()
    assert b2["search_context"]["mode"] == "general_group_search"
    assert b2["search_context"]["requested_group"] == "women"
    assert b2["search_context"]["profile_used"] is True
    by_slug2 = {s["slug"]: s for s in b2["matched_schemes"]}
    assert "pm-ujjwala-yojana" in by_slug2
    assert by_slug2["pm-ujjwala-yojana"]["eligibility_assessment"]["status"] in {"likely_eligible", "needs_verification"}
    assert by_slug2["pm-ujjwala-yojana"]["general_info_only"] is False

    # 3. Male profile (student) + "Show farmer schemes" -> farmer schemes in general search context (profile NOT applied)
    res_male_farmer = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-male-farmer",
            "language": "en",
            "message": "Show farmer schemes",
            "profile": {"age": 22, "gender": "male", "occupation": "student", "state": "Telangana"},
        },
    )
    assert res_male_farmer.status_code == 200
    b3 = res_male_farmer.get_json()
    assert b3["search_context"]["mode"] == "general_group_search"
    assert b3["search_context"]["requested_group"] == "farmers"
    assert b3["search_context"]["profile_used"] is False
    assert b3["matched_schemes"][0]["slug"] == "pm-kisan"
    assert b3["matched_schemes"][0]["general_info_only"] is True

    # 4. Female profile (farmer) + "Show student schemes" -> student schemes in general search context (profile NOT applied)
    res_female_student = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-female-student",
            "language": "en",
            "message": "Show student schemes",
            "profile": {"age": 38, "gender": "female", "occupation": "farmer", "state": "Telangana"},
        },
    )
    assert res_female_student.status_code == 200
    b4 = res_female_student.get_json()
    assert b4["search_context"]["mode"] == "general_group_search"
    assert b4["search_context"]["requested_group"] == "students"
    assert b4["search_context"]["profile_used"] is False
    assert b4["matched_schemes"][0]["slug"] == "national-scholarship-portal"
    assert b4["matched_schemes"][0]["general_info_only"] is True

    # 5. Any profile + "Check my eligibility using my registered profile" -> explicitly opts in to My Profile Mode
    res_my_profile = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-my-profile",
            "language": "en",
            "message": "Check my eligibility using my registered profile",
            "profile": {"age": 35, "gender": "male", "occupation": "farmer", "state": "Telangana"},
        },
    )
    assert res_my_profile.status_code == 200
    b5 = res_my_profile.get_json()
    assert b5["search_context"]["mode"] == "my_profile"
    assert b5["search_context"]["profile_used"] is True
    assert b5["matched_schemes"][0]["slug"] == "pm-kisan"
    assert b5["matched_schemes"][0]["eligibility_assessment"]["status"] == "likely_eligible"

    # 5b. Registered male farmer asking "Tell me about PM Kisan" WITHOUT personalization -> general search, profile NOT applied
    res_general_kisan = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-general-kisan",
            "language": "en",
            "message": "Tell me about PM Kisan.",
            "profile": {"age": 35, "gender": "male", "occupation": "farmer", "state": "Telangana"},
        },
    )
    assert res_general_kisan.status_code == 200
    b5b = res_general_kisan.get_json()
    assert b5b["search_context"]["mode"] == "general_search"
    assert b5b["search_context"]["profile_used"] is False
    assert b5b["matched_schemes"][0]["slug"] == "pm-kisan"

    # 6. Telugu and Hindi women-only queries for a Male registered profile (opt-in True verifies non-eligibility notice)
    res_te_women = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-te-women",
            "language": "te",
            "message": "మహిళలకు మాత్రమే ఉన్న ప్రభుత్వ పథకాలు చూపండి",
            "profile": {"age": 32, "gender": "male", "occupation": "farmer"},
            "use_profile": True,
        },
    )
    assert res_te_women.status_code == 200
    bte = res_te_women.get_json()
    assert bte["search_context"]["mode"] == "general_group_search"
    assert bte["search_context"]["requested_group"] == "women"
    assert "pm-ujjwala-yojana" in [s["slug"] for s in bte["matched_schemes"]]
    assert "వ్యక్తిగతంగా అర్హులు కారు" in bte["reply"]

    res_hi_women = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-hi-women",
            "language": "hi",
            "message": "केवल महिलाओं के लिए सरकारी योजनाएं बताएं",
            "profile": {"age": 32, "gender": "male", "occupation": "farmer"},
            "use_profile": True,
        },
    )
    assert res_hi_women.status_code == 200
    bhi = res_hi_women.get_json()
    assert bhi["search_context"]["mode"] == "general_group_search"
    assert bhi["search_context"]["requested_group"] == "women"
    assert "pm-ujjwala-yojana" in [s["slug"] for s in bhi["matched_schemes"]]
    assert "व्यक्तिगत रूप से पात्र नहीं" in bhi["reply"]

    # 7. PwD query returns NSAP IGNDPS (real Central severe disability pension scheme)
    res_pwd = client.post(
        "/api/chat",
        json={
            "session_id": "ctx-pwd",
            "language": "en",
            "message": "Show schemes for persons with disabilities",
            "profile": {"age": 30, "gender": "male"},
        },
    )
    assert res_pwd.status_code == 200
    bpwd = res_pwd.get_json()
    assert bpwd["search_context"]["requested_group"] == "pwd"
    assert [s["slug"] for s in bpwd["matched_schemes"]] == ["nsap-social-assistance"]
    assert "nsap.nic.in" in bpwd["reply"]


def test_past_conversation_retrieval_and_isolation(client):
    # User A discusses PM-KISAN in session-a1
    r1 = client.post(
        "/api/chat",
        json={
            "session_id": "session-a1",
            "client_id": "user-a",
            "language": "en",
            "message": "I am a 40 year old farmer. Tell me about PM Kisan.",
        },
    )
    assert r1.status_code == 200

    # User A starts a fresh session-a2 and asks a normal unrelated question -> past chat NOT mixed in
    r_unrelated = client.post(
        "/api/chat",
        json={
            "session_id": "session-a2",
            "client_id": "user-a",
            "language": "en",
            "message": "Tell me about PM Surya Ghar.",
        },
    )
    assert r_unrelated.status_code == 200
    assert r_unrelated.get_json()["search_context"]["past_context_used"]["referenced"] is False
    assert r_unrelated.get_json()["matched_schemes"][0]["slug"] == "pm-surya-ghar"

    # User A asks in session-a3: "What did I ask you about the PM Kisan scheme last time?"
    r_past = client.post(
        "/api/chat",
        json={
            "session_id": "session-a3",
            "client_id": "user-a",
            "language": "en",
            "message": "What did I ask you about the PM Kisan scheme last time?",
        },
    )
    assert r_past.status_code == 200
    bp = r_past.get_json()
    assert bp["search_context"]["past_context_used"]["referenced"] is True
    assert bp["search_context"]["past_context_used"]["found"] is True
    assert "session-a1" in bp["search_context"]["past_context_used"]["source_session_ids"]
    assert "pm-kisan" in [s["slug"] for s in bp["matched_schemes"]]

    # User B (different client_id) asks about previous chat -> must NOT leak User A's chat
    r_user_b = client.post(
        "/api/chat",
        json={
            "session_id": "session-b1",
            "client_id": "user-b",
            "language": "en",
            "message": "Continue what we discussed earlier.",
        },
    )
    assert r_user_b.status_code == 200
    bb = r_user_b.get_json()
    assert bb["search_context"]["past_context_used"]["referenced"] is True
    assert bb["search_context"]["past_context_used"]["found"] is False
    assert bb["matched_schemes"] == []
    assert "could not find a matching previous conversation" in bb["reply"].lower()
