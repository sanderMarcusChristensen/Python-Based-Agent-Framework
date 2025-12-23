# src/mcp/db_tools/read_tools.py
import json
from typing import Optional

from ._db import get_conn


def register_db_read_tools(mcp, workspace_dir=None) -> None:
    @mcp.tool()
    def db_get_document(
        source: str,
        account: str,
        path: str,
    ) -> str:
        if source not in ("shopify", "github"):
            raise ValueError("source must be 'shopify' or 'github'")

        sql = """
        SELECT source, account, path, content, content_hash, meta_json, updated_at
        FROM documents
        WHERE source = %s AND account = %s AND path = %s
        LIMIT 1
        """

        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (source, account, path))
                row = cur.fetchone()

        if not row:
            return json.dumps({"found": False})

        return json.dumps(
            {
                "found": True,
                "source": row["source"],
                "account": row["account"],
                "path": row["path"],
                "content": row["content"],
                "content_hash": row["content_hash"],
                "meta": row["meta_json"],
                "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
            },
            ensure_ascii=False,
            indent=2,
        )