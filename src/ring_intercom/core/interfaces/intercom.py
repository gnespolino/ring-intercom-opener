from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from typing import Any


class IntercomService(ABC):
    """Abstract interface for Intercom operations."""

    @abstractmethod
    async def connect(self) -> None:
        """Establish connection to the intercom service."""
        pass

    @abstractmethod
    async def get_devices(self) -> list[Any]:
        """Get all available devices."""
        pass

    @abstractmethod
    async def find_intercom_device(self) -> Any | None:
        """Find the first intercom device available."""
        pass

    @abstractmethod
    async def unlock_door(self, device_id: str) -> None:
        """Unlock the door for the given device ID."""
        pass

    @abstractmethod
    async def listen_for_calls(self, on_call: Callable[[str], Awaitable[None]]) -> None:
        """
        Listen for incoming calls (dings) and trigger the callback.

        Args:
            on_call: An async function that takes the device_id as an argument.
        """
        pass
