"""Notification service interface."""

from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable


class NotificationService(ABC):
    """Abstract interface for notification operations."""

    @abstractmethod
    async def show_call_notification(
        self,
        device_name: str,
        device_id: str,
        on_open_clicked: Callable[[], Awaitable[None]],
    ) -> None:
        """
        Show a notification for an incoming call with an action button.

        Args:
            device_name: Name of the device (e.g., "Intercom").
            device_id: ID of the device.
            on_open_clicked: Callback to execute when "Open" button is clicked.
        """
        pass
