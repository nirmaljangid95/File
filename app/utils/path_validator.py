
from pathlib import Path, PureWindowsPath


def validate_path(root: Path, relative_path: str) -> Path:

    if not relative_path:
        raise ValueError("Path cannot be empty.")

    if relative_path != relative_path.strip():
        raise ValueError("Invalid whitespace in path.")

    if "\x00" in relative_path:
        raise ValueError("Invalid null character.")

    normalized = relative_path.replace("\\", "/")

    windows_path = PureWindowsPath(relative_path)

    if (
        Path(normalized).is_absolute()
        or windows_path.is_absolute()
        or windows_path.drive
    ):
        raise ValueError("Absolute paths are not allowed.")

    parts = normalized.split("/")

    if any(part in ("", ".", "..") for part in parts):
        raise ValueError("Unsafe path detected.")

    root = root.resolve(strict=True)

    target = root.joinpath(*parts)

    # Resolve existing symbolic links.
    resolved = target.resolve(strict=False)

    try:
        resolved.relative_to(root)
    except ValueError:
        raise ValueError(
            "Path is outside the project workspace."
        )

    return resolved
