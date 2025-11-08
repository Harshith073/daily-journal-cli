"""
Analytics and summary generation for journal entries
"""

from datetime import datetime, timedelta
from collections import Counter, defaultdict
from typing import List, Dict, Tuple
from .entry import JournalEntry
from .storage import StorageManager


class Analytics:
    """Generates analytics and summaries from journal entries"""

    def __init__(self, storage_manager: StorageManager):
        """Initialize analytics

        Args:
            storage_manager: Storage manager for loading entries
        """
        self.storage = storage_manager

    def generate_summary(
        self,
        start_date: datetime = None,
        end_date: datetime = None,
    ) -> Dict:
        """Generate a comprehensive summary of journal entries

        Args:
            start_date: Start of period
            end_date: End of period

        Returns:
            Dictionary containing summary statistics
        """
        entries = self.storage.load_entries(start_date=start_date, end_date=end_date)

        if not entries:
            return {
                "total_entries": 0,
                "date_range": "No entries",
                "total_words": 0,
                "avg_words_per_entry": 0,
                "most_common_tags": [],
                "mood_distribution": {},
                "entries_per_day": 0,
            }

        total_words = sum(entry.get_word_count() for entry in entries)
        all_tags = []
        moods = []

        for entry in entries:
            all_tags.extend(entry.tags)
            if entry.mood:
                moods.append(entry.mood)

        # Calculate time span
        first_date = entries[0].timestamp
        last_date = entries[-1].timestamp
        days_span = (last_date - first_date).days + 1

        return {
            "total_entries": len(entries),
            "date_range": f"{first_date.strftime('%Y-%m-%d')} to {last_date.strftime('%Y-%m-%d')}",
            "total_words": total_words,
            "avg_words_per_entry": total_words // len(entries) if entries else 0,
            "most_common_tags": Counter(all_tags).most_common(10),
            "mood_distribution": dict(Counter(moods)),
            "entries_per_day": round(len(entries) / days_span, 2) if days_span > 0 else 0,
        }

    def get_monthly_summary(self, year: int, month: int) -> Dict:
        """Get summary for a specific month

        Args:
            year: Year
            month: Month (1-12)

        Returns:
            Monthly summary statistics
        """
        # Calculate date range for the month
        start_date = datetime(year, month, 1)

        if month == 12:
            end_date = datetime(year + 1, 1, 1) - timedelta(seconds=1)
        else:
            end_date = datetime(year, month + 1, 1) - timedelta(seconds=1)

        return self.generate_summary(start_date=start_date, end_date=end_date)

    def get_mood_trends(
        self,
        start_date: datetime = None,
        end_date: datetime = None,
    ) -> Dict[str, List[Tuple[datetime, str]]]:
        """Analyze mood trends over time

        Args:
            start_date: Start of period
            end_date: End of period

        Returns:
            Dictionary mapping moods to list of (date, mood) tuples
        """
        entries = self.storage.load_entries(start_date=start_date, end_date=end_date)

        mood_timeline = defaultdict(list)

        for entry in entries:
            if entry.mood:
                mood_timeline[entry.mood].append(
                    (entry.timestamp.date(), entry.mood)
                )

        return dict(mood_timeline)

    def get_tag_frequency(self) -> List[Tuple[str, int]]:
        """Get frequency of all tags

        Returns:
            List of (tag, count) tuples sorted by frequency
        """
        entries = self.storage.load_entries()
        all_tags = []

        for entry in entries:
            all_tags.extend(entry.tags)

        return Counter(all_tags).most_common()

    def get_writing_streak(self) -> Dict:
        """Calculate current writing streak

        Returns:
            Dictionary with current streak and longest streak
        """
        entries = self.storage.load_entries()

        if not entries:
            return {
                "current_streak": 0,
                "longest_streak": 0,
                "last_entry_date": None,
            }

        # Get unique dates with entries
        entry_dates = sorted(set(entry.timestamp.date() for entry in entries))

        # Calculate current streak
        current_streak = 0
        today = datetime.now().date()

        for i in range(len(entry_dates) - 1, -1, -1):
            date = entry_dates[i]
            expected_date = today - timedelta(days=current_streak)

            if date == expected_date:
                current_streak += 1
            else:
                break

        # Calculate longest streak
        longest_streak = 1
        temp_streak = 1

        for i in range(1, len(entry_dates)):
            days_diff = (entry_dates[i] - entry_dates[i - 1]).days

            if days_diff == 1:
                temp_streak += 1
                longest_streak = max(longest_streak, temp_streak)
            else:
                temp_streak = 1

        return {
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_entry_date": entry_dates[-1].strftime('%Y-%m-%d') if entry_dates else None,
        }

    def get_activity_by_day_of_week(self) -> Dict[str, int]:
        """Analyze journaling activity by day of week

        Returns:
            Dictionary mapping day names to entry counts
        """
        entries = self.storage.load_entries()

        day_counts = defaultdict(int)
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

        for entry in entries:
            day_name = day_names[entry.timestamp.weekday()]
            day_counts[day_name] += 1

        return dict(day_counts)

    def get_productivity_score(
        self,
        start_date: datetime = None,
        end_date: datetime = None,
    ) -> float:
        """Calculate a productivity score based on writing frequency and volume

        Args:
            start_date: Start of period
            end_date: End of period

        Returns:
            Productivity score (0-100)
        """
        summary = self.generate_summary(start_date=start_date, end_date=end_date)

        if summary["total_entries"] == 0:
            return 0.0

        # Factors:
        # - Entries per day (target: 1+)
        # - Words per entry (target: 100+)
        # - Consistency (based on streak)

        entries_per_day_score = min(summary["entries_per_day"] * 50, 50)
        words_score = min(summary["avg_words_per_entry"] / 2, 30)

        streak_info = self.get_writing_streak()
        streak_score = min(streak_info["current_streak"] * 4, 20)

        total_score = entries_per_day_score + words_score + streak_score

        return round(total_score, 2)
