"""
AI Reiner Configuration Module

Manages application configuration from environment variables and config files.
"""

import os
from pathlib import Path
from typing import Optional, List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        env_prefix="REFINER_",
    )

    # Server
    host: str = Field(default="127.0.0.1", description="Server host")
    port: int = Field(default=7654, description="Server port")
    api_key: Optional[str] = Field(default=None, description="Optional API key for client authentication")

    # LLM Configuration
    llm_provider: str = Field(default="mock", description="LLM provider: mock, local, anthropic, openai, deepseek")
    llm_model: str = Field(default="", description="LLM model name (auto-detected from provider if empty)")
    local_model_path: Optional[str] = Field(default=None, description="Path to local GGUF model file")
    max_tokens: int = Field(default=4096, description="Maximum tokens for LLM response")
    temperature: float = Field(default=0.3, description="LLM temperature (0-2)")
    timeout: int = Field(default=120, description="LLM request timeout in seconds")
    retry_attempts: int = Field(default=2, description="Number of retry attempts")

    # Paths
    data_dir: Path = Field(default=Path.home() / ".refiner", description="Data storage directory")
    output_dir: Path = Field(default=Path.home() / "AI_Knowledge", description="Markdown output directory")
    templates_dir: Path = Field(default=Path.home() / ".refiner" / "templates", description="Custom templates directory")
    log_file: Path = Field(default=Path.home() / ".refiner" / "logs" / "refiner.log", description="Log file path")

    # Processing
    max_concurrent: int = Field(default=3, description="Maximum concurrent tasks")
    retention_days: int = Field(default=90, description="Retention days for raw data")

    # Features
    auto_mermaid: bool = Field(default=True, description="Auto-generate Mermaid diagrams")
    auto_table: bool = Field(default=True, description="Auto-extract data tables")
    code_extraction: bool = Field(default=True, description="Extract code blocks")

    # Logging
    log_level: str = Field(default="INFO", description="Log level: DEBUG, INFO, WARN, ERROR")

    # Git
    git_auto_commit: bool = Field(default=False, description="Auto-commit to Git")
    git_auto_push: bool = Field(default=False, description="Auto-push to remote")
    git_commit_template: str = Field(
        default="docs: refine {{ type }} - {{ title }}",
        description="Git commit message template"
    )

    @property
    def effective_model(self) -> str:
        """Get the effective model name based on provider."""
        if self.llm_model:
            return self.llm_model

        # Auto-detect model name from provider
        model_names = {
            "mock": "mock-model",
            "local": "Qwen2.5-3B-Instruct",
            "anthropic": "claude-sonnet-4-6",
            "openai": "gpt-4o",
            "deepseek": "deepseek-chat",
        }
        return model_names.get(self.llm_provider, "unknown")

    @property
    def anthropic_api_key(self) -> Optional[str]:
        """Get Anthropic API key from environment."""
        return os.getenv("ANTHROPIC_API_KEY")

    @property
    def openai_api_key(self) -> Optional[str]:
        """Get OpenAI API key from environment."""
        return os.getenv("OPENAI_API_KEY")

    @property
    def deepseek_api_key(self) -> Optional[str]:
        """Get DeepSeek API key from environment."""
        return os.getenv("DEEPSEEK_API_KEY")

    def get_api_key(self) -> str:
        """Get the appropriate API key based on the configured provider."""
        if self.llm_provider == "anthropic":
            key = self.anthropic_api_key
        elif self.llm_provider == "openai":
            key = self.openai_api_key
        elif self.llm_provider == "deepseek":
            key = self.deepseek_api_key
        else:
            raise ValueError(f"Unknown LLM provider: {self.llm_provider}")

        if not key:
            raise ValueError(
                f"API key not found for provider '{self.llm_provider}'. "
                f"Please set {self.llm_provider.upper()}_API_KEY environment variable."
            )
        return key

    def ensure_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

        # Create captures subdirectory
        (self.data_dir / "captures").mkdir(parents=True, exist_ok=True)

    def model_dump(self) -> dict:
        """Export settings as dictionary (excluding sensitive data)."""
        data = super().model_dump()
        # Remove API keys from output
        for key in list(data.keys()):
            if "api_key" in key.lower():
                del data[key]
        return data


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
        _settings.ensure_directories()
    return _settings


def reload_settings() -> Settings:
    """Force reload settings from environment."""
    global _settings
    _settings = None
    return get_settings()
