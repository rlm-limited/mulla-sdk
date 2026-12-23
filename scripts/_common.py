"""Shared helpers for the standalone Mulla test scripts

Every script loads ``.env`` from the repository root (or the current directory), builds an
AuthenticatedClient from the MULLA_* variables and prints results as readable JSON. Secrets are masked
in anything printed.

Run from the repository root:

    uv run python scripts/check_auth.py
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent

# Make `import mulla` work even when the package is not installed (plain `python scripts/x.py`).
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mulla import AuthenticatedClient, MullaAPIError  # noqa: E402
from mulla.types import Response  # noqa: E402


def load_env() -> None:
    """Load .env with python-dotenv if available, otherwise with a minimal KEY=VALUE parser"""
    candidates = [REPO_ROOT / ".env", Path.cwd() / ".env"]
    try:
        from dotenv import load_dotenv
    except ImportError:
        load_dotenv = None

    for path in candidates:
        if not path.is_file():
            continue
        if load_dotenv is not None:
            load_dotenv(path, override=False)
        else:
            for line in path.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
        return


def env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value is None:
        return default
    value = value.strip().strip('"').strip("'")
    return value or default


def env_float(name: str, default: float) -> float:
    value = env(name)
    return float(value) if value else default


def mask(value: str | None, keep: int = 4) -> str:
    """Show only the ends of a secret"""
    if not value:
        return "<not set>"
    if len(value) <= keep * 2:
        return "*" * len(value)
    return f"{value[:keep]}…{value[-keep:]} ({len(value)} chars)"


def build_client() -> AuthenticatedClient:
    """Build the client from the environment, exiting with a clear message if it is not configured"""
    load_env()
    try:
        client = AuthenticatedClient.from_env()
    except ValueError as exc:
        die(f"{exc}\nCopy .env.example to .env and fill it in.")
    return client


def base_parser(description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--raw", action="store_true", help="Print the full raw HTTP response body")
    return parser


def print_config(client: AuthenticatedClient) -> None:
    print(f"  base url   : {client.base_url}")
    if client.auth_mode == "api_key":
        print(f"  auth       : API key in {client.api_key_header_name}: {mask(client.api_secret)}")
    else:
        print(f"  auth       : JWT in {client.auth_header_name}: {mask(client.token)}")


def show(title: str, data: Any) -> None:
    print(f"\n== {title}")
    print(json.dumps(data, indent=2, default=str, ensure_ascii=False))


def show_response(title: str, response: Response[Any], raw: bool = False) -> None:
    """Print the outcome of a *_detailed call"""
    status = int(response.status_code)
    print(f"\n== {title}: HTTP {status}")
    if raw or not response.ok:
        try:
            print(json.dumps(json.loads(response.content), indent=2, ensure_ascii=False))
        except ValueError:
            print(response.content.decode(errors="replace") or "<empty body>")
    if response.error is not None:
        print(f"!! {response.error.message}")


def to_jsonable(model: Any) -> Any:
    if model is None:
        return None
    if hasattr(model, "to_dict"):
        return model.to_dict()
    return model


def warn(message: str) -> None:
    print(f"warning: {message}", file=sys.stderr)


def die(message: str, code: int = 1) -> None:
    print(f"error: {message}", file=sys.stderr)
    sys.exit(code)


def run(main) -> None:
    """Run a script's main(), turning API and network errors into a short message"""
    import httpx

    try:
        sys.exit(main() or 0)
    except MullaAPIError as exc:
        die(f"{exc}\n{json.dumps(exc.body, indent=2) if exc.body is not None else ''}")
    except httpx.HTTPError as exc:
        die(f"network error talking to Mulla: {exc!r}")
    except KeyboardInterrupt:
        print("\ninterrupted")
        sys.exit(130)
