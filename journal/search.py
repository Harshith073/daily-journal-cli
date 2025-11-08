"""
Search functionality for journal entries
"""

from datetime import datetime, timedelta
from typing import List, Optional
from .entry import JournalEntry
from .storage import StorageManager


class SearchEngine:
    """Handles searching and filtering of journal entries"""

    def __init__(self, storage_manager: StorageManager):
        """Initialize search engine

        Args:
            storage_manager: Storage manager for loading entries
        """
        self.storage = storage_manager

    def search(
        self,
        query: str = "",
        tags: List[str] = None,
        mood: str = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        case_sensitive: bool = False,
    ) -> List[JournalEntry]:
        """Search journal entries

        Args:
            query: Text to search for in entry content
            tags: Filter by tags (any match)
            mood: Filter by mood
            start_date: Filter entries after this date
            end_date: Filter entries before this date
            case_sensitive: Whether search should be case-sensitive

        Returns:
            List of matching journal entries
        """
        # Load entries within date range
        entries = self.storage.load_entries(start_date=start_date, end_date=end_date)

        # Filter by search criteria
        results = []
        for entry in entries:
            if self._matches_criteria(
                entry, query, tags, mood, case_sensitive
            ):
                results.append(entry)

        return results

    def _matches_criteria(
        self,
        entry: JournalEntry,
        query: str,
        tags: List[str],
        mood: str,
        case_sensitive: bool,
    ) -> bool:
        """Check if entry matches search criteria

        Args:
            entry: Entry to check
            query: Text query
            tags: Tag filters
            mood: Mood filter
            case_sensitive: Case sensitivity flag

        Returns:
            True if entry matches all criteria
        """
        # Text search
        if query:
            content = entry.content if case_sensitive else entry.content.lower()
            search_query = query if case_sensitive else query.lower()

            if search_query not in content:
                return False

        # Tag filter
        if tags:
            if not any(tag in entry.tags for tag in tags):
                return False

        # Mood filter
        if mood:
            if entry.mood != mood:
                return False

        return True

    def search_by_date_range(
        self, days: int = None, weeks: int = None, months: int = None
    ) -> List[JournalEntry]:
        """Search entries within a relative time range

        Args:
            days: Number of days to look back
            weeks: Number of weeks to look back
            months: Number of months to look back (approximate)

        Returns:
            List of entries within the time range
        """
        end_date = datetime.now()
        start_date = end_date

        if days:
            start_date = end_date - timedelta(days=days)
        elif weeks:
            start_date = end_date - timedelta(weeks=weeks)
        elif months:
            start_date = end_date - timedelta(days=months * 30)

        return self.storage.load_entries(start_date=start_date, end_date=end_date)

    def get_entries_by_tag(self, tag: str) -> List[JournalEntry]:
        """Get all entries with a specific tag

        Args:
            tag: Tag to filter by

        Returns:
            List of entries with the tag
        """
        return self.search(tags=[tag])

    def get_entries_by_mood(self, mood: str) -> List[JournalEntry]:
        """Get all entries with a specific mood

        Args:
            mood: Mood to filter by

        Returns:
            List of entries with the mood
        """
        return self.search(mood=mood)

    def get_recent_entries(self, count: int = 10) -> List[JournalEntry]:
        """Get the most recent entries

        Args:
            count: Number of entries to retrieve

        Returns:
            List of recent entries
        """
        entries = self.storage.load_entries()
        # Already sorted by timestamp
        return entries[-count:] if entries else []
