# Daily Journal CLI

A powerful command-line journaling application that helps you record daily thoughts, activities, and reflections directly in the terminal. Built with Python, it offers features like encryption, tagging, search, and analytics to make journaling both secure and insightful.

## Features

- **📝 Easy Entry Creation**: Write entries directly in the terminal or use your favorite text editor
- **🔒 Encryption**: Secure your private thoughts with industry-standard encryption (Fernet/AES)
- **🏷️ Tagging System**: Organize entries with custom tags for easy categorization
- **🔍 Powerful Search**: Search entries by content, tags, mood, or date range
- **📊 Analytics & Insights**:
  - Monthly/yearly summaries
  - Mood tracking and trends
  - Writing streak tracking
  - Tag frequency analysis
  - Productivity scores
- **📁 Smart Organization**: Automatic organization by month or year
- **🎨 Beautiful Output**: Rich terminal UI with color-coded output
- **⚡ Fast & Lightweight**: Built for performance with minimal dependencies

## Installation

### From Source

```bash
# Clone the repository
git clone https://github.com/yourusername/daily-journal-cli.git
cd daily-journal-cli

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

### Using pip (if published)

```bash
pip install daily-journal-cli
```

## Quick Start

### Create Your First Entry

```bash
# Write entry directly
journal new "Today was a productive day. Finished the project I've been working on!"

# Add tags and mood
journal new "Had a great meeting with the team" -t "work,meetings" -m "happy"

# Open your default editor to write
journal new
```

### List Your Entries

```bash
# List all entries
journal list

# List last 5 entries
journal list -l 5

# List entries in a date range
journal list -s 2025-11-01 -e 2025-11-08

# Show full content (no truncation)
journal list -f
```

### Search Entries

```bash
# Search by text
journal search "project"

# Search by tags
journal search -t "work,ideas"

# Search by mood
journal search -m "happy"

# Combine filters
journal search "meeting" -t "work" -s 2025-11-01
```

### View Analytics

```bash
# Overall summary
journal summary

# Monthly summary
journal summary --month 2025-11

# Summary for date range
journal summary -s 2025-11-01 -e 2025-11-08
```

### Manage Tags

```bash
# List all tags with frequency
journal tags
```

## Configuration

### Enable Encryption

Protect your journal entries with encryption:

```bash
journal config --enable-encryption
```

You'll be prompted to create a password. This password is used to derive an encryption key that securely encrypts all new entries.

**⚠️ Important**:
- Keep your password safe! Lost passwords cannot be recovered.
- The encryption key is stored in `~/.journal_key`
- Back up this file securely if you want to access your entries on other machines

### Configure Settings

```bash
# Set your preferred text editor
journal config --set-editor vim

# Change organization scheme
journal config --organize-by year  # or 'month'

# View current configuration
journal config
```

## Configuration File

The application stores configuration in `~/.journal_config.json`. You can also edit this file directly:

```json
{
  "journal_dir": "journals",
  "encryption_enabled": false,
  "organize_by": "month",
  "default_editor": "nano",
  "date_format": "%Y-%m-%d %H:%M:%S",
  "mood_tracking": true
}
```

## Entry Format

Entries are stored as Markdown files with YAML-style metadata:

```markdown
---
timestamp: 2025-11-08 10:30:00
tags: work, ideas, productivity
mood: happy
---

Today was incredibly productive! I finished the major features for the project.

Some key accomplishments:
- Completed the authentication system
- Fixed all the critical bugs
- Wrote comprehensive tests

Feeling great about the progress!
```

## Directory Structure

Entries are organized by date (configurable):

```
~/journals/
├── 2025/
│   ├── 11/
│   │   ├── 2025-11-01.md
│   │   ├── 2025-11-02.md
│   │   └── 2025-11-08.md
│   └── 12/
│       └── 2025-12-01.md
```

## Analytics Features

### Summary Statistics

Get insights about your journaling habits:
- Total entries and word count
- Average words per entry
- Entries per day
- Most common tags
- Mood distribution
- Writing streaks

### Mood Tracking

Track your emotional well-being over time:

```bash
# View entries by mood
journal search -m "happy"
journal search -m "anxious"

# See mood distribution in summaries
journal summary --month 2025-11
```

Supported moods (customizable):
- happy
- sad
- neutral
- excited
- anxious
- grateful
- stressed
- peaceful

### Writing Streaks

The app automatically tracks:
- Current consecutive days with entries
- Longest streak ever
- Last entry date

View your streak in the summary:
```bash
journal summary
```

### Productivity Score

A score (0-100) based on:
- Writing frequency (entries per day)
- Content volume (words per entry)
- Consistency (current streak)

## Advanced Usage

### Searching with Multiple Tags

```bash
# Find entries with ANY of these tags
journal search -t "work,project,meeting"
```

### Date-Specific Searches

```bash
# Entries from last week
journal list -s 2025-11-01 -e 2025-11-08

# All entries from November
journal search -s 2025-11-01 -e 2025-11-30
```

### Combining Filters

```bash
# Work entries from November where you felt happy
journal search "progress" -t "work" -m "happy" -s 2025-11-01 -e 2025-11-30
```

## Security & Privacy

### Encryption Details

- **Algorithm**: Fernet (symmetric encryption using AES in CBC mode)
- **Key Derivation**: PBKDF2-HMAC-SHA256 with 100,000 iterations
- **Key Storage**: `~/.journal_key` (mode 600 - user read/write only)

### Best Practices

1. **Use encryption** if your journal contains sensitive information
2. **Back up your key** file (`~/.journal_key`) securely
3. **Use a strong password** when enabling encryption
4. **Don't commit** the `journals/` directory or `.journal_key` to version control

## Development

### Running Tests

```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests (when available)
pytest tests/
```

### Project Structure

```
daily-journal-cli/
├── journal/
│   ├── __init__.py
│   ├── cli.py          # Main CLI interface
│   ├── entry.py        # Entry data model
│   ├── storage.py      # File I/O operations
│   ├── search.py       # Search functionality
│   ├── encryption.py   # Encryption utilities
│   ├── analytics.py    # Analytics & summaries
│   └── config.py       # Configuration management
├── tests/              # Test suite
├── requirements.txt    # Dependencies
├── setup.py           # Package setup
└── README.md          # This file
```

## Dependencies

- **cryptography**: Encryption functionality
- **python-dateutil**: Date parsing
- **tabulate**: Table formatting
- **rich**: Beautiful terminal output

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Future Enhancements

Potential features for future versions:

- [ ] Export to PDF/HTML
- [ ] Import from other journaling apps
- [ ] Cloud sync support
- [ ] Reminder/prompt system
- [ ] Template support
- [ ] Attachment support (images, files)
- [ ] Multi-language support
- [ ] Voice-to-text entry
- [ ] Markdown preview
- [ ] Graph visualizations for mood trends

## Support

If you encounter any issues or have questions:

1. Check the documentation above
2. Search existing issues on GitHub
3. Create a new issue with details about your problem

## Acknowledgments

Built with ❤️ for developers, writers, and anyone who values reflection and personal growth.

---

**Happy Journaling! 📓✨**
