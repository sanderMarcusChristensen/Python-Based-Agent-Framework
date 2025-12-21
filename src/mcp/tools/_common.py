from pathlib import Path

def resolve_in_workspace(workspace_dir: Path, relative_path: str) -> Path:
    """
    Resolve a path inside workspace and block path traversal.
    """
    p = (workspace_dir / relative_path).resolve()
    try:
        p.relative_to(workspace_dir)
    except ValueError:
        raise ValueError("Access outside of workspace directory is not allowed.")
    return p