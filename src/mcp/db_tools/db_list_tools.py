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


def register_db_list_tools(mcp, workspace_dir=None) -> None:
    @mcp.tool()
    def db_list_paths(
        source: Optional[str] = None,
        account: Optional[str] = None,
        path_prefix: Optional[str] = None,
        limit: int = 50,
    ) -> str:
        """
        List document paths from the `documents` table.

        Optional filters:
          - source: 'shopify' | 'github'
          - account: store/repo name
          - path_prefix: only paths starting with this prefix
        """
        if source and source not in ("shopify", "github"):
            raise ValueError("source must be 'shopify' or 'github'")

        lim = max(1, min(int(limit or 50), MAX_LIMIT))

        where: List[str] = []
        params: Dict[str, Any] = {"limit": lim}

        # Only add filters when provided (avoids "unknown type" errors)
        if source:
            where.append("source = %(source)s")
            params["source"] = source

        if account:
            where.append("account = %(account)s")
            params["account"] = account

        if path_prefix:
            where.append("path LIKE %(path_prefix)s")
            params["path_prefix"] = f"{path_prefix}%"

        where_sql = f"WHERE {' AND '.join(where)}" if where else ""

        sql = f"""
        SELECT source, account, path, updated_at
        FROM documents
        {where_sql}
        ORDER BY path ASC
        LIMIT %(limit)s;
        """

        logger.info(
            "[db_list_paths] source=%r account=%r path_prefix=%r limit=%s",
            source, account, path_prefix, lim
        )

        with psycopg.connect(_db_url(), autocommit=True, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()

        # Make output JSON-safe (dict + isoformat timestamps)
        results: List[Dict[str, Any]] = []
        for r in rows:
            results.append(
                {
                    "source": r.get("source"),
                    "account": r.get("account"),
                    "path": r.get("path"),
                    "updated_at": (r.get("updated_at").isoformat() if r.get("updated_at") else None),
                }
            )

        payload = {
            "filters": {"source": source, "account": account, "path_prefix": path_prefix},
            "count": len(results),
            "results": results,
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)