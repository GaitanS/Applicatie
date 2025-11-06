"""Service for managing application configuration"""
import json
from pathlib import Path
from typing import Optional


class ConfigService:
    """Service for storing and retrieving application settings"""

    def __init__(self, config_file: str = "data/config.json"):
        self.config_file = Path(config_file)
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
        return {}

    def _save_config(self) -> bool:
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False

    def get_template_path(self) -> Optional[str]:
        """Get the Excel template file path"""
        return self.config.get('template_path')

    def set_template_path(self, path: str) -> bool:
        """Set the Excel template file path"""
        self.config['template_path'] = path
        return self._save_config()

    def get_autosave_interval(self) -> int:
        """Get autosave interval in seconds (default 30)"""
        return self.config.get('autosave_interval', 30)

    def set_autosave_interval(self, seconds: int) -> bool:
        """Set autosave interval in seconds"""
        self.config['autosave_interval'] = seconds
        return self._save_config()
