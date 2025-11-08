"""
File storage and organization for journal entries
"""

import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from .entry import JournalEntry
from .encryption import EncryptionManager


class StorageManager:
    """Manages storage and retrieval of journal entries"""

    def __init__(self, base_dir: Path, encryption_manager: Optional[EncryptionManager] = None):
        """Initialize storage manager

        Args:
            base_dir: Base directory for journal storage
            encryption_manager: Optional encryption manager for secure storage
        """
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.encryption_manager = encryption_manager

    def _get_entry_path(self, timestamp: datetime, organize_by: str = "month") -> Path:
        """Get the file path for an entry based on timestamp

        Args:
            timestamp: Entry timestamp
            organize_by: Organization scheme ('month' or 'year')

        Returns:
            Path to the entry file
        """
        if organize_by == "month":
            # Organize as: journals/2025/11/2025-11-08.md
            dir_path = self.base_dir / str(timestamp.year) / f"{timestamp.month:02d}"
        else:
            # Organize as: journals/2025/2025-11-08.md
            dir_path = self.base_dir / str(timestamp.year)

        dir_path.mkdir(parents=True, exist_ok=True)

        filename = f"{timestamp.strftime('%Y-%m-%d')}.md"
        return dir_path / filename

    def save_entry(self, entry: JournalEntry, organize_by: str = "month"):
        """Save a journal entry to disk

        Args:
            entry: The journal entry to save
            organize_by: Organization scheme ('month' or 'year')
        """
        file_path = self._get_entry_path(entry.timestamp, organize_by)

        # Convert entry to markdown
        content = entry.to_markdown()

        # Encrypt if encryption is enabled
        if self.encryption_manager:
            content = self.encryption_manager.encrypt(content)
            # Use .enc extension for encrypted files
            file_path = file_path.with_suffix('.md.enc')

        # Append to daily file (multiple entries per day)
        mode = 'ab' if self.encryption_manager else 'a'
        separator = b'\n\n==========\n\n' if self.encryption_manager else '\n\n==========\n\n'

        with open(file_path, mode) as f:
            if file_path.stat().st_size > 0:
                # Add separator between entries
                f.write(separator)
            # Only encode to bytes if we're in binary mode (encryption enabled)
            if self.encryption_manager and isinstance(content, str):
                content = content.encode('utf-8')
            f.write(content)

    def load_entries(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[JournalEntry]:
        """Load journal entries within a date range

        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter

        Returns:
            List of journal entries
        """
        entries = []

        # Walk through all markdown files
        for file_path in self._iterate_entry_files():
            file_entries = self._load_entries_from_file(file_path)

            for entry in file_entries:
                # Apply date filters
                if start_date and entry.timestamp < start_date:
                    continue
                if end_date and entry.timestamp > end_date:
                    continue

                entries.append(entry)

        # Sort by timestamp
        entries.sort(key=lambda e: e.timestamp)
        return entries

    def _iterate_entry_files(self):
        """Iterate through all entry files in the journal directory"""
        for root, dirs, files in os.walk(self.base_dir):
            for filename in files:
                if filename.endswith('.md') or filename.endswith('.md.enc'):
                    yield Path(root) / filename

    def _load_entries_from_file(self, file_path: Path) -> List[JournalEntry]:
        """Load all entries from a single file

        Args:
            file_path: Path to the entry file

        Returns:
            List of entries from the file
        """
        try:
            # Read file
            with open(file_path, 'rb' if file_path.suffix == '.enc' else 'r') as f:
                content = f.read()

            # Decrypt if needed
            if file_path.suffix == '.enc':
                if not self.encryption_manager:
                    raise ValueError("Encryption manager required to read encrypted files")
                content = self.encryption_manager.decrypt(content)

            # Split by separator
            entry_texts = content.split('\n\n==========\n\n')

            # Parse each entry
            entries = []
            for entry_text in entry_texts:
                entry_text = entry_text.strip()
                if entry_text:
                    try:
                        entry = JournalEntry.from_markdown(entry_text)
                        entries.append(entry)
                    except Exception as e:
                        print(f"Warning: Failed to parse entry in {file_path}: {e}")

            return entries

        except Exception as e:
            print(f"Warning: Failed to read file {file_path}: {e}")
            return []

    def get_all_tags(self) -> List[str]:
        """Get all unique tags across all entries

        Returns:
            Sorted list of unique tags
        """
        tags = set()
        for entry in self.load_entries():
            tags.update(entry.tags)
        return sorted(tags)

    def delete_entry(self, timestamp: datetime, organize_by: str = "month"):
        """Delete a specific entry (or entire day file)

        Args:
            timestamp: Timestamp of the entry to delete
            organize_by: Organization scheme
        """
        file_path = self._get_entry_path(timestamp, organize_by)

        # Handle encrypted files
        if not file_path.exists():
            file_path = file_path.with_suffix('.md.enc')

        if file_path.exists():
            file_path.unlink()
