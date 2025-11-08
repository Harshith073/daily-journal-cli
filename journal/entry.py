"""
Journal entry management
"""

from datetime import datetime
from typing import List, Optional
import re

class JournalEntry:
    """Represents a single journal entry"""

    def __init__(
        self,
        content: str,
        timestamp: Optional[datetime] = None,
        tags: Optional[List[str]] = None,
        mood: Optional[str] = None,
    ):
        """Initialize a journal entry

        Args:
            content: The entry text content
            timestamp: Entry timestamp (defaults to now)
            tags: List of tags for the entry
            mood: Mood indicator (e.g., 'happy', 'sad', 'neutral', 'excited', 'anxious')
        """
        self.content = content
        self.timestamp = timestamp or datetime.now()
        self.tags = tags or []
        self.mood = mood

    @classmethod
    def from_markdown(cls, markdown_text: str) -> 'JournalEntry':
        """Parse a journal entry from markdown format

        Expected format:
        ---
        timestamp: 2025-11-08 10:30:00
        tags: work, ideas
        mood: happy
        ---

        Entry content here...
        """
        # Split metadata from content
        parts = markdown_text.split('---', 2)

        if len(parts) < 3:
            # No metadata, treat entire text as content
            return cls(content=markdown_text.strip())

        metadata_text = parts[1].strip()
        content = parts[2].strip()

        # Parse metadata
        timestamp = None
        tags = []
        mood = None

        for line in metadata_text.split('\n'):
            line = line.strip()
            if not line:
                continue

            if line.startswith('timestamp:'):
                timestamp_str = line.replace('timestamp:', '').strip()
                try:
                    timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    pass

            elif line.startswith('tags:'):
                tags_str = line.replace('tags:', '').strip()
                tags = [t.strip() for t in tags_str.split(',') if t.strip()]

            elif line.startswith('mood:'):
                mood = line.replace('mood:', '').strip()

        return cls(content=content, timestamp=timestamp, tags=tags, mood=mood)

    def to_markdown(self) -> str:
        """Convert entry to markdown format"""
        lines = ['---']
        lines.append(f"timestamp: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")

        if self.tags:
            lines.append(f"tags: {', '.join(self.tags)}")

        if self.mood:
            lines.append(f"mood: {self.mood}")

        lines.append('---')
        lines.append('')
        lines.append(self.content)

        return '\n'.join(lines)

    def matches_search(self, query: str, search_tags: List[str] = None) -> bool:
        """Check if entry matches search criteria

        Args:
            query: Text to search for in content
            search_tags: Tags to filter by

        Returns:
            True if entry matches search criteria
        """
        # Check text match (case-insensitive)
        if query and query.lower() not in self.content.lower():
            return False

        # Check tag match
        if search_tags:
            if not any(tag in self.tags for tag in search_tags):
                return False

        return True

    def get_word_count(self) -> int:
        """Get word count of entry content"""
        return len(re.findall(r'\b\w+\b', self.content))

    def __repr__(self):
        return f"JournalEntry(timestamp={self.timestamp}, tags={self.tags}, mood={self.mood})"
