
from pathlib import Path

from app.agent.schemas import FilePlan
from app.utils.path_validator import validate_path


MAX_ITEMS = 100


def create_files(
    root: Path,
    plan: FilePlan
) -> list[str]:

    root = root.resolve(strict=True)

    directories = list(dict.fromkeys(plan.directories))
    files = list(dict.fromkeys(plan.files))

    if len(directories) + len(files) > MAX_ITEMS:
        raise ValueError("Maximum 100 items allowed per request.")

    # Validate all requested paths before creating anything.
    validated_directories = [
        validate_path(root, item)
        for item in directories
    ]

    validated_files = [
        validate_path(root, item)
        for item in files
    ]

    # A path cannot be both a file and a directory.
    if set(validated_directories) & set(validated_files):
        raise ValueError(
            "Same path cannot be both a file and a folder."
        )

    # Check existing paths and parent conflicts.
    for directory in validated_directories:
        if directory.exists() and not directory.is_dir():
            raise ValueError(
                f"Folder path already exists as a file: {directory}"
            )

    for file in validated_files:
        if file.exists():
            raise FileExistsError(
                f"File or folder already exists: {file}"
            )

        parent = file.parent

        if parent.exists() and not parent.is_dir():
            raise ValueError(
                f"Parent path is not a folder: {parent}"
            )

    created = []

    # Create requested directories.
    for directory in validated_directories:

        # Revalidate immediately before filesystem changes.
        directory = validate_path(
            root,
            directory.relative_to(root).as_posix()
        )

        directory.mkdir(parents=True, exist_ok=True)

        created.append(
            f"Folder: {directory.relative_to(root)}"
        )

    # Create files without overwriting existing files.
    for file in validated_files:

        relative = file.relative_to(root).as_posix()

        file = validate_path(root, relative)

        file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Exclusive creation: fails if the file already exists.
        with file.open("x", encoding="utf-8"):
            pass

        created.append(
            f"File: {file.relative_to(root)}"
        )

    return created
