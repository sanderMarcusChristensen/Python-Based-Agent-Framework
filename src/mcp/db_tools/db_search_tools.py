import os
import json
import logging
from typing import Any, Dict, List, Optional

import psycopg
from psycopg.rows import dict_row

logger = logging.getLogger(__name__)

DEFAULT_SNIPPET_CHARS = 120
MAX_LIMIT = 50


def _db_url() -> str:
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    return url


def _make_snippet(content: str, needle: str, max_chars: int = DEFAULT_SNIPPET_CHARS) -> str:
    if not content:
        return ""
    if not needle:
        return content[:max_chars]

    hay = content
    low_hay = hay.lower()
    low_need = needle.lower()

    idx = low_hay.find(low_need)
    if idx == -1:
        return hay[:max_chars]

    half = max_chars // 2
    start = max(0, idx - half)
    end = min(len(hay), idx + len(needle) + half)

    snippet = hay[start:end].replace("\n", " ").strip()
    if start > 0:
        snippet = "…" + snippet
    if end < len(hay):
        snippet = snippet + "…"
    return snippet


def register_db_search_tools(mcp, workspace_dir=None) -> None:
    """
    Register database-backed MCP tools.
    """

    @mcp.tool()
    def db_search_text(
        query: str,
        source: Optional[str] = None,
        account: Optional[str] = None,
        path_prefix: Optional[str] = None,
        limit: int = 10,
        snippet_chars: int = DEFAULT_SNIPPET_CHARS,
    ) -> str:

        if not query:
            raise ValueError("query is required")

        if source and source not in ("shopify", "github"):
            raise ValueError("source must be 'shopify' or 'github'")

        lim = max(1, min(int(limit or 10), MAX_LIMIT))
        snippet_chars = max(40, min(int(snippet_chars or DEFAULT_SNIPPET_CHARS), 500))

        where = ["content ILIKE %s"]
        params: List[Any] = [f"%{query}%"]

        if source:
            where.append("source = %s")
            params.append(source)

        if account:
            where.append("account = %s")
            params.append(account)

        if path_prefix:
            where.append("path LIKE %s")
            params.append(path_prefix + "%")

        sql = f"""
        SELECT source, account, path, content, updated_at
        FROM documents
        WHERE {' AND '.join(where)}
        ORDER BY updated_at DESC
        LIMIT %s;
        """
        params.append(lim)

        with psycopg.connect(_db_url(), autocommit=True, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()

        results = []
        for r in rows:
            content = r.get("content") or ""
            results.append(
                {
                    "source": r["source"],
                    "account": r["account"],
                    "path": r["path"],
                    "snippet": _make_snippet(content, query, snippet_chars),
                    "updated_at": r["updated_at"].isoformat() if r["updated_at"] else None,
                }
            )

        return json.dumps(
            {
                "query": query,
                "count": len(results),
                "results": results,
            },
            ensure_ascii=False,
            indent=2,
        )