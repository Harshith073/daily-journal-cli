#!/usr/bin/env python3
"""
Main CLI interface for the journal application
"""

import sys
import argparse
from datetime import datetime
from getpass import getpass
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from tabulate import tabulate

from .config import Config
from .entry import JournalEntry
from .storage import StorageManager
from .search import SearchEngine
from .analytics import Analytics
from .encryption import EncryptionManager


console = Console()


class JournalCLI:
    """Main CLI application"""

    def __init__(self):
        """Initialize the CLI application"""
        self.config = Config()
        self.encryption_manager = None

        # Initialize encryption if enabled
        if self.config.get("encryption_enabled"):
            try:
                self.encryption_manager = EncryptionManager()
            except Exception as e:
                console.print(f"[red]Error initializing encryption: {e}[/red]")
                sys.exit(1)

        self.storage = StorageManager(
            self.config.journal_dir,
            self.encryption_manager
        )
        self.search = SearchEngine(self.storage)
        self.analytics = Analytics(self.storage)

    def new_entry(self, args):
        """Create a new journal entry"""
        content = args.content

        # If no content provided, open editor
        if not content:
            import tempfile
            import subprocess

            with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as tf:
                temp_path = tf.name
                tf.write("\n# Write your journal entry below:\n")

            editor = self.config.get("default_editor")
            subprocess.call([editor, temp_path])

            with open(temp_path, 'r') as f:
                content = f.read()

            # Remove the instruction line
            content = content.replace("# Write your journal entry below:\n", "").strip()

            Path(temp_path).unlink()

        if not content:
            console.print("[yellow]No content provided. Entry not saved.[/yellow]")
            return

        # Parse tags from content or arguments
        tags = args.tags.split(',') if args.tags else []
        tags = [t.strip() for t in tags if t.strip()]

        # Get mood
        mood = args.mood

        # Create entry
        entry = JournalEntry(
            content=content,
            tags=tags,
            mood=mood,
        )

        # Save entry
        self.storage.save_entry(entry, organize_by=self.config.get("organize_by"))

        console.print("[green]✓[/green] Entry saved successfully!")
        console.print(f"Timestamp: {entry.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")

        if tags:
            console.print(f"Tags: {', '.join(tags)}")
        if mood:
            console.print(f"Mood: {mood}")

    def list_entries(self, args):
        """List journal entries"""
        # Parse date filters
        start_date = datetime.strptime(args.start, '%Y-%m-%d') if args.start else None
        end_date = datetime.strptime(args.end, '%Y-%m-%d') if args.end else None

        entries = self.storage.load_entries(start_date=start_date, end_date=end_date)

        if not entries:
            console.print("[yellow]No entries found.[/yellow]")
            return

        # Limit entries if specified
        if args.limit:
            entries = entries[-args.limit:]

        # Display entries
        for i, entry in enumerate(entries, 1):
            timestamp = entry.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            tags_str = f"[{', '.join(entry.tags)}]" if entry.tags else ""
            mood_str = f"😊 {entry.mood}" if entry.mood else ""

            header = f"{timestamp} {tags_str} {mood_str}"

            # Truncate content if needed
            content = entry.content
            if len(content) > 200 and not args.full:
                content = content[:200] + "..."

            panel = Panel(
                content,
                title=f"[bold cyan]Entry {i}[/bold cyan] - {header}",
                border_style="blue",
                box=box.ROUNDED
            )

            console.print(panel)
            console.print()

    def search_entries(self, args):
        """Search journal entries"""
        # Parse tags
        tags = args.tags.split(',') if args.tags else None
        tags = [t.strip() for t in tags if t.strip()] if tags else None

        # Parse dates
        start_date = datetime.strptime(args.start, '%Y-%m-%d') if args.start else None
        end_date = datetime.strptime(args.end, '%Y-%m-%d') if args.end else None

        # Search
        results = self.search.search(
            query=args.query or "",
            tags=tags,
            mood=args.mood,
            start_date=start_date,
            end_date=end_date,
        )

        if not results:
            console.print("[yellow]No matching entries found.[/yellow]")
            return

        console.print(f"[green]Found {len(results)} matching entries:[/green]\n")

        for i, entry in enumerate(results, 1):
            timestamp = entry.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            tags_str = f"[{', '.join(entry.tags)}]" if entry.tags else ""
            mood_str = f"😊 {entry.mood}" if entry.mood else ""

            header = f"{timestamp} {tags_str} {mood_str}"

            # Highlight search query in content
            content = entry.content
            if args.query:
                # Simple highlighting (case-insensitive)
                import re
                pattern = re.compile(re.escape(args.query), re.IGNORECASE)
                content = pattern.sub(lambda m: f"[bold yellow]{m.group()}[/bold yellow]", content)

            if len(entry.content) > 200:
                content = content[:200] + "..."

            panel = Panel(
                content,
                title=f"[bold cyan]Result {i}[/bold cyan] - {header}",
                border_style="green",
                box=box.ROUNDED
            )

            console.print(panel)
            console.print()

    def show_summary(self, args):
        """Show analytics summary"""
        # Parse dates
        start_date = None
        end_date = None

        if args.month:
            # Parse month (format: YYYY-MM)
            year, month = map(int, args.month.split('-'))
            summary = self.analytics.get_monthly_summary(year, month)
            console.print(f"[bold cyan]Summary for {args.month}[/bold cyan]\n")
        else:
            start_date = datetime.strptime(args.start, '%Y-%m-%d') if args.start else None
            end_date = datetime.strptime(args.end, '%Y-%m-%d') if args.end else None
            summary = self.analytics.generate_summary(start_date=start_date, end_date=end_date)

            period = "All Time"
            if start_date and end_date:
                period = f"{args.start} to {args.end}"
            elif start_date:
                period = f"Since {args.start}"
            elif end_date:
                period = f"Until {args.end}"

            console.print(f"[bold cyan]Summary for {period}[/bold cyan]\n")

        # Display summary
        table = Table(show_header=False, box=box.SIMPLE)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Total Entries", str(summary["total_entries"]))
        table.add_row("Date Range", summary["date_range"])
        table.add_row("Total Words", f"{summary['total_words']:,}")
        table.add_row("Avg Words/Entry", str(summary["avg_words_per_entry"]))
        table.add_row("Entries/Day", str(summary["entries_per_day"]))

        console.print(table)
        console.print()

        # Most common tags
        if summary["most_common_tags"]:
            console.print("[bold cyan]Most Common Tags:[/bold cyan]")
            tag_table = Table(box=box.SIMPLE)
            tag_table.add_column("Tag", style="yellow")
            tag_table.add_column("Count", style="green")

            for tag, count in summary["most_common_tags"][:10]:
                tag_table.add_row(tag, str(count))

            console.print(tag_table)
            console.print()

        # Mood distribution
        if summary["mood_distribution"]:
            console.print("[bold cyan]Mood Distribution:[/bold cyan]")
            mood_table = Table(box=box.SIMPLE)
            mood_table.add_column("Mood", style="yellow")
            mood_table.add_column("Count", style="green")

            for mood, count in sorted(summary["mood_distribution"].items(), key=lambda x: x[1], reverse=True):
                mood_table.add_row(mood, str(count))

            console.print(mood_table)
            console.print()

        # Writing streak
        streak = self.analytics.get_writing_streak()
        console.print(f"[bold cyan]Writing Streak:[/bold cyan]")
        console.print(f"Current: {streak['current_streak']} days")
        console.print(f"Longest: {streak['longest_streak']} days")
        console.print()

        # Productivity score
        score = self.analytics.get_productivity_score(start_date=start_date, end_date=end_date)
        console.print(f"[bold cyan]Productivity Score:[/bold cyan] {score}/100")

    def show_tags(self, args):
        """List all tags"""
        tags = self.storage.get_all_tags()

        if not tags:
            console.print("[yellow]No tags found.[/yellow]")
            return

        console.print(f"[bold cyan]All Tags ({len(tags)}):[/bold cyan]\n")

        # Get tag frequencies
        tag_freq = dict(self.analytics.get_tag_frequency())

        table = Table(box=box.SIMPLE)
        table.add_column("Tag", style="yellow")
        table.add_column("Count", style="green")

        for tag in tags:
            count = tag_freq.get(tag, 0)
            table.add_row(tag, str(count))

        console.print(table)

    def configure(self, args):
        """Configure journal settings"""
        if args.enable_encryption:
            password = getpass("Enter encryption password: ")
            confirm = getpass("Confirm password: ")

            if password != confirm:
                console.print("[red]Passwords don't match![/red]")
                return

            # Create encryption manager
            EncryptionManager(password=password)
            self.config.set("encryption_enabled", True)
            console.print("[green]✓[/green] Encryption enabled!")

        elif args.disable_encryption:
            self.config.set("encryption_enabled", False)
            console.print("[yellow]Encryption disabled. Existing encrypted entries will remain encrypted.[/yellow]")

        elif args.set_editor:
            self.config.set("default_editor", args.set_editor)
            console.print(f"[green]✓[/green] Default editor set to: {args.set_editor}")

        elif args.organize_by:
            if args.organize_by not in ['month', 'year']:
                console.print("[red]Invalid organize_by value. Use 'month' or 'year'.[/red]")
                return

            self.config.set("organize_by", args.organize_by)
            console.print(f"[green]✓[/green] Organization scheme set to: {args.organize_by}")

        else:
            # Show current configuration
            console.print("[bold cyan]Current Configuration:[/bold cyan]\n")

            table = Table(show_header=False, box=box.SIMPLE)
            table.add_column("Setting", style="cyan")
            table.add_column("Value", style="green")

            for key, value in self.config.config.items():
                table.add_row(key, str(value))

            console.print(table)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Daily Journal CLI - Record your thoughts and reflections",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # New entry command
    new_parser = subparsers.add_parser('new', help='Create a new journal entry')
    new_parser.add_argument('content', nargs='?', help='Entry content (opens editor if not provided)')
    new_parser.add_argument('-t', '--tags', help='Comma-separated tags')
    new_parser.add_argument('-m', '--mood', help='Mood (e.g., happy, sad, neutral, excited, anxious)')

    # List entries command
    list_parser = subparsers.add_parser('list', help='List journal entries')
    list_parser.add_argument('-s', '--start', help='Start date (YYYY-MM-DD)')
    list_parser.add_argument('-e', '--end', help='End date (YYYY-MM-DD)')
    list_parser.add_argument('-l', '--limit', type=int, help='Limit number of entries')
    list_parser.add_argument('-f', '--full', action='store_true', help='Show full content')

    # Search command
    search_parser = subparsers.add_parser('search', help='Search journal entries')
    search_parser.add_argument('query', nargs='?', help='Search query')
    search_parser.add_argument('-t', '--tags', help='Filter by tags (comma-separated)')
    search_parser.add_argument('-m', '--mood', help='Filter by mood')
    search_parser.add_argument('-s', '--start', help='Start date (YYYY-MM-DD)')
    search_parser.add_argument('-e', '--end', help='End date (YYYY-MM-DD)')

    # Summary command
    summary_parser = subparsers.add_parser('summary', help='Show analytics and summaries')
    summary_parser.add_argument('--month', help='Month to summarize (YYYY-MM)')
    summary_parser.add_argument('-s', '--start', help='Start date (YYYY-MM-DD)')
    summary_parser.add_argument('-e', '--end', help='End date (YYYY-MM-DD)')

    # Tags command
    tags_parser = subparsers.add_parser('tags', help='List all tags')

    # Config command
    config_parser = subparsers.add_parser('config', help='Configure journal settings')
    config_parser.add_argument('--enable-encryption', action='store_true', help='Enable encryption')
    config_parser.add_argument('--disable-encryption', action='store_true', help='Disable encryption')
    config_parser.add_argument('--set-editor', help='Set default text editor')
    config_parser.add_argument('--organize-by', choices=['month', 'year'], help='Set organization scheme')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Initialize CLI
    cli = JournalCLI()

    # Route to appropriate handler
    if args.command == 'new':
        cli.new_entry(args)
    elif args.command == 'list':
        cli.list_entries(args)
    elif args.command == 'search':
        cli.search_entries(args)
    elif args.command == 'summary':
        cli.show_summary(args)
    elif args.command == 'tags':
        cli.show_tags(args)
    elif args.command == 'config':
        cli.configure(args)


if __name__ == '__main__':
    main()
