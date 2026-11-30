"""SQLite database initialization, seeding, and query helpers."""

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional
from flask import current_app, g

from .seed_data import SCHEMES_SEED_DATA


def get_db(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Return a SQLite connection scoped to the Flask request or given path."""
    if db_path is not None:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

    if "db" not in g:
        conn = sqlite3.connect(current_app.config["DATABASE_PATH"])
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


def close_db(e: Optional[BaseException] = None) -> None:
    """Close request-scoped SQLite connection."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(db_path: str) -> None:
    """Create database tables and seed initial verified & sample scheme records."""
    if db_path != ":memory:":
        Path(db_path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS schemes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                short_name TEXT NOT NULL,
                ministry TEXT NOT NULL,
                category TEXT NOT NULL,
                level TEXT NOT NULL,
                states_eligible_json TEXT NOT NULL,
                verification_status TEXT NOT NULL,
                verification_note TEXT NOT NULL,
                official_url TEXT NOT NULL,
                summary TEXT NOT NULL,
                benefits_json TEXT NOT NULL,
                eligibility_rules_json TEXT NOT NULL,
                documents_json TEXT NOT NULL,
                application_steps_json TEXT NOT NULL,
                translations_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                client_id TEXT DEFAULT '',
                role TEXT NOT NULL,
                language TEXT NOT NULL,
                content TEXT NOT NULL,
                matched_slugs_json TEXT DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_chat_session
            ON chat_messages (session_id, id);
            """
        )
        # Non-destructive migration for existing DBs preserving all chat history
        cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(chat_messages)").fetchall()
        }
        if "client_id" not in cols:
            conn.execute("ALTER TABLE chat_messages ADD COLUMN client_id TEXT DEFAULT ''")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_chat_client ON chat_messages (client_id, session_id, id)"
        )
        seed_schemes(conn)
        conn.commit()
    finally:
        conn.close()


def seed_schemes(conn: sqlite3.Connection) -> None:
    """Upsert curated scheme dataset so updates to seed_data stay synced."""
    for item in SCHEMES_SEED_DATA:
        conn.execute(
            """
            INSERT INTO schemes (
                slug, name, short_name, ministry, category, level,
                states_eligible_json, verification_status, verification_note,
                official_url, summary, benefits_json, eligibility_rules_json,
                documents_json, application_steps_json, translations_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET
                name = excluded.name,
                short_name = excluded.short_name,
                ministry = excluded.ministry,
                category = excluded.category,
                level = excluded.level,
                states_eligible_json = excluded.states_eligible_json,
                verification_status = excluded.verification_status,
                verification_note = excluded.verification_note,
                official_url = excluded.official_url,
                summary = excluded.summary,
                benefits_json = excluded.benefits_json,
                eligibility_rules_json = excluded.eligibility_rules_json,
                documents_json = excluded.documents_json,
                application_steps_json = excluded.application_steps_json,
                translations_json = excluded.translations_json
            """,
            (
                item["slug"],
                item["name"],
                item["short_name"],
                item["ministry"],
                item["category"],
                item["level"],
                json.dumps(item["states_eligible"], ensure_ascii=False),
                item["verification_status"],
                item["verification_note"],
                item["official_url"],
                item["summary"],
                json.dumps(item["benefits"], ensure_ascii=False),
                json.dumps(item["eligibility_rules"], ensure_ascii=False),
                json.dumps(item["documents"], ensure_ascii=False),
                json.dumps(item["application_steps"], ensure_ascii=False),
                json.dumps(item.get("translations", {}), ensure_ascii=False),
            ),
        )


def deserialize_scheme(row: sqlite3.Row, language: str = "en") -> Dict[str, Any]:
    """Convert a SQLite scheme row into a structured API dictionary."""
    translations = json.loads(row["translations_json"])
    localized = translations.get(language, {})
    benefits = json.loads(row["benefits_json"])
    eligibility_rules = json.loads(row["eligibility_rules_json"])
    documents = json.loads(row["documents_json"])
    application_steps = json.loads(row["application_steps_json"])
    return {
        "id": row["id"],
        "slug": row["slug"],
        "name": row["name"],
        "localized_name": localized.get("name", row["name"]),
        "short_name": row["short_name"],
        "ministry": row["ministry"],
        "category": row["category"],
        "level": row["level"],
        "states_eligible": json.loads(row["states_eligible_json"]),
        "verification_status": row["verification_status"],
        "is_sample": row["verification_status"] == "sample_demo",
        "verification_note": row["verification_note"],
        "official_url": row["official_url"],
        "summary": row["summary"],
        "localized_summary": localized.get("summary", row["summary"]),
        "benefits": benefits,
        "localized_benefits": localized.get("benefits", benefits),
        "eligibility_rules": eligibility_rules,
        "localized_criteria": localized.get(
            "criteria_list", eligibility_rules.get("criteria_list", [])
        ),
        "documents": documents,
        "localized_documents": localized.get("documents", documents),
        "application_steps": application_steps,
        "localized_application_steps": localized.get(
            "application_steps", application_steps
        ),
        "translations": translations,
    }


def list_schemes(
    conn: sqlite3.Connection,
    language: str = "en",
    category: Optional[str] = None,
    search: Optional[str] = None,
    include_samples: bool = True,
) -> List[Dict[str, Any]]:
    """Fetch schemes filtered optionally by category, search term, or sample flag."""
    query = "SELECT * FROM schemes WHERE 1=1"
    params: List[Any] = []

    if category and category.lower() != "all":
        query += " AND LOWER(category) = LOWER(?)"
        params.append(category.strip())

    if not include_samples:
        query += " AND verification_status != 'sample_demo'"

    if search:
        like = f"%{search.strip()}%"
        query += (
            " AND (name LIKE ? OR short_name LIKE ? OR summary LIKE ? OR category LIKE ? "
            "OR ministry LIKE ? OR eligibility_rules_json LIKE ? OR benefits_json LIKE ? "
            "OR documents_json LIKE ? OR translations_json LIKE ?)"
        )
        params.extend([like, like, like, like, like, like, like, like, like])

    query += " ORDER BY CASE WHEN verification_status = 'verified_central' THEN 0 ELSE 1 END, id ASC"
    rows = conn.execute(query, params).fetchall()
    return [deserialize_scheme(row, language=language) for row in rows]


def get_scheme_by_slug(
    conn: sqlite3.Connection, slug: str, language: str = "en"
) -> Optional[Dict[str, Any]]:
    """Fetch a single scheme by its slug."""
    row = conn.execute("SELECT * FROM schemes WHERE slug = ?", (slug,)).fetchone()
    if row is None:
        return None
    return deserialize_scheme(row, language=language)


def save_chat_message(
    conn: sqlite3.Connection,
    session_id: str,
    role: str,
    language: str,
    content: str,
    matched_slugs: Optional[List[str]] = None,
    client_id: str = "",
) -> None:
    """Persist a chat turn in SQLite."""
    conn.execute(
        """
        INSERT INTO chat_messages (session_id, client_id, role, language, content, matched_slugs_json)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            session_id,
            (client_id or "").strip()[:80],
            role,
            language,
            content,
            json.dumps(matched_slugs or []),
        ),
    )
    conn.commit()


def get_chat_history(
    conn: sqlite3.Connection, session_id: str, limit: int = 12
) -> List[Dict[str, Any]]:
    """Retrieve recent chat messages for a session in chronological order."""
    rows = conn.execute(
        """
        SELECT id, session_id, client_id, role, language, content, matched_slugs_json, created_at
        FROM chat_messages
        WHERE session_id = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (session_id, limit),
    ).fetchall()
    history = [
        {
            "id": row["id"],
            "role": row["role"],
            "language": row["language"],
            "content": row["content"],
            "matched_slugs": json.loads(row["matched_slugs_json"] or "[]"),
            "created_at": row["created_at"],
        }
        for row in reversed(rows)
    ]
    return history


def list_chat_sessions(
    conn: sqlite3.Connection, limit: int = 25, client_id: str = ""
) -> List[Dict[str, Any]]:
    """List persisted chat sessions ordered by most recent message activity."""
    clean_client = (client_id or "").strip()[:80]
    where_clause = ""
    params: List[Any] = []
    if clean_client:
        where_clause = "WHERE (client_id = ? OR client_id = '' OR client_id IS NULL)"
        params.append(clean_client)
    params.append(limit)

    rows = conn.execute(
        f"""
        SELECT
            s.session_id,
            s.message_count,
            last_msg.content AS latest_message,
            last_msg.language AS language,
            last_msg.created_at AS updated_at,
            COALESCE(first_user.content, last_msg.content) AS title
        FROM (
            SELECT
                session_id,
                COUNT(*) AS message_count,
                MAX(id) AS last_id,
                MIN(CASE WHEN role = 'user' THEN id END) AS first_user_id
            FROM chat_messages
            {where_clause}
            GROUP BY session_id
        ) s
        JOIN chat_messages last_msg ON last_msg.id = s.last_id
        LEFT JOIN chat_messages first_user ON first_user.id = s.first_user_id
        ORDER BY s.last_id DESC
        LIMIT ?
        """,
        params,
    ).fetchall()

    sessions = []
    for row in rows:
        raw_title = (row["title"] or "").strip().replace("\n", " ")
        raw_latest = (row["latest_message"] or "").strip().replace("\n", " ")
        sessions.append(
            {
                "session_id": row["session_id"],
                "title": raw_title[:60] + ("…" if len(raw_title) > 60 else ""),
                "latest_message": raw_latest[:90] + ("…" if len(raw_latest) > 90 else ""),
                "language": row["language"],
                "message_count": row["message_count"],
                "updated_at": row["updated_at"],
            }
        )
    return sessions


_GENERIC_STOPWORDS = {
    "what", "did", "ask", "you", "about", "the", "scheme", "last", "time",
    "previous", "chat", "earlier", "before", "continue", "discussed", "mentioned",
    "shared", "details", "use", "tell", "from", "with", "that", "this", "have",
    "which", "schemes", "conversation", "talked", "said", "please", "can", "for",
    "my", "our", "remember", "history", "again", "give", "show", "me", "and",
    "గత", "సంభాషణ", "చాట్", "ముందు", "కొనసాగించు", "కొనసాగించండి", "వివరాలు", "చెప్పండి",
    "पिछली", "बातचीत", "चैट", "पहले", "बताया", "जारी", "रखें", "विवरण", "साझा", "पिछले",
    "முந்தைய", "உரையாடல்", "தொடரவும்", "ಹಿಂದಿನ", "ಸಂಭಾಷಣೆ", "ಮುಂದುವರಿಸಿ", "മുൻ", "സംഭാഷണം", "തുടരുക",
}


def search_relevant_past_sessions(
    conn: sqlite3.Connection,
    current_session_id: str,
    query_text: str,
    client_id: str = "",
    limit: int = 2,
) -> List[Dict[str, Any]]:
    """Retrieve only relevant prior conversations for the user without loading the entire DB."""
    clean_client = (client_id or "").strip()[:80]
    if clean_client:
        sess_rows = conn.execute(
            """
            SELECT session_id, MAX(id) AS last_id
            FROM chat_messages
            WHERE session_id != ? AND client_id = ?
            GROUP BY session_id
            ORDER BY last_id DESC
            LIMIT 20
            """,
            (current_session_id, clean_client),
        ).fetchall()
    else:
        sess_rows = conn.execute(
            """
            SELECT session_id, MAX(id) AS last_id
            FROM chat_messages
            WHERE session_id != ?
            GROUP BY session_id
            ORDER BY last_id DESC
            LIMIT 20
            """,
            (current_session_id,),
        ).fetchall()

    if not sess_rows:
        return []

    raw_tokens = [
        tok.strip(".,?!\"'()[]")
        for tok in query_text.lower().split()
    ]
    topic_tokens = [
        t for t in raw_tokens
        if len(t) >= 3 and t not in _GENERIC_STOPWORDS
    ]

    candidates: List[Dict[str, Any]] = []
    for recency_idx, srow in enumerate(sess_rows):
        sid = srow["session_id"]
        msgs = get_chat_history(conn, sid, limit=6)
        if not msgs:
            continue
        combined_text = " ".join(m["content"] for m in msgs).lower()
        slug_text = " ".join(" ".join(m.get("matched_slugs", [])) for m in msgs).lower()
        haystack = f"{combined_text} {slug_text}"

        token_hits = sum(1 for tok in topic_tokens if tok in haystack)
        if topic_tokens and token_hits == 0:
            # Specific topic requested (e.g., "PM Kisan" or "Surya Ghar"), skip unrelated chats
            continue

        score = (token_hits * 10) + max(0, 10 - recency_idx)
        candidates.append(
            {
                "session_id": sid,
                "score": score,
                "messages": [
                    {
                        "role": m["role"],
                        "content": m["content"][:400],
                        "matched_slugs": m.get("matched_slugs", []),
                        "created_at": m.get("created_at"),
                    }
                    for m in msgs[-4:]
                ],
            }
        )

    candidates.sort(key=lambda c: -c["score"])
    return candidates[:limit]

