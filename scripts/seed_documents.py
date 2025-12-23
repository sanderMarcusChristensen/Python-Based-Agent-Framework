import os
import json
import hashlib
from pathlib import Path

try:
    import psycopg
    PSYCOPG_V3 = True
except Exception:
    PSYCOPG_V3 = False
    import psycopg2


WORKSPACE_DIR = Path(os.getenv("WORKSPACE_DIR", "workspace")).resolve()
FIXTURES_DIR = WORKSPACE_DIR / "fixtures"

SHOPIFY_DIR = FIXTURES_DIR / "shopify_themes"
GITHUB_DIR = FIXTURES_DIR / "github_code"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def guess_language(path: Path) -> str:
    return {
        ".liquid": "liquid",
        ".json": "json",
        ".js": "javascript",
        ".css": "css",
        ".md": "markdown",
        ".py": "python",
        ".yml": "yaml",
        ".yaml": "yaml",
        ".txt": "text",
    }.get(path.suffix.lower(), "text")


def iter_files(root: Path):
    if not root.exists():
        return
    for p in root.rglob("*"):
        if p.is_file():
            yield p


def upsert(conn, source, account, path, content, content_hash, meta):
    sql = """
    INSERT INTO documents (
        source,
        account,
        path,
        content,
        content_hash,
        meta_json,
        updated_at
    )
    VALUES (%s, %s, %s, %s, %s, %s::jsonb, now())
    ON CONFLICT (source, account, path)
    DO UPDATE SET
        content = EXCLUDED.content,
        content_hash = EXCLUDED.content_hash,
        meta_json = EXCLUDED.meta_json,
        updated_at = now();
    """

    params = (
        source,
        account,
        path,
        content,
        content_hash,
        json.dumps(meta),
    )

    if PSYCOPG_V3:
        conn.execute(sql, params)
    else:
        cur = conn.cursor()
        cur.execute(sql, params)


def main():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise SystemExit("DATABASE_URL is not set")

    if PSYCOPG_V3:
        conn = psycopg.connect(db_url)
        conn.autocommit = True
        exec_ctx = conn
    else:
        conn = psycopg2.connect(db_url)
        conn.autocommit = True
        exec_ctx = conn

    total = 0

    # Shopify fixtures
    for f in iter_files(SHOPIFY_DIR):
        try:
            account = f.relative_to(SHOPIFY_DIR).parts[0]
        except Exception:
            account = "unknown"

        rel_path = str(f.relative_to(WORKSPACE_DIR)).replace("\\", "/")

        try:
            content = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        meta = {
            "kind": "theme_file",
            "language": guess_language(f),
        }

        upsert(
            exec_ctx,
            "shopify",
            account,
            rel_path,
            content,
            sha256_text(content),
            meta,
        )
        total += 1

    # GitHub fixtures
    for f in iter_files(GITHUB_DIR):
        try:
            account = f.relative_to(GITHUB_DIR).parts[0]
        except Exception:
            account = "unknown"

        rel_path = str(f.relative_to(WORKSPACE_DIR)).replace("\\", "/")

        try:
            content = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        meta = {
            "kind": "repo_file",
            "language": guess_language(f),
        }

        upsert(
            exec_ctx,
            "github",
            account,
            rel_path,
            content,
            sha256_text(content),
            meta,
        )
        total += 1

    if not PSYCOPG_V3:
        conn.close()

    print(f"Seed complete: {total} documents inserted/updated")
    print(f"Workspace: {WORKSPACE_DIR}")


if __name__ == "__main__":
    main()
PY