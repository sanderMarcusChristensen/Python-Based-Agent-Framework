import logging
from pathlib import Path

from ._common import resolve_in_workspace

def register_file_read_tools(mcp, workspace_dir: Path) -> None:
    @mcp.tool()
    def read_workspace_file_excerpt(
        relative_path: str,
        start_line: int = 1,
        end_line: int = 200,
        max_bytes: int = 200_000,
    ) -> dict:
        logging.info(f"[read_workspace_file_excerpt] path={relative_path!r} start={start_line} end={end_line} max_bytes={max_bytes}")

        if start_line < 1:
            raise ValueError("start_line must be >= 1")
        if end_line < start_line:
            raise ValueError("end_line must be >= start_line")
        if max_bytes < 1:
            raise ValueError("max_bytes must be >= 1")

        p = resolve_in_workspace(workspace_dir, relative_path)
        if not p.exists():
            raise FileNotFoundError(f"File not found: {relative_path}")
        if p.is_dir():
            raise IsADirectoryError(f"Path is a directory, not a file: {relative_path}")

        data = p.read_bytes()
        truncated = False
        if len(data) > max_bytes:
            data = data[:max_bytes]
            truncated = True

        text = data.decode("utf-8", errors="replace")
        lines = text.splitlines()

        start_idx = start_line - 1
        end_idx = min(end_line, len(lines))
        sliced = lines[start_idx:end_idx]

        return {
            "path": relative_path,
            "start_line": start_line,
            "end_line": end_idx,
            "total_lines_returned": len(sliced),
            "truncated": truncated,
            "text": "\n".join(sliced),
        }