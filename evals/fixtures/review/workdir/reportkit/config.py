"""Configuration helpers."""

DEFAULT_TIMEOUT = 30


def load_settings(raw):
    """Validate and normalize settings."""
    if "api_key" not in raw:
        raise ValueError("api_key is required")
    return {
        "api_key": raw["api_key"],
        "timeout": int(raw.get("timeout", DEFAULT_TIMEOUT)),
    }
