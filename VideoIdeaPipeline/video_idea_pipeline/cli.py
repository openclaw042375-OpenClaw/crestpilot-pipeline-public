"""CLI for the Video Idea Pipeline – management and inspection commands."""

from __future__ import annotations

import json
import sys
from datetime import datetime

import click
from rich.console import Console
from rich.table import Table

from video_idea_pipeline.config import config
from video_idea_pipeline.database import PitchDatabase

console = Console()


@click.group()
def main():
    """OpenClaw Video Idea Pipeline – manage video pitches."""
    pass


@main.command()
def status():
    """Show pitch statistics."""
    config.ensure_data_dir()
    db = PitchDatabase()
    stats = db.get_stats()
    db.close()

    table = Table(title="📊 Video Idea Pipeline Stats")
    table.add_column("Status", style="bold")
    table.add_column("Count", justify="right")

    status_styles = {
        "pitched": "cyan",
        "accepted": "green",
        "rejected": "red",
        "produced": "magenta",
        "duplicate": "yellow",
    }

    for status_name, count in sorted(stats.items()):
        if status_name == "total":
            continue
        style = status_styles.get(status_name, "white")
        table.add_row(f"[{style}]{status_name}[/{style}]", str(count))

    table.add_section()
    table.add_row("[bold]Total[/bold]", str(stats.get("total", 0)))

    console.print(table)


@main.command(name="list")
@click.option("--status", "-s", default=None, help="Filter by status")
@click.option("--limit", "-n", default=20, help="Max results")
def list_pitches(status: str | None, limit: int):
    """List all tracked pitches."""
    config.ensure_data_dir()
    db = PitchDatabase()
    pitches = db.list_pitches(status=status, limit=limit)
    db.close()

    if not pitches:
        console.print("[dim]No pitches found.[/dim]")
        return

    table = Table(title="🎬 Video Pitches")
    table.add_column("ID", style="dim")
    table.add_column("Title", max_width=50)
    table.add_column("Status")
    table.add_column("Similarity", justify="right")
    table.add_column("Created", style="dim")

    status_styles = {
        "pitched": "cyan",
        "accepted": "green",
        "rejected": "red",
        "produced": "magenta",
        "duplicate": "yellow",
    }

    for p in pitches:
        dt = datetime.fromtimestamp(p.created_at).strftime("%Y-%m-%d %H:%M")
        style = status_styles.get(p.status, "white")
        table.add_row(
            p.id,
            p.title[:50],
            f"[{style}]{p.status}[/{style}]",
            f"{p.max_similarity * 100:.0f}%",
            dt,
        )

    console.print(table)


@main.command()
@click.argument("pitch_id")
def show(pitch_id: str):
    """Show details of a specific pitch."""
    config.ensure_data_dir()
    db = PitchDatabase()
    pitch = db.get_pitch(pitch_id)
    db.close()

    if not pitch:
        console.print(f"[red]Pitch '{pitch_id}' not found.[/red]")
        sys.exit(1)

    dt = datetime.fromtimestamp(pitch.created_at).strftime("%Y-%m-%d %H:%M:%S")

    console.print(f"\n[bold cyan]🎬 {pitch.title}[/bold cyan]")
    console.print(f"[dim]ID: {pitch.id} | Status: {pitch.status} | Created: {dt}[/dim]\n")

    if pitch.description:
        console.print(f"[bold]Description:[/bold]\n{pitch.description}\n")

    if pitch.original_idea:
        console.print(f"[bold]Original Idea:[/bold]\n{pitch.original_idea}\n")

    if pitch.twitter_summary:
        console.print(f"[bold]Twitter Research:[/bold]\n{pitch.twitter_summary}\n")

    if pitch.kb_summary:
        console.print(f"[bold]KB Findings:[/bold]\n{pitch.kb_summary}\n")

    try:
        angles = json.loads(pitch.suggested_angles)
        if angles:
            console.print("[bold]Suggested Angles:[/bold]")
            for a in angles:
                console.print(f"  • {a}")
            console.print()
    except (json.JSONDecodeError, TypeError):
        pass

    try:
        sources = json.loads(pitch.relevant_sources)
        if sources:
            console.print("[bold]Relevant Sources:[/bold]")
            for s in sources:
                console.print(f"  • {s}")
            console.print()
    except (json.JSONDecodeError, TypeError):
        pass

    console.print(f"[dim]Max similarity: {pitch.max_similarity * 100:.1f}%[/dim]")
    if pitch.asana_url:
        console.print(f"[dim]Asana: {pitch.asana_url}[/dim]")
    if pitch.feedback:
        console.print(f"[dim]Feedback: {pitch.feedback}[/dim]")


@main.command()
@click.argument("pitch_id")
@click.argument("action", type=click.Choice(["accept", "reject"]))
@click.option("--comment", "-c", default="", help="Optional feedback comment")
def feedback(pitch_id: str, action: str, comment: str):
    """Give feedback on a pitch (accept/reject)."""
    config.ensure_data_dir()
    db = PitchDatabase()

    pitch = db.get_pitch(pitch_id)
    if not pitch:
        console.print(f"[red]Pitch '{pitch_id}' not found.[/red]")
        db.close()
        sys.exit(1)

    status = "accepted" if action == "accept" else "rejected"
    db.update_status(pitch_id, status, feedback=comment)
    db.close()

    # Also update Asana if configured
    if pitch.asana_task_gid:
        try:
            from video_idea_pipeline.asana_client import update_task_status
            update_task_status(pitch.asana_task_gid, status)
        except Exception:
            pass

    emoji = "✅" if action == "accept" else "❌"
    console.print(f"{emoji} Pitch [bold]{pitch_id}[/bold] marked as [bold]{status}[/bold]")
    if comment:
        console.print(f"   Comment: {comment}")


@main.command()
@click.argument("pitch_id")
def produced(pitch_id: str):
    """Mark a pitch as produced (video was made)."""
    config.ensure_data_dir()
    db = PitchDatabase()

    pitch = db.get_pitch(pitch_id)
    if not pitch:
        console.print(f"[red]Pitch '{pitch_id}' not found.[/red]")
        db.close()
        sys.exit(1)

    db.update_status(pitch_id, "produced")
    db.close()

    console.print(f"🎥 Pitch [bold]{pitch_id}[/bold] marked as [bold magenta]produced[/bold magenta]")


@main.command()
def preferences():
    """Show learned preferences from feedback history."""
    config.ensure_data_dir()
    db = PitchDatabase()

    from video_idea_pipeline.feedback import get_preference_profile
    profile = get_preference_profile(db)
    db.close()

    if not profile.get("has_enough_data"):
        console.print(f"[yellow]{profile.get('message', 'Not enough data.')}[/yellow]")
        console.print(f"  Accepted: {profile.get('accepted_count', 0)}")
        console.print(f"  Rejected: {profile.get('rejected_count', 0)}")
        return

    console.print("[bold]🧠 Learned Preferences[/bold]\n")
    console.print(f"Based on {profile['accepted_count']} accepted and {profile['rejected_count']} rejected pitches:\n")
    console.print(profile.get("analysis", "No analysis available."))


@main.command()
def history():
    """Show recent feedback history."""
    config.ensure_data_dir()
    db = PitchDatabase()
    events = db.get_feedback_history(limit=20)
    db.close()

    if not events:
        console.print("[dim]No feedback history yet.[/dim]")
        return

    table = Table(title="📋 Feedback History")
    table.add_column("Pitch", max_width=40)
    table.add_column("Action")
    table.add_column("Comment", max_width=30)
    table.add_column("When", style="dim")

    for e in events:
        dt = datetime.fromtimestamp(e["created_at"]).strftime("%Y-%m-%d %H:%M")
        table.add_row(
            e.get("title", "")[:40],
            e["action"],
            e.get("comment", "")[:30],
            dt,
        )

    console.print(table)


@main.command()
@click.option("--output", "-o", default=None, help="Output file path")
def export(output: str | None):
    """Export all pitches to JSON."""
    config.ensure_data_dir()
    db = PitchDatabase()
    data = db.export_all()
    db.close()

    json_str = json.dumps(data, indent=2, default=str)

    if output:
        with open(output, "w") as f:
            f.write(json_str)
        console.print(f"Exported {len(data)} pitches to {output}")
    else:
        console.print(json_str)


@main.command()
def run():
    """Start the Telegram listener (same as python -m video_idea_pipeline.main)."""
    from video_idea_pipeline.main import main as run_main
    run_main()


if __name__ == "__main__":
    main()
