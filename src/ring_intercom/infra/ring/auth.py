import getpass
import json
import os
from pathlib import Path
from typing import Any

from oauthlib.oauth2 import MissingTokenError
from ring_doorbell import Auth, Requires2FAError, Ring

TOKEN_FILE = Path(os.getenv("RING_TOKEN_FILE", "ring_token_cache.json"))


def token_updated(token: Any) -> None:
    """Callback function to save the updated token to a file."""
    TOKEN_FILE.write_text(json.dumps(token))
    print(f"Token updated and saved to {TOKEN_FILE}")


def main() -> None:
    print("=== Ring Intercom Authentication Setup ===")

    if TOKEN_FILE.exists():
        print(f"Found existing token file: {TOKEN_FILE}")
        try:
            auth = Auth(
                "ring-intercom-opener/1.0", json.loads(TOKEN_FILE.read_text()), token_updated
            )
            ring = Ring(auth)
            ring.update_data()  # type: ignore
            print("Successfully connected with existing token!")
            if hasattr(ring, "auth") and hasattr(ring.auth, "get_hardware_id"):
                print(
                    f"Logged in as: {ring.auth.get_hardware_id()}"
                )  # Hardware ID or similar check
            return
        except (MissingTokenError, Exception) as e:
            print(f"Token expired or invalid ({e}). Re-authenticating...")

    username = input("Ring Email: ")
    password = getpass.getpass("Ring Password: ")

    auth = Auth("ring-intercom-opener/1.0", None, token_updated)

    try:
        auth.fetch_token(username, password)  # type: ignore
    except (MissingTokenError, Requires2FAError):
        try:
            auth.fetch_token(username, password, otp_code=input("2FA Code: "))  # type: ignore
        except (MissingTokenError, Requires2FAError) as e:
            print(f"Authentication failed: {e}")
            return

    ring = Ring(auth)
    ring.update_data()  # type: ignore
    print("Authentication successful!")
    print(f"Token saved to {TOKEN_FILE}")

    # List devices to verify
    print("\nDiscovered Devices:")
    devices = ring.devices()
    # Handle generic access if specific keys aren't guaranteed
    if hasattr(devices, "authorized_doorbots"):
        for dev in devices["authorized_doorbots"]:
            print(f"- {dev.name} ({dev.kind}) - ID: {dev.id}")
    elif isinstance(devices, dict):
        for k, v in devices.items():
            print(f"Category {k}: {len(v)} devices")


if __name__ == "__main__":
    main()
