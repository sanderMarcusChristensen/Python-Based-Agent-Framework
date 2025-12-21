import logging
from pathlib import Path
from datetime import datetime, timezone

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
    @mcp.tool()
    def get_file_metadata(relative_path: str) -> dict:
        """
        Return basic metadata about a file inside workspace.

        Useful for:
        - prioritizing which files to read
        - skipping huge/binary files
        - showing modified time
        """
        logging.info(f"[get_file_metadata] path={relative_path!r}")

        p = resolve_in_workspace(workspace_dir, relative_path)
        if not p.exists():
            raise FileNotFoundError(f"File not found: {relative_path}")
        if p.is_dir():
            raise IsADirectoryError(f"Path is a directory, not a file: {relative_path}")

        st = p.stat()

        # Cheap binary heuristic: look for NUL byte in first 8KB
        head = p.read_bytes()[:8192]
        is_binary = b"\x00" in head

        return {
            "path": relative_path,
            "size_bytes": st.st_size,
            "modified_iso": datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat(),
            "is_binary": is_binary,
            "suffix": p.suffix.lower(),
        }

    @mcp.tool()
    def read_workspace_file_chunks(
        relative_path: str,
        chunk_index: int = 0,
        chunk_size_bytes: int = 80_000,
        max_total_bytes: int = 2_000_000,
    ) -> dict:
        """
        Read a file in byte chunks (stable for large files).

        - chunk_index: 0-based chunk number
        - chunk_size_bytes: bytes per chunk
        - max_total_bytes: hard safety cap for file size we will allow reading
        """
        logging.info(
            f"[read_workspace_file_chunks] path={relative_path!r} chunk_index={chunk_index} chunk_size_bytes={chunk_size_bytes} max_total_bytes={max_total_bytes}"
        )

        if chunk_index < 0:
            raise ValueError("chunk_index must be >= 0")
        if chunk_size_bytes < 1:
            raise ValueError("chunk_size_bytes must be >= 1")
        if max_total_bytes < 1:
            raise ValueError("max_total_bytes must be >= 1")

        p = resolve_in_workspace(workspace_dir, relative_path)
        if not p.exists():
            raise FileNotFoundError(f"File not found: {relative_path}")
        if p.is_dir():
            raise IsADirectoryError(f"Path is a directory, not a file: {relative_path}")

        size = p.stat().st_size
        if size > max_total_bytes:
            raise ValueError(f"File too large to chunk-read safely (size={size} > max_total_bytes={max_total_bytes}).")

        start = chunk_index * chunk_size_bytes
        if start >= size:
            return {
                "path": relative_path,
                "chunk_index": chunk_index,
                "chunk_size_bytes": chunk_size_bytes,
                "file_size_bytes": size,
                "start_offset": start,
                "end_offset": start,
                "is_last_chunk": True,
                "text": "",
            }

        end = min(size, start + chunk_size_bytes)
        data = p.read_bytes()[start:end]
        text = data.decode("utf-8", errors="replace")

        return {
            "path": relative_path,
            "chunk_index": chunk_index,
            "chunk_size_bytes": chunk_size_bytes,
            "file_size_bytes": size,
            "start_offset": start,
            "end_offset": end,
            "is_last_chunk": end >= size,
            "text": text,
        }