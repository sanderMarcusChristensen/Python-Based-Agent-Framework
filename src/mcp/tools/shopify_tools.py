# src/mcp/tools/shopify_tools.py
import logging
from pathlib import Path

from ._common import resolve_in_workspace

def register_shopify_tools(mcp, workspace_dir: Path) -> None:
    @mcp.tool()
    def list_repo_context(relative_dir: str, max_examples: int = 30) -> dict:
        logging.info(f"[list_repo_context] relative_dir={relative_dir!r} max_examples={max_examples}")

        if not relative_dir or not relative_dir.strip():
            raise ValueError("relative_dir is required (example: shopify_themes/momkind/theme)")
        if max_examples < 1:
            raise ValueError("max_examples must be >= 1")

        base = resolve_in_workspace(workspace_dir, relative_dir)
        if not base.exists():
            raise FileNotFoundError(f"Directory not found: {relative_dir}")
        if not base.is_dir():
            raise NotADirectoryError(f"Not a directory: {relative_dir}")

        folders = ["layout", "config", "sections", "snippets", "templates", "assets", "locales"]
        counts = {}
        samples = {}

        for f in folders:
            p = base / f
            if p.exists() and p.is_dir():
                files = [x.name for x in p.iterdir() if x.is_file()]
                counts[f] = len(files)
                samples[f] = sorted(files)[:max_examples]
            else:
                counts[f] = 0
                samples[f] = []

        important = {}
        candidates = [
            "layout/theme.liquid",
            "layout/password.liquid",
            "config/settings_schema.json",
            "config/settings_data.json",
            "assets/theme.js",
            "assets/theme.css",
            "assets/sections.js",
            "assets/vendor.min.js",
        ]
        for rel in candidates:
            important[rel] = (base / rel).exists()

        entrypoints = [k for k, exists in important.items() if exists and (k.endswith(".liquid") or k.startswith("assets/"))]

        return {
            "root": relative_dir,
            "type": "shopify_theme_context",
            "important_files": important,
            "entrypoints": entrypoints,
            "folder_counts": counts,
            "folder_samples": samples,
        }