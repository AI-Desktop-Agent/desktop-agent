from pathlib import Path

AVAILABLE_PATHS = (
    Path(r"C:\Users\Manpreet Singh\OneDrive\Desktop\desktop agent test dir"),
)

def is_path_valid(path: Path, operation: str) -> bool:
    """Return whether a path is within an available directory."""
    if (
        not isinstance(path, Path)
        or not isinstance(operation, str)
        or not operation.strip()
    ):
        return False

    candidate = path.expanduser().resolve(strict=False)
    for available_path in AVAILABLE_PATHS:
        allowed_root = available_path.expanduser().resolve(strict=False)
        try:
            candidate.relative_to(allowed_root)
        except ValueError:
            continue
        return True

    return False