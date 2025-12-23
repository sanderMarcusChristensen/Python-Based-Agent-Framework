# src/mcp/db_tools/list_tools.py
import json
from typing import Optional

from ._db import get_conn, MAX_LIMIT


def register_db_list_tools(mcp, workspace_dir=None) -> None:
    @mcp.tool()
    def db_list_paths(
        source: Optional[str] = None,
        account: Optional[str] = None,
        path_prefix: Optional[str] = None,
        limit: int = 50,
    ) -> str:
        if source and source not in ("shopify", "github"):
            raise ValueError("source must be 'shopify' or 'github'")

        limit = max(1, min(limit, MAX_LIMIT))

        sql = """
        SELECT source, account, path
        FROM documents
        WHERE (%(source)s IS NULL OR source = %(source)s)
          AND (%(account)s IS NULL OR account = %(account)s)
          AND (%(path_prefix)s IS NULL OR path LIKE %(path_prefix)s)
        ORDER BY path
        LIMIT %(limit)s
        """

        params = {
            "source": source,
            "account": account,
            "path_prefix": f"{path_prefix}%" if path_prefix else None,
            "limit": limit,
        }

        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()

        return json.dumps(
            {
                "count": len(rows),
                "paths": [
                    {
                        "source": r["source"],
                        "account": r["account"],
                        "path": r["path"],
                    }
                    for r in rows
                ],
            },
            ensure_ascii=False,
            indent=2,
        )