from typing import List, Optional, Union
import json
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
from functools import lru_cache

class Settings(BaseSettings):
    """Application configuration sourced from environment variables or `.env` files."""
    
    # These are the default settings; can be overridden by .env
    mode: str = "both"  # Options: gui, server, both. "gui" and "server" are command-line arguments, 
                        # "both" is set after choice in startup setup window (local/remote)
    server_host: str = "127.0.0.1"
    server_port: int = 8000
    allowed_origins: List[str] = Field(default_factory=lambda: ["*"])
    allowed_tokens: List[str] = Field(default_factory=list)
    database_url: Optional[str] = None  # e.g. sqlite:///./backtesting.db
    local_database_path: str = "./backtesting.db"
    log_level: str = "INFO"
    data_folder_path: str = "./data"
    # Single-user bearer token for API auth; set in .env as AUTH_TOKEN
    auth_token: str = ""
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_allowed_origins(cls, value):
        """Normalize the ``allowed_origins`` value into a list of strings.

        Args:
            value: Raw environment value, potentially already a list or JSON string.

        Returns:
            list[str]: Sanitized list of non-empty origins.

        Raises:
            ValueError: If a JSON string is supplied but does not parse to a list.
        """
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
                if isinstance(parsed, list):
                    return [str(x).strip() for x in parsed if isinstance(x, str) and x.strip()]
                raise ValueError("ALLOWED_ORIGINS must be a JSON list")
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON for ALLOWED_ORIGINS: {e}")
        elif isinstance(value, list):
            return value
        return ["*"]

    @field_validator("allowed_tokens", mode="before")
    @classmethod
    def parse_allowed_tokens(cls, value):
        """Normalize the ``allowed_tokens`` value into a list of bearer tokens.

        Args:
            value: Raw environment value, potentially already a list or JSON string.

        Returns:
            list[str]: Sanitized list of bearer tokens.

        Raises:
            ValueError: If a JSON string is supplied but does not parse to a list.
        """
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
                if isinstance(parsed, list):
                    return [str(x).strip() for x in parsed if isinstance(x, str) and x.strip()]
                raise ValueError("ALLOWED_TOKENS must be a JSON list")
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON for ALLOWED_TOKENS: {e}")
        elif isinstance(value, list):
            return value
        return []

    def as_dict(self) -> dict:
        """Return a sanitized dict representation suitable for structured logging."""
        return {
            "server_host": self.server_host,
            "server_port": self.server_port,
            "allowed_origins": self.allowed_origins,
            "allowed_tokens": len(self.allowed_tokens),  # Count only, not values
            "database_url": self.database_url,
            "local_database_path": self.local_database_path,
            "log_level": self.log_level,
            "auth_token": bool(self.auth_token),  # do not log actual token
        }

@lru_cache
def get_settings() -> Settings:
    """Return the cached ``Settings`` instance for reuse across modules."""
    return Settings()

def refresh_settings():
    """Clear the cached settings and reload them from the environment."""
    get_settings.cache_clear()
    return get_settings()