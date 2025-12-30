import asyncio
import json
import logging
import os
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

from ring_doorbell import Auth, Ring

from ring_intercom.core.exceptions import AuthenticationError, DeviceNotFoundError, UnlockError
from ring_intercom.core.interfaces.intercom import IntercomService

logger = logging.getLogger(__name__)

TOKEN_FILE = Path(os.getenv("RING_TOKEN_FILE", "ring_token_cache.json"))


def token_updated(token: Any) -> None:
    TOKEN_FILE.write_text(json.dumps(token))


class RingService(IntercomService):  # type: ignore[misc]
    def __init__(self) -> None:
        self._ring: Ring | None = None
        self._auth: Auth | None = None

    async def close(self) -> None:
        """Close the underlying session if possible."""
        if self._ring and self._ring.auth:
            try:
                # Based on inspection, async_close is the correct method
                if hasattr(self._ring.auth, "async_close"):
                    await self._ring.auth.async_close()

                # Give aiohttp a tiny bit of time to close underlying connectors
                await asyncio.sleep(0.1)
            except Exception:
                # Fail silently during cleanup
                pass

    async def connect(self) -> None:
        """Establish connection to the Ring service."""
        await self._get_connection()

    async def get_devices(self) -> list[Any]:
        """Get all available devices."""
        ring = await self._get_connection()
        return self.get_all_devices(ring)

    async def find_intercom_device(self) -> Any | None:
        """Find the first intercom device available."""
        all_devices = await self.get_devices()

        # Priority search: look for explicit 'intercom' kind first
        for dev in all_devices:
            if dev.kind in ["intercom", "hp_cam_v1", "doorbell_scallop_lite"]:
                return dev

        # Fallback: check for 'intercom' in kind string
        for dev in all_devices:
            if "intercom" in dev.kind:
                return dev

        # Last fallback: return first available device
        if all_devices:
            logger.warning("No explicit 'intercom' kind found. Returning first available device.")
            return all_devices[0]

        return None

    async def _get_connection(self) -> Ring:
        if self._ring:
            return self._ring

        if not TOKEN_FILE.exists():
            raise AuthenticationError(
                f"Token file not found at {TOKEN_FILE}. Please run 'just auth' first."
            )

        try:
            auth = Auth(
                "ring-intercom-opener/1.0", json.loads(TOKEN_FILE.read_text()), token_updated
            )
            self._ring = Ring(auth)
            await self._ring.async_update_data()
            return self._ring
        except (json.JSONDecodeError, KeyError) as e:
            raise AuthenticationError(f"Invalid token file format: {e}") from e
        except Exception as e:
            raise AuthenticationError(f"Failed to connect to Ring service: {e}") from e

    def get_all_devices(self, ring: Ring) -> list[Any]:
        all_devices = []
        devices_data = ring.devices()
        categories = ["doorbots", "authorized_doorbots", "stickup_cams", "chimes", "other"]

        for cat in categories:
            if hasattr(devices_data, cat):
                dev_list = getattr(devices_data, cat)
                if dev_list:
                    all_devices.extend(dev_list)

        # Fallback dictionary access
        if not all_devices and hasattr(devices_data, "get"):
            for cat in categories:
                dev_list = devices_data.get(cat, [])
                if dev_list:
                    all_devices.extend(dev_list)

        return all_devices

    async def unlock_door(self, device_id: str) -> None:
        ring = await self._get_connection()
        all_devices = self.get_all_devices(ring)

        target_device = next(
            (d for d in all_devices if str(d.id) == str(device_id)),
            None,
        )

        if not target_device:
            raise DeviceNotFoundError(f"Device with ID {device_id} not found.")

        logger.info(f"Attempting to unlock door for device: {target_device.name}")
        try:
            # Try async open door if available
            if hasattr(target_device, "async_open_door"):
                await target_device.async_open_door()
            else:
                # Fallback to sync open_door
                logger.warning("async_open_door not found, trying sync open_door")
                target_device.open_door()

            logger.info("Door unlock command sent successfully.")
        except Exception as e:
            raise UnlockError(f"Failed to unlock door for device {device_id}: {e}") from e

    async def listen_for_calls(self, on_call: Callable[[str], Awaitable[None]]) -> None:
        logger.info("Starting polling loop for incoming calls...")
        ring = await self._get_connection()

        while True:
            try:
                # Refresh data asynchronously
                await ring.async_update_data()

                all_devices = self.get_all_devices(ring)

                for device in all_devices:
                    # Check for alert on the device
                    if hasattr(device, "alert") and device.alert:
                        alert = device.alert
                        kind = alert.get("kind")

                        if kind in ["ding", "intercom_ding"]:
                            device_id = device.id
                            logger.info(
                                f"Incoming call detected on device {device.name} "
                                f"({device_id})! Kind: {kind}"
                            )

                            await on_call(str(device_id))

                            await asyncio.sleep(10)

            except Exception as e:
                logger.error(f"Error in polling loop: {e}")

            await asyncio.sleep(2)
