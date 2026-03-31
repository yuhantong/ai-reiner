"""
AI Reiner Configuration Management
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field


@dataclass
class ReinerConfig:
    """AI Reiner configuration."""

    # Server
    server_url: str = "http://localhost:7654"
    timeout: int = 120

    # Defaults
    default_type: str = "research"
    output_dir: str = "~/AI_Knowledge"
    auto_open: bool = True

    # Capture
    auto_detect_type: bool = True
    include_metadata: bool = True

    # Display
    show_progress: bool = True
    color_output: bool = True

    def __post_init__(self):
        """Expand paths and validate."""
        # Expand output directory
        self.output_dir = os.path.expanduser(self.output_dir)
        self.output_dir = os.path.expandvars(self.output_dir)

    @classmethod
    def from_file(cls, config_path: Optional[Path] = None) -> "ReinerConfig":
        """Load configuration from file."""
        if config_path is None:
            config_path = Path.home() / ".refiner" / "config.yaml"

        if not config_path.exists():
            return cls()

        with open(config_path) as f:
            data = yaml.safe_load(f) or {}

        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    def to_file(self, config_path: Optional[Path] = None):
        """Save configuration to file."""
        if config_path is None:
            config_path = Path.home() / ".refiner" / "config.yaml"

        config_path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "server_url": self.server_url,
            "timeout": self.timeout,
            "defaults": {
                "type": self.default_type,
                "output_dir": self.output_dir,
                "auto_open": self.auto_open,
            },
            "capture": {
                "auto_detect_type": self.auto_detect_type,
                "include_metadata": self.include_metadata,
            },
            "display": {
                "show_progress": self.show_progress,
                "color_output": self.color_output,
            },
        }

        with open(config_path, "w") as f:
            yaml.dump(data, f, default_flow_style=False)

    @classmethod
    def from_env(cls) -> "ReinerConfig":
        """Load configuration from environment variables."""
        return cls(
            server_url=os.getenv("REFINER_SERVER_URL", "http://localhost:7654"),
            timeout=int(os.getenv("REFINER_TIMEOUT", "120")),
            default_type=os.getenv("REFINER_DEFAULT_TYPE", "research"),
            output_dir=os.getenv("REFINER_OUTPUT_DIR", "~/AI_Knowledge"),
            auto_open=os.getenv("REFINER_AUTO_OPEN", "true").lower() == "true",
            auto_detect_type=os.getenv("REFINER_AUTO_DETECT_TYPE", "true").lower() == "true",
            include_metadata=os.getenv("REFINER_INCLUDE_METADATA", "true").lower() == "true",
            show_progress=os.getenv("REFINER_SHOW_PROGRESS", "true").lower() == "true",
            color_output=os.getenv("REFINER_COLOR_OUTPUT", "true").lower() == "true",
        )

    def merge(self, other: "ReinerConfig") -> "ReinerConfig":
        """Merge another config into this one."""
        for key in self.__dataclass_fields__:
            value = getattr(other, key)
            if value is not None and value != self.__dataclass_fields__[key].default:
                setattr(self, key, value)
        return self
