"""
Configuration management for the journal application
"""

import os
import json
from pathlib import Path
from typing import Dict, Any

class Config:
    """Manages application configuration"""

    DEFAULT_CONFIG = {
        "journal_dir": "journals",
        "encryption_enabled": False,
        "organize_by": "month",  # 'month' or 'year'
        "default_editor": os.environ.get("EDITOR", "nano"),
        "date_format": "%Y-%m-%d %H:%M:%S",
        "mood_tracking": True,
    }

    def __init__(self, config_path: str = None):
        """Initialize configuration

        Args:
            config_path: Path to config file. Defaults to ~/.journal_config.json
        """
        if config_path is None:
            config_path = os.path.expanduser("~/.journal_config.json")

        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                # Merge with defaults to add any new keys
                return {**self.DEFAULT_CONFIG, **config}
            except json.JSONDecodeError:
                print(f"Warning: Invalid config file. Using defaults.")
                return self.DEFAULT_CONFIG.copy()
        return self.DEFAULT_CONFIG.copy()

    def save(self):
        """Save current configuration to file"""
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    def get(self, key: str, default=None):
        """Get a configuration value"""
        return self.config.get(key, default)

    def set(self, key: str, value: Any):
        """Set a configuration value"""
        self.config[key] = value
        self.save()

    @property
    def journal_dir(self) -> Path:
        """Get the journal directory path"""
        path = Path(self.config["journal_dir"])
        if not path.is_absolute():
            path = Path.home() / path
        path.mkdir(parents=True, exist_ok=True)
        return path
