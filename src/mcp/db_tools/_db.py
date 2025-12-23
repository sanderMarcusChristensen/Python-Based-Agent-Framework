# src/mcp/db_tools/_db.py
import os
import logging
import psycopg
from psycopg.rows import dict_row

logger = logging.getLogger(__name__)

DEFAULT_SNIPPET_CHARS = 120
MAX_LIMIT = 50


def db_url() -> str:
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    return url


def get_conn():
    return psycopg.connect(
        db_url(),
        autocommit=True,
        row_factory=dict_row,
    )


def make_snippet(content: str, needle: str, max_chars: int = DEFAULT_SNIPPET_CHARS) -> str:
    if not content:
        return ""

    if not needle:
        return content[:max_chars]

    low = content.lower()
    n = needle.lower()
    idx = low.find(n)

    if idx == -1:
        return content[:max_chars]

    half = max_chars // 2
    start = max(0, idx - half)
    end = min(len(content), idx + len(needle) + half)

    snippet = content[start:end].replace("\n", " ").strip()
    if start > 0:
        snippet = "…" + snippet
    if end < len(content):
        snippet = snippet + "…"

    return snippet