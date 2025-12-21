import logging
from pathlib import Path

from ._common import resolve_in_workspace

def register_fs_tree_tools(mcp, workspace_dir: Path) -> None:
    @mcp.tool()
    def inspect_workspace_tree(relative_dir: str = "", max_depth: int = 3, max_entries: int = 400) -> dict:
        logging.info(f"[inspect_workspace_tree] relative_dir={relative_dir!r} max_depth={max_depth} max_entries={max_entries}")

        if max_depth < 0:
            raise ValueError("max_depth must be >= 0")
        if max_entries < 1:
            raise ValueError("max_entries must be >= 1")

        base = resolve_in_workspace(workspace_dir, relative_dir or ".")
        if not base.exists():
            raise FileNotFoundError(f"Directory not found: {relative_dir}")
        if not base.is_dir():
            raise NotADirectoryError(f"Not a directory: {relative_dir}")

        lines: list[str] = []
        count = 0
        truncated = False

        def walk(dir_path: Path, depth: int, prefix: str) -> None:
            nonlocal count, truncated
            if count >= max_entries:
                truncated = True
                return
            if depth > max_depth:
                return

            entries = sorted(dir_path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
            for p in entries:
                if count >= max_entries:
                    truncated = True
                    return

                lines.append(prefix + p.name + ("/" if p.is_dir() else ""))
                count += 1

                if p.is_dir():
                    walk(p, depth + 1, prefix + "  ")

        walk(base, 0, "")

        return {"root": relative_dir or ".", "lines": lines, "truncated": truncated}