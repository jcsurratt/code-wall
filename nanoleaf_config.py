"""Centralized configuration for Nanoleaf scripts."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class NanoleafConfig:
    host: str
    token: str | None
    port: int = 16021
    api_version: str = "v1"
    timeout_seconds: int = 5
    retry_attempts: int = 3
    retry_backoff_seconds: float = 0.4

    @property
    def api_base_url(self) -> str:
        return f"http://{self.host}:{self.port}/api/{self.api_version}"

    @property
    def auth_base_url(self) -> str:
        if not self.token:
            raise ValueError(
                "NANOLEAF_AUTH_TOKEN is required for authenticated API calls.")
        return f"{self.api_base_url}/{self.token}"


def _load_env_file(env_path: Path) -> None:
    """Load .env values into process env if variables are not already set."""
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _float_env(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError:
        return default


def load_config(require_token: bool = True) -> NanoleafConfig:
    _load_env_file(Path(".env"))

    host = os.getenv("NANOLEAF_HOST", "").strip()
    token = os.getenv("NANOLEAF_AUTH_TOKEN", "").strip() or None
    port = _int_env("NANOLEAF_PORT", 16021)
    api_version = os.getenv("NANOLEAF_API_VERSION", "v1").strip() or "v1"
    timeout_seconds = _int_env("NANOLEAF_TIMEOUT_SECONDS", 5)
    retry_attempts = _int_env("NANOLEAF_RETRY_ATTEMPTS", 3)
    retry_backoff_seconds = _float_env("NANOLEAF_RETRY_BACKOFF_SECONDS", 0.4)

    if not host:
        raise ValueError("Missing required env var: NANOLEAF_HOST")
    if require_token and not token:
        raise ValueError("Missing required env var: NANOLEAF_AUTH_TOKEN")

    return NanoleafConfig(
        host=host,
        token=token,
        port=port,
        api_version=api_version,
        timeout_seconds=timeout_seconds,
        retry_attempts=max(1, retry_attempts),
        retry_backoff_seconds=max(0.0, retry_backoff_seconds),
    )
