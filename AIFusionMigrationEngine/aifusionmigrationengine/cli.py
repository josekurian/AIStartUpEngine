"""Command-line entry points for AIFusionMigrationEngine."""

from __future__ import annotations

import os

import typer

from aifusionmigrationengine import __version__

app = typer.Typer(help="AIFusionMigrationEngine command line tools.")


@app.command()
def version() -> None:
    """Print the installed package version."""
    typer.echo(__version__)


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", help="API bind host."),
    port: int = typer.Option(
        int(os.getenv("MIGRATION_PORT", "8120")),
        help="API bind port.",
    ),
    reload: bool = typer.Option(False, help="Reload on code changes."),
) -> None:
    """Start the local FastAPI migration console."""
    import uvicorn

    uvicorn.run(
        "aifusionmigrationengine.api:app",
        host=host,
        port=port,
        reload=reload,
    )
