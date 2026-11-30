"""Flask REST API routes for Scheme Saathi AI."""

from typing import Any, Dict
from flask import Blueprint, current_app, jsonify, request

from .db import (
    get_chat_history,
    get_db,
    get_scheme_by_slug,
    list_chat_sessions,
    list_schemes,
    save_chat_message,
    search_relevant_past_sessions,
)
from .eligibility import discover_schemes, evaluate_scheme_eligibility
from .llm_service import detect_past_conversation_reference, generate_assistant_response
from .seed_data import SUPPORTED_LANGUAGES

api_bp = Blueprint("api", __name__, url_prefix="/api")

VALID_LANG_CODES = {lang["code"] for lang in SUPPORTED_LANGUAGES}


def _clean_lang(raw_lang: Any) -> str:
    code = str(raw_lang or "en").strip().lower()
    return code if code in VALID_LANG_CODES else "en"


@api_bp.get("/health")
def health_check():
    """Return backend health and LLM configuration status (without exposing secrets)."""
    db = get_db()
    scheme_count = db.execute("SELECT COUNT(*) FROM schemes").fetchone()[0]
    llm_configured = bool(str(current_app.config.get("LLM_API_KEY") or "").strip())
    return jsonify(
        {
            "status": "ok",
            "schemes_loaded": scheme_count,
            "llm_configured": llm_configured,
            "llm_provider": current_app.config.get("LLM_PROVIDER") if llm_configured else "grounded_local",
            "llm_model": current_app.config.get("LLM_MODEL") if llm_configured else "deterministic-sqlite-rag",
        }
    )


@api_bp.get("/languages")
def get_languages():
    """Return supported Indian languages and BCP-47 speech codes."""
    return jsonify({"languages": SUPPORTED_LANGUAGES})


@api_bp.get("/schemes")
def get_schemes():
    """List schemes with optional category, search, language, and sample filter."""
    lang = _clean_lang(request.args.get("lang"))
    category = request.args.get("category")
    search = request.args.get("search")
    include_samples = request.args.get("include_samples", "true").lower() != "false"

    db = get_db()
    schemes = list_schemes(
        db,
        language=lang,
        category=category,
        search=search,
        include_samples=include_samples,
    )
    return jsonify({"schemes": schemes, "count": len(schemes), "language": lang})


@api_bp.get("/schemes/<slug>")
def get_scheme_detail(slug: str):
    """Fetch complete details for a single scheme."""
    lang = _clean_lang(request.args.get("lang"))
    db = get_db()
    scheme = get_scheme_by_slug(db, slug, language=lang)
    if scheme is None:
        return jsonify({"error": f"Scheme '{slug}' not found"}), 404
    return jsonify({"scheme": scheme})


@api_bp.post("/discover")
def discover_schemes_endpoint():
    """Discover and rank schemes matching citizen profile or general scheme search mode."""
    payload: Dict[str, Any] = request.get_json(silent=True) or {}
    lang = _clean_lang(payload.get("language"))
    search = (payload.get("search") or "").strip()
    search_mode = (payload.get("search_mode") or "profile").strip().lower()
    include_not_eligible = bool(payload.get("include_not_eligible", False))
    include_samples = bool(payload.get("include_samples", True))
    profile = payload.get("profile") or {
        "age": payload.get("age"),
        "occupation": payload.get("occupation"),
        "state": payload.get("state"),
        "rural_urban": payload.get("rural_urban"),
        "gender": payload.get("gender"),
        "annual_income_inr": payload.get("annual_income_inr"),
        "requirement": payload.get("requirement"),
    }

    db = get_db()
    all_schemes = list_schemes(
        db,
        language=lang,
        search=search or None,
        include_samples=include_samples,
    )
    if search_mode == "general":
        # In General Search Mode, return all matching schemes without profile disqualification
        for scheme in all_schemes:
            scheme["search_context"] = "general_search"
        return jsonify(
            {
                "schemes": all_schemes,
                "count": len(all_schemes),
                "profile": profile,
                "search_mode": "general",
            }
        )

    matched = discover_schemes(all_schemes, profile, include_not_eligible=include_not_eligible)
    for scheme in matched:
        scheme["search_context"] = "my_profile"
    return jsonify(
        {
            "schemes": matched,
            "count": len(matched),
            "profile": profile,
            "search_mode": "profile",
        }
    )


@api_bp.post("/eligibility")
def check_eligibility_endpoint():
    """Evaluate a citizen profile against a specific scheme or all schemes."""
    payload: Dict[str, Any] = request.get_json(silent=True) or {}
    lang = _clean_lang(payload.get("language"))
    slug = payload.get("slug")
    profile = payload.get("profile") or {}

    db = get_db()
    if slug:
        scheme = get_scheme_by_slug(db, slug, language=lang)
        if scheme is None:
            return jsonify({"error": f"Scheme '{slug}' not found"}), 404
        assessment = evaluate_scheme_eligibility(scheme, profile)
        return jsonify({"scheme": scheme, "eligibility_assessment": assessment})

    all_schemes = list_schemes(db, language=lang, include_samples=True)
    evaluated = discover_schemes(all_schemes, profile, include_not_eligible=True)
    return jsonify({"results": evaluated, "count": len(evaluated)})


@api_bp.get("/chat/sessions")
def get_chat_sessions():
    """List persisted chat sessions with previews and timestamps."""
    client_id = (request.args.get("client_id") or "").strip()[:80]
    db = get_db()
    sessions = list_chat_sessions(db, limit=25, client_id=client_id)
    return jsonify({"sessions": sessions, "count": len(sessions)})


@api_bp.get("/chat/<session_id>")
def get_chat_session(session_id: str):
    """Fetch stored chat history for a session, hydrating matched schemes when available."""
    lang = _clean_lang(request.args.get("lang"))
    db = get_db()
    history = get_chat_history(db, session_id, limit=30)
    schemes_by_slug = {
        s["slug"]: s for s in list_schemes(db, language=lang, include_samples=True)
    }
    for msg in history:
        msg["matched_schemes"] = [
            schemes_by_slug[slug]
            for slug in msg.get("matched_slugs", [])
            if slug in schemes_by_slug
        ]
    return jsonify({"session_id": session_id, "messages": history})


@api_bp.post("/chat")
def chat_endpoint():
    """Handle text or voice-transcribed queries and return grounded multilingual guidance."""
    payload: Dict[str, Any] = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Message cannot be empty"}), 400

    session_id = (payload.get("session_id") or "default-session").strip()[:80]
    client_id = (payload.get("client_id") or "").strip()[:80]
    language = _clean_lang(payload.get("language"))
    profile = payload.get("profile") or {}
    use_profile = bool(payload.get("use_profile", False))

    db = get_db()
    history = get_chat_history(db, session_id, limit=10)
    all_schemes = list_schemes(db, language=language, include_samples=True)

    past_referenced = detect_past_conversation_reference(message)
    past_sessions = (
        search_relevant_past_sessions(db, session_id, message, client_id=client_id, limit=2)
        if past_referenced
        else None
    )

    reply_text, matched_schemes, mode, warning, search_context = generate_assistant_response(
        config=current_app.config,
        all_schemes=all_schemes,
        message=message,
        language=language,
        history=history,
        user_profile=profile,
        use_profile=use_profile,
        past_sessions=past_sessions,
        past_referenced=past_referenced,
    )

    matched_slugs = [s["slug"] for s in matched_schemes]
    save_chat_message(db, session_id, "user", language, message, [], client_id=client_id)
    save_chat_message(db, session_id, "assistant", language, reply_text, matched_slugs, client_id=client_id)

    return jsonify(
        {
            "session_id": session_id,
            "language": language,
            "reply": reply_text,
            "matched_schemes": matched_schemes,
            "mode": mode,
            "warning": warning,
            "search_context": search_context,
        }
    )

