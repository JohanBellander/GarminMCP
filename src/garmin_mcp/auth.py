"""Authentication and token management for Garmin Connect."""

import logging
import os
import sys
from getpass import getpass
from pathlib import Path
from typing import Any

from garminconnect import Garmin

logger = logging.getLogger(__name__)

_client: Garmin | None = None


def get_tokenstore_path() -> str:
    """Get the resolved token store path from environment or default."""
    tokenstore = os.getenv("GARMIN_TOKEN_STORE", "~/.garminconnect")
    return str(Path(tokenstore).expanduser().resolve())


def get_client() -> Garmin:
    """Get a lazily-initialized singleton Garmin client.

    Loads saved tokens from the token store directory.
    Raises an error if tokens are missing or expired.
    """
    global _client
    if _client is None:
        tokenstore_path = get_tokenstore_path()
        logger.info("Loading Garmin tokens from %s", tokenstore_path)
        _client = Garmin()
        _client.login(tokenstore_path)
        logger.info("Garmin client authenticated successfully")
    return _client


def safe_garmin_call(func, *args, **kwargs) -> tuple[bool, Any, str | None]:
    """Wrapper for Garmin API calls with error handling.

    Returns:
        A tuple of (success, result_data, error_message).
    """
    from garminconnect import (
        GarminConnectAuthenticationError,
        GarminConnectConnectionError,
        GarminConnectTooManyRequestsError,
    )

    try:
        result = func(*args, **kwargs)
        return True, result, None
    except GarminConnectAuthenticationError:
        return (
            False,
            None,
            "Authentication failed. Please re-run garmin-mcp-setup to refresh tokens.",
        )
    except GarminConnectTooManyRequestsError:
        return (
            False,
            None,
            "Rate limit exceeded. Please wait a few minutes before trying again.",
        )
    except GarminConnectConnectionError as e:
        return False, None, f"Connection error: {e}"
    except Exception as e:
        return False, None, f"Unexpected error: {e}"


def setup_cli() -> None:
    """Interactive CLI to authenticate with Garmin Connect and save tokens.

    This is the entry point for the `garmin-mcp-setup` command.
    """
    print("Garmin Connect MCP Server - Authentication Setup")
    print("=" * 50)

    email = input("Garmin email: ")
    password = getpass("Garmin password: ")

    tokenstore_path = get_tokenstore_path()
    print(f"\nTokens will be saved to: {tokenstore_path}")

    try:
        client = Garmin(email, password, return_on_mfa=True)
        result1, result2 = client.login()

        if result1 == "needs_mfa":
            mfa_code = input("MFA code: ")
            client.resume_login(result2, mfa_code)

        client.garth.dump(tokenstore_path)
        print(f"\nTokens saved successfully to {tokenstore_path}")
        print("The MCP server is ready to use.")
    except Exception as e:
        print(f"\nAuthentication failed: {e}", file=sys.stderr)
        sys.exit(1)
