from __future__ import annotations

import asyncio

import typer

from longevity_radar.infrastructure.config import get_settings
from longevity_radar.infrastructure.logging_config import configure_logging
from longevity_radar.interface.composition_root import build_container

app = typer.Typer(help="Longevity Radar CLI -- alternative to the in-process APScheduler for driving the daily pipeline from host/VPS cron.")


@app.command()
def ingest() -> None:
    """Run the daily ingest -> filter -> index -> appraise -> digest pipeline once."""
    configure_logging(json_output=True)

    async def _run() -> None:
        container = build_container(get_settings())
        try:
            digest = await container.build_daily_pipeline().run()
            if digest is None:
                typer.echo("No digest generated (no new relevant papers, or budget exceeded).")
            else:
                typer.echo(f"Digest generated for {digest.digest_date} with {len(digest.themes)} themes.")
        finally:
            await container.aclose()

    asyncio.run(_run())


if __name__ == "__main__":
    app()
