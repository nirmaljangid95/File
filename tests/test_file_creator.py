
import pytest

from pathlib import Path

from app.agent.schemas import FilePlan
from app.tools.file_creator import create_files
from app.utils.path_validator import validate_path


def test_create_multiple_files(tmp_path: Path):

    plan = FilePlan(
        directories=[
            "backend",
            "backend/routes"
        ],
        files=[
            "backend/db.js",
            "backend/server.js",
            "backend/routes/user.js",
            "backend/routes/auth.js"
        ]
    )

    results = create_files(tmp_path, plan)

    assert len(results) == 6

    assert (tmp_path / "backend").is_dir()

    assert (tmp_path / "backend/db.js").is_file()

    assert (tmp_path / "backend/server.js").is_file()

    assert (tmp_path / "backend/routes/user.js").is_file()

    assert (tmp_path / "backend/routes/auth.js").is_file()


def test_no_overwrite_existing_file(tmp_path: Path):

    existing_file = tmp_path / "db.js"

    existing_file.write_text(
        "original content",
        encoding="utf-8"
    )

    plan = FilePlan(
        directories=[],
        files=["db.js"]
    )

    with pytest.raises(FileExistsError):
        create_files(tmp_path, plan)

    assert existing_file.read_text(
        encoding="utf-8"
    ) == "original content"


def test_reject_parent_directory_traversal(tmp_path: Path):

    with pytest.raises(ValueError):
        validate_path(tmp_path, "../outside.js")


def test_reject_absolute_paths(tmp_path: Path):

    with pytest.raises(ValueError):
        validate_path(tmp_path, "C:\\outside\\file.js")


def test_create_empty_folder(tmp_path: Path):

    plan = FilePlan(
        directories=["backend/database"],
        files=[]
    )

    results = create_files(tmp_path, plan)

    assert (tmp_path / "backend/database").is_dir()

    assert len(results) == 1


def test_reject_file_directory_conflict(tmp_path: Path):

    plan = FilePlan(
        directories=["backend"],
        files=["backend"]
    )

    with pytest.raises(ValueError):
        create_files(tmp_path, plan)


def test_reject_symlink_escape(tmp_path: Path, tmp_path_factory):

    outside = tmp_path_factory.mktemp("outside")

    link = tmp_path / "external"

    try:
        link.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation unavailable")

    with pytest.raises(ValueError):
        validate_path(tmp_path, "external/evil.js")
