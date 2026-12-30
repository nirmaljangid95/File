
from pydantic import BaseModel, Field


class FilePlan(BaseModel):
    """Structured plan for creating files and folders."""

    directories: list[str] = Field(
        default_factory=list,
        description="Relative folder paths to create"
    )

    files: list[str] = Field(
        default_factory=list,
        description="Relative file paths to create"
    )
