"""KDE notification service using DBus."""

import asyncio
import logging
from collections.abc import Awaitable, Callable

from ring_intercom.core.interfaces.notification import NotificationService

logger = logging.getLogger(__name__)


class KDENotificationService(NotificationService):  # type: ignore[misc]
    """KDE notification service using DBus and notify-send."""

    def __init__(self) -> None:
        self._pending_callbacks: dict[int, Callable[[], Awaitable[None]]] = {}
        self._notification_id = 0

    async def show_call_notification(
        self,
        device_name: str,
        device_id: str,
        on_open_clicked: Callable[[], Awaitable[None]],
    ) -> None:
        """
        Show a KDE notification with "Apri" button.

        Uses kdialog for interactive notifications with buttons.
        """
        title = "🔔 Citofono in arrivo!"
        message = f"Chiamata da: {device_name}\nDispositivo: {device_id}"

        try:
            # Use kdialog for interactive notification with buttons
            # kdialog --passivepopup is simpler but doesn't have actions
            # kdialog --yesno shows a dialog with Yes/No buttons
            result = await asyncio.create_subprocess_exec(
                "kdialog",
                "--title",
                title,
                "--yesno",
                f"{message}\n\nVuoi aprire il portone?",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            returncode = await result.wait()

            # returncode 0 = Yes clicked, 1 = No clicked, 2 = Closed
            if returncode == 0:
                logger.info(f"User clicked 'Apri' for device {device_id}")
                await on_open_clicked()
            else:
                logger.info(f"User clicked 'No' or closed notification for device {device_id}")

        except FileNotFoundError:
            # Fallback to notify-send if kdialog not available
            logger.warning("kdialog not found, falling back to notify-send")
            await self._show_simple_notification(title, message)
        except Exception as e:
            logger.error(f"Failed to show notification: {e}")

    async def _show_simple_notification(self, title: str, message: str) -> None:
        """Fallback to simple notify-send notification without actions."""
        try:
            await asyncio.create_subprocess_exec(
                "notify-send",
                "--urgency=critical",
                "--icon=call-start",
                "--app-name=Ring Intercom",
                title,
                message,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except Exception as e:
            logger.error(f"Failed to show simple notification: {e}")
