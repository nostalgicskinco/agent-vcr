"""Agent VCR CLI."""

import json

import click
from rich.console import Console
from rich.table import Table

from pkg.recorder.tape import TapeRecorder
from pkg.diff.comparator import CassetteComparator

console = Console()


@click.group()
def cli():
    """Agent VCR — Record and replay agent runs."""
    pass


@cli.command()
@click.option("--dir", default="./cassettes", help="Cassette directory")
def list(dir: str):
    """List recorded cassettes."""
    recorder = TapeRecorder(cassette_dir=dir)
    cassettes = recorder.list_cassettes()
    if not cassettes:
        console.print("[yellow]No cassettes found.[/yellow]")
        return
    table = Table(title="Recorded Cassettes")
    table.add_column("ID", style="cyan")
    for c in cassettes:
        table.add_row(c)
    console.print(table)


@cli.command()
@click.argument("cassette_id")
@click.option("--dir", default="./cassettes", help="Cassette directory")
def show(cassette_id: str, dir: str):
    """Show cassette details."""
    recorder = TapeRecorder(cassette_dir=dir)
    cassette = recorder.load_cassette(cassette_id)
    if not cassette:
        console.print(f"[red]Cassette not found: {cassette_id}[/red]")
        return
    console.print(f"[bold]Cassette:[/bold] {cassette.id}")
    console.print(f"  Agent: {cassette.agent_id}")
    console.print(f"  Task: {cassette.task}")
    console.print(f"  Status: {cassette.status.value}")
    console.print(f"  Interactions: {len(cassette.interactions)}")
    console.print(f"  Tokens: {cassette.total_tokens}")
    console.print(f"  Cost: ${cassette.total_cost_usd:.4f}")


@cli.command()
@click.argument("cassette_a")
@click.argument("cassette_b")
@click.option("--dir", default="./cassettes", help="Cassette directory")
def diff(cassette_a: str, cassette_b: str, dir: str):
    """Compare two cassettes."""
    recorder = TapeRecorder(cassette_dir=dir)
    a = recorder.load_cassette(cassette_a)
    b = recorder.load_cassette(cassette_b)
    if not a or not b:
        console.print("[red]One or both cassettes not found.[/red]")
        return
    comparator = CassetteComparator()
    result = comparator.compare(a, b)
    if result.identical:
        console.print("[green]Cassettes are identical![/green]")
    else:
        console.print(f"[yellow]Differences found:[/yellow]")
        console.print(f"  Modified: {len(result.modified)}")
        console.print(f"  Added: {len(result.added)}")
        console.print(f"  Removed: {len(result.removed)}")
        console.print(f"  Tool drift: {len(result.tool_drift)}")
        console.print(f"  Token delta: {result.token_delta}")
        console.print(f"  Cost delta: ${result.cost_delta:.4f}")


if __name__ == "__main__":
    cli()
