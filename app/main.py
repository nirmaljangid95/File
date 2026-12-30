
from pathlib import Path

import typer
from dotenv import load_dotenv

from app.agent.parser import AICommandParser
from app.tools.file_creator import create_files

load_dotenv()

app = typer.Typer(
    help="My AI File & Folder Creator Agent"
)


@app.command("create")
def create(
    command: str = typer.Argument(
        ...,
        help="Describe which files and folders to create."
    ),
    path: Path = typer.Option(
        Path.cwd(),
        "--path",
        "-p",
        help="Destination folder where files and folders will be created."
    ),
    yes: bool = typer.Option(
        False,
        "--yes",
        "-y",
        help="Skip creation confirmation."
    )
):
    try:
        # Resolve the user-selected destination.
        root = path.expanduser().resolve(strict=True)

        if not root.is_dir():
            raise NotADirectoryError(
                f"Destination is not a folder: {root}"
            )

        typer.secho(
            f"\n📂 Destination: {root}\n",
            fg=typer.colors.CYAN
        )

        typer.secho(
            "\n🤖 Understanding your command...\n",
            fg=typer.colors.CYAN
        )

        parser = AICommandParser()
        plan = parser.parse(command)

        if not plan.directories and not plan.files:
            typer.echo("No creation actions detected.")
            raise typer.Exit(code=0)

        typer.secho(
            "📋 Creation Plan:",
            fg=typer.colors.YELLOW,
            bold=True
        )

        for directory in plan.directories:
            typer.echo(f"📁 {directory}")

        for file in plan.files:
            typer.echo(f"📄 {file}")

        if not yes:
            confirmed = typer.confirm(
                "\nDo you want to create these files and folders?"
            )

            if not confirmed:
                typer.echo("Operation cancelled.")
                raise typer.Exit(code=0)

        typer.echo("\n🚀 Creating files and folders...\n")

        results = create_files(root, plan)

        for result in results:
            typer.secho(
                f"✅ {result}",
                fg=typer.colors.GREEN
            )

        typer.secho(
            "\n🎉 Task completed successfully!",
            fg=typer.colors.GREEN,
            bold=True
        )

    except typer.Exit:
        raise

    except Exception as error:
        typer.secho(
            f"\n❌ Error: {error}",
            fg=typer.colors.RED
        )
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
