"""Configuration management for AI Procedure Creator."""

import yaml
from pathlib import Path
from typing import Dict, Any
import os


class Config:
    """Configuration loader and manager."""

    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize configuration from YAML file.

        Args:
            config_path: Path to the configuration YAML file
        """
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self._load_config()

    def _load_config(self) -> None:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")

        with open(self.config_path, 'r') as f:
            self._config = yaml.safe_load(f)

    @property
    def model_name(self) -> str:
        """Get the AI model name."""
        return self._config.get('model', {}).get('name', 'gemini-2.5-flash')

    @property
    def upload_polling_interval(self) -> int:
        """Get the upload polling interval in seconds."""
        return self._config.get('model', {}).get('upload_polling_interval', 5)

    @property
    def frame_extraction_interval(self) -> int:
        """Get the frame extraction interval in seconds."""
        return self._config.get('video', {}).get('frame_extraction_interval', 2)

    @property
    def default_video_path(self) -> str:
        """Get the default video input path."""
        return self._config.get('video', {}).get('default_input_path', 'video.mp4')

    @property
    def frames_directory(self) -> Path:
        """Get the frames output directory."""
        path = self._config.get('output', {}).get('frames_directory', './frames/')
        return Path(path)

    @property
    def screenshots_directory(self) -> Path:
        """Get the screenshots output directory."""
        path = self._config.get('output', {}).get('screenshots_directory', './screenshots/')
        return Path(path)

    @property
    def default_document_path(self) -> str:
        """Get the default document output path."""
        return self._config.get('output', {}).get('default_document_path', 'procedure.md')

    @property
    def video_analysis_prompt(self) -> str:
        """Get the video analysis prompt."""
        return self._config.get('prompts', {}).get('video_analysis', '')

    @property
    def frame_matching_prompt(self) -> str:
        """Get the frame matching prompt template."""
        return self._config.get('prompts', {}).get('frame_matching', '')

    def ensure_directories(self) -> None:
        """Create output directories if they don't exist."""
        self.frames_directory.mkdir(parents=True, exist_ok=True)
        self.screenshots_directory.mkdir(parents=True, exist_ok=True)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value by key.

        Args:
            key: Configuration key (supports dot notation for nested values)
            default: Default value if key is not found

        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value


def load_config(config_path: str = "config.yaml") -> Config:
    """
    Load configuration from file.

    Args:
        config_path: Path to the configuration file

    Returns:
        Config object
    """
    return Config(config_path)
