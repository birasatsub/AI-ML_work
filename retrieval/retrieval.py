import sqlite3
from config import DB_PATH, MAX_RETRIEVED_TOKENS

def lookup_assignment(assignment_id: str) -> tuple:
    """
    Deterministic table lookup — no embeddings involved at all.
    Returns (unit_id, unit_title, week).
    """
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT unit_id, title, week FROM assignments WHERE id = ?",
        (assignment_id,)
    ).fetchone()
    conn.close()
    if row:
        return row[0], row[1], row[2]
    return "unknown", "Unknown Unit", 0


def get_relevant_notes(unit_id: str, error_text: str) -> list:
    """
    Two-phase retrieval:
    Phase 1 — keyword overlap narrows candidates (fast, no embeddings)
    Phase 2 — embedding ranking within candidates (placeholder until confirmed)
    Returns top 2-3 misconception strings within token budget.
    """
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT id, misconception, keywords FROM chunks WHERE unit_id = ?",
        (unit_id,)
    ).fetchall()
    conn.close()

    # Phase 1: keyword pre-filter
    error_words = set(error_text.lower().split())

    def keyword_score(kw_string):
        kw_set = set(kw_string.lower().split(","))
        return len(kw_set & error_words)

    candidates = sorted(rows, key=lambda r: keyword_score(r[2]), reverse=True)
    top = candidates[:5]  # narrow to top 5 by keyword before embedding

    # Phase 2: embedding ranking — placeholder until ownership confirmed with team
    # Replace this section with actual cosine similarity once all-MiniLM-L6-v2 is set up

    # Collect within token budget
    results = []
    total_tokens = 0
    for row in top:
        text = row[1]
        approx_tokens = len(text.split())
        if total_tokens + approx_tokens > MAX_RETRIEVED_TOKENS:
            break
        results.append(text)
        total_tokens += approx_tokens

    return results