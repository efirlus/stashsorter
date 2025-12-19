"""
Configuration module for Stash Sorter.

Loads environment variables from .env file and provides
a Config class to access configuration values.
"""

import os
from pathlib import Path
from dotenv import load_dotenv


class ConfigError(Exception):
    """Exception raised for configuration errors."""
    pass


class Config:
    """
    Configuration class that loads and validates environment variables.

    Required environment variables:
        STASH_URL: StashApp GraphQL endpoint URL
        STASH_API_KEY: API key for authentication

    Optional environment variables:
        DRY_RUN: Enable dry-run mode (default: False)
        LOG_LEVEL: Logging level (default: INFO)
        TIMEOUT: Request timeout in seconds (default: 30)
        MAX_RETRIES: Maximum number of retry attempts (default: 3)
    """

    def __init__(self, env_file: str = ".env"):
        """
        Initialize configuration by loading .env file.

        Args:
            env_file: Path to the .env file (default: ".env")

        Raises:
            ConfigError: If required environment variables are missing or invalid
        """
        # Load .env file
        env_path = Path(env_file)
        if env_path.exists():
            load_dotenv(env_path)
        else:
            # Try to load from project root
            project_root = Path(__file__).parent.parent
            env_path = project_root / env_file
            if env_path.exists():
                load_dotenv(env_path)

        # Load and validate configuration
        self._load_config()
        self._validate_config()

    def _load_config(self):
        """Load configuration from environment variables."""
        # Required variables
        self.stash_url = os.getenv("STASH_URL")
        self.stash_api_key = os.getenv("STASH_API_KEY")

        # Optional variables with defaults
        self.dry_run = self._parse_bool(os.getenv("DRY_RUN", "false"))
        self.log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        self.timeout = self._parse_int(os.getenv("TIMEOUT", "30"))
        self.max_retries = self._parse_int(os.getenv("MAX_RETRIES", "3"))

    def _validate_config(self):
        """
        Validate required configuration values.

        Raises:
            ConfigError: If validation fails
        """
        errors = []

        # Validate STASH_URL
        if not self.stash_url:
            errors.append("STASH_URL is required but not set in .env file")
        elif not self.stash_url.startswith(("http://", "https://")):
            errors.append(f"STASH_URL must start with http:// or https://, got: {self.stash_url}")

        # Validate STASH_API_KEY
        if not self.stash_api_key:
            errors.append("STASH_API_KEY is required but not set in .env file")
        elif len(self.stash_api_key) < 10:
            errors.append("STASH_API_KEY appears to be invalid (too short)")

        # Validate LOG_LEVEL
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level not in valid_log_levels:
            errors.append(f"LOG_LEVEL must be one of {valid_log_levels}, got: {self.log_level}")

        # Validate TIMEOUT
        if self.timeout <= 0:
            errors.append(f"TIMEOUT must be positive, got: {self.timeout}")

        # Validate MAX_RETRIES
        if self.max_retries < 0:
            errors.append(f"MAX_RETRIES must be non-negative, got: {self.max_retries}")

        # Raise exception if there are any errors
        if errors:
            error_message = "Configuration validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
            raise ConfigError(error_message)

    @staticmethod
    def _parse_bool(value: str) -> bool:
        """
        Parse a string as a boolean.

        Args:
            value: String value to parse

        Returns:
            Boolean value
        """
        return value.lower() in ("true", "1", "yes", "on")

    @staticmethod
    def _parse_int(value: str) -> int:
        """
        Parse a string as an integer.

        Args:
            value: String value to parse

        Returns:
            Integer value

        Raises:
            ConfigError: If parsing fails
        """
        try:
            return int(value)
        except ValueError:
            raise ConfigError(f"Invalid integer value: {value}")

    def __repr__(self) -> str:
        """Return a string representation of the configuration."""
        return (
            f"Config("
            f"stash_url={self.stash_url!r}, "
            f"dry_run={self.dry_run}, "
            f"log_level={self.log_level!r}, "
            f"timeout={self.timeout}, "
            f"max_retries={self.max_retries})"
        )


# Global config instance (initialized on first import)
_config = None


def get_config(reload: bool = False) -> Config:
    """
    Get the global configuration instance.

    Args:
        reload: If True, reload configuration from .env file

    Returns:
        Config instance

    Example:
        >>> config = get_config()
        >>> print(config.stash_url)
        http://localhost:9999/graphql
    """
    global _config
    if _config is None or reload:
        _config = Config()
    return _config


if __name__ == "__main__":
    # Test configuration loading
    try:
        config = get_config()
        print("Configuration loaded successfully!")
        print(config)
    except ConfigError as e:
        print(f"Configuration error: {e}")
