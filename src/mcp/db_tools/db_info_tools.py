import os
import json
import logging
from typing import Any, Dict, List, Optional

import psycopg
from psycopg.rows import dict_row

logger = logging.getLogger(__name__)
MAX_LIMIT = 200


def _db_url() -> str:
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    return url


def register_db_info_tools(mcp, workspace_dir=None) -> None:
    """
    DB info tools (listing accounts, hashes, etc.)
    workspace_dir is accepted to match signature with other tool packs.
    """

    @mcp.tool()
    def db_list_accounts(source: Optional[str] = None, limit: int = 50) -> str:
        """
        List accounts (store/repo) present in documents table, optionally filtered by source.
        Returns JSON as text.
        """
        if source and source not in ("shopify", "github"):
            raise ValueError("source must be 'shopify' or 'github'")

        lim = max(1, min(int(limit or 50), MAX_LIMIT))

        conditions = []
        params: Dict[str, Any] = {"limit": lim}
        if source:
            conditions.append("source = %(source)s")
            params["source"] = source

        where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""

        sql = f"""
        SELECT source, account, COUNT(*)::int AS file_count, MAX(updated_at) AS last_updated
        FROM documents
        {where_sql}
        GROUP BY source, account
        ORDER BY file_count DESC, account ASC
        LIMIT %(limit)s;
        """

        logger.info("[db_list_accounts] source=%r limit=%s", source, lim)

        with psycopg.connect(_db_url(), autocommit=True, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()

        results: List[Dict[str, Any]] = []
        for r in rows:
            results.append(
                {
                    "source": r.get("source"),
                    "account": r.get("account"),
                    "file_count": r.get("file_count"),
                    "last_updated": (r.get("last_updated").isoformat() if r.get("last_updated") else None),
                }
            )

        return json.dumps(
            {"source": source, "count": len(results), "results": results},
            ensure_ascii=False,
            indent=2,
        )

    @mcp.tool()
    def db_get_hash(source: str, account: str, path: str) -> str:
        """
        Get content_hash + updated_at for one document (no file content).
        Returns JSON as text.
        """
        if source not in ("shopify", "github"):
            raise ValueError("source must be 'shopify' or 'github'")

        sql = """
        SELECT source, account, path, content_hash, updated_at
        FROM documents
        WHERE source = %(source)s AND account = %(account)s AND path = %(path)s
        LIMIT 1;
        """

        params = {"source": source, "account": account, "path": path}

        logger.info("[db_get_hash] source=%r account=%r path=%r", source, account, path)

        with psycopg.connect(_db_url(), autocommit=True, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                row = cur.fetchone()

        if not row:
            return json.dumps(
                {"found": False, "source": source, "account": account, "path": path},
                ensure_ascii=False,
                indent=2,
            )

        return json.dumps(
            {
                "found": True,
                "source": row.get("source"),
                "account": row.get("account"),
                "path": row.get("path"),
                "content_hash": row.get("content_hash"),
                "updated_at": (row.get("updated_at").isoformat() if row.get("updated_at") else None),
            },
            ensure_ascii=False,
            indent=2,
        )   
    @mcp.tool()
    def db_verify_canary(
        query: str,
        expected: str,
        source: Optional[str] = None,
        account: Optional[str] = None,
        path: Optional[str] = None,
        limit: int = 20,
    ) -> str:
        if not query:
            raise ValueError("query is required")
        if not expected:
            raise ValueError("expected is required")
        if source and source not in ("shopify", "github"):
            raise ValueError("source must be 'shopify' or 'github'")

        lim = max(1, min(int(limit or 20), 200))

        where: List[str] = ["content ILIKE %s", "content ILIKE %s"]
        params: List[Any] = [f"%{query}%", f"%{expected}%"]

        if source:
            where.append("source = %s")
            params.append(source)

        if account:
            where.append("account = %s")
            params.append(account)

        if path:
            where.append("path = %s")
            params.append(path)

        sql = f"""
        SELECT source, account, path, content_hash, updated_at
        FROM documents
        WHERE {' AND '.join(where)}
        ORDER BY updated_at DESC
        LIMIT %s;
        """
        params.append(lim)

        logger.info(
            "[db_verify_canary] query=%r expected=%r source=%r account=%r path=%r limit=%s",
            query, expected, source, account, path, lim
        )

        with psycopg.connect(_db_url(), autocommit=True, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()

        matches: List[Dict[str, Any]] = []
        for r in rows:
            matches.append(
                {
                    "source": r.get("source"),
                    "account": r.get("account"),
                    "path": r.get("path"),
                    "content_hash": r.get("content_hash"),
                    "updated_at": (r.get("updated_at").isoformat() if r.get("updated_at") else None),
                }
            )

        return json.dumps(
            {
                "ok": len(matches) > 0,
                "query": query,
                "expected": expected,
                "filters": {"source": source, "account": account, "path": path},
                "match_count": len(matches),
                "matches": matches,
            },
            ensure_ascii=False,
            indent=2,
        )