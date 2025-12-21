from pathlib import Path

from ._common import resolve_in_workspace

def register_search_tools(mcp, workspace_dir: Path) -> None:
    @mcp.tool()
    def search_workspace_text(
        query: str,
        relative_dir: str = "",
        file_glob: str = "*",
        max_results: int = 50,
        context_lines: int = 1,
        max_file_bytes: int = 400_000,
    ) -> dict:
        if not query or not query.strip():
            raise ValueError("query is required")
        if max_results < 1:
            raise ValueError("max_results must be >= 1")
        if context_lines < 0:
            raise ValueError("context_lines must be >= 0")
        if max_file_bytes < 1:
            raise ValueError("max_file_bytes must be >= 1")

        base = resolve_in_workspace(workspace_dir, relative_dir or ".")
        if not base.exists():
            raise FileNotFoundError(f"Directory not found: {relative_dir}")
        if not base.is_dir():
            raise NotADirectoryError(f"Not a directory: {relative_dir}")

        q = query.lower()
        results: list[dict] = []
        truncated = False

        for path in base.rglob(file_glob):
            if len(results) >= max_results:
                truncated = True
                break
            if path.is_dir():
                continue
            if path.stat().st_size > max_file_bytes:
                continue

            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue

            lines = text.splitlines()
            for i, line in enumerate(lines, start=1):
                if len(results) >= max_results:
                    truncated = True
                    break
                if q in line.lower():
                    start = max(1, i - context_lines)
                    end = min(len(lines), i + context_lines)

                    preview = []
                    for ln in range(start, end + 1):
                        prefix = ">" if ln == i else " "
                        preview.append(f"{prefix} {ln}: {lines[ln - 1]}")

                    results.append(
                        {"path": str(path.relative_to(workspace_dir)), "line": i, "preview": "\n".join(preview)}
                    )

        return {"query": query, "root": relative_dir or ".", "results": results, "truncated": truncated}

    @mcp.tool()
    def find_workspace_paths(
        relative_dir: str = "",
        file_glob: str = "*",
        max_results: int = 500,
        include_dirs: bool = False,
    ) -> dict:
        if max_results < 1:
            raise ValueError("max_results must be >= 1")

        base = resolve_in_workspace(workspace_dir, relative_dir or ".")
        if not base.exists():
            raise FileNotFoundError(f"Directory not found: {relative_dir}")
        if not base.is_dir():
            raise NotADirectoryError(f"Not a directory: {relative_dir}")

        paths: list[str] = []
        truncated = False

        for p in base.glob(file_glob):
            if len(paths) >= max_results:
                truncated = True
                break
            if p.is_dir() and not include_dirs:
                continue
            paths.append(str(p.resolve().relative_to(workspace_dir)))

        paths.sort()
        return {"root": relative_dir or ".", "pattern": file_glob, "paths": paths, "truncated": truncated}