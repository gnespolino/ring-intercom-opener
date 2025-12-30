"""KDE notification service using DBus."""

import asyncio
import logging
from collections.abc import Awaitable, Callable
from typing import Any

from dbus_next import BusType, Message, MessageType, Variant  # type: ignore[attr-defined]
from dbus_next.aio import MessageBus  # type: ignore[attr-defined]

from ring_intercom.core.interfaces.notification import NotificationService

logger = logging.getLogger(__name__)


class KDENotificationService(NotificationService):  # type: ignore[misc]
    """KDE Plasma notification service using DBus with action buttons."""

    NOTIFICATION_BUS_NAME = "org.freedesktop.Notifications"
    NOTIFICATION_OBJECT_PATH = "/org/freedesktop/Notifications"
    NOTIFICATION_INTERFACE = "org.freedesktop.Notifications"

    def __init__(self) -> None:
        self._bus: MessageBus | None = None
        self._pending_callbacks: dict[int, Callable[[], Awaitable[None]]] = {}
        self._monitor_task: asyncio.Task[None] | None = None

    async def _get_bus(self) -> MessageBus:
        """Get or create DBus session bus."""
        if self._bus is None:
            self._bus = await MessageBus(bus_type=BusType.SESSION).connect()
        return self._bus

    async def show_call_notification(
        self,
        device_name: str,
        device_id: str,
        on_open_clicked: Callable[[], Awaitable[None]],
    ) -> None:
        """
        Show a KDE Plasma notification with "Apri" action button.

        Uses DBus to communicate with KDE's notification system.
        """
        try:
            bus = await self._get_bus()

            # Prepare notification parameters
            app_name = "Ring Intercom"
            replaces_id = 0  # 0 means new notification
            app_icon = "call-start"
            summary = "🔔 Citofono in arrivo!"
            body = f"Chiamata da: <b>{device_name}</b>"
            actions = ["open", "Apri"]  # [action_id, label, ...]

            # Hints (must be dict of Variant)
            hints = {
                "urgency": Variant("y", 2),  # byte: 0=low, 1=normal, 2=critical
                "category": Variant("s", "im.received"),
            }

            expire_timeout = 30000  # 30 seconds in milliseconds

            # Send notification
            reply = await bus.call(
                Message(
                    destination=self.NOTIFICATION_BUS_NAME,
                    path=self.NOTIFICATION_OBJECT_PATH,
                    interface=self.NOTIFICATION_INTERFACE,
                    member="Notify",
                    signature="susssasa{sv}i",
                    body=[
                        app_name,
                        replaces_id,
                        app_icon,
                        summary,
                        body,
                        actions,
                        hints,
                        expire_timeout,
                    ],
                )
            )

            if reply and reply.message_type == MessageType.METHOD_RETURN:
                notification_id = reply.body[0]
                logger.info(f"✅ Notification {notification_id} shown for {device_name}")

                # Store callback
                self._pending_callbacks[notification_id] = on_open_clicked
                logger.info(f"📌 Callback stored for notification {notification_id}")
                logger.info(f"📋 Current pending callbacks: {list(self._pending_callbacks.keys())}")

                # Start monitoring for action signals if not already running
                if self._monitor_task is None or self._monitor_task.done():
                    logger.info("🚀 Starting action signal monitor task")
                    self._monitor_task = asyncio.create_task(self._monitor_action_signals())
                else:
                    logger.info("ℹ️  Action signal monitor already running")

            else:
                logger.error(f"Failed to show notification: {reply}")

        except Exception as e:
            logger.error(f"Failed to show notification: {e}", exc_info=True)

    async def _monitor_action_signals(self) -> None:
        """Monitor DBus signals for notification actions."""
        try:
            bus = await self._get_bus()
            logger.info("🔍 Started monitoring DBus signals for notification actions")

            # Add explicit match rule for ActionInvoked signals
            match_rule = (
                f"type='signal',"
                f"interface='{self.NOTIFICATION_INTERFACE}',"
                f"member='ActionInvoked'"
            )

            logger.info(f"📡 Adding DBus match rule: {match_rule}")

            # Add match rule using DBus AddMatch method
            await bus.call(
                Message(
                    destination="org.freedesktop.DBus",
                    path="/org/freedesktop/DBus",
                    interface="org.freedesktop.DBus",
                    member="AddMatch",
                    signature="s",
                    body=[match_rule],
                )
            )
            logger.info("✅ DBus match rule added successfully")

            # Subscribe to ActionInvoked signal
            def handle_action_invoked(notification_id: int, action_key: str) -> None:
                """Handle ActionInvoked signal."""
                logger.info(
                    f"📨 ActionInvoked signal received: ID={notification_id}, action={action_key}"
                )
                logger.info(f"📋 Pending callbacks: {list(self._pending_callbacks.keys())}")

                if action_key == "open":
                    if notification_id in self._pending_callbacks:
                        logger.info(f"✅ Found callback for notification {notification_id}")
                        callback = self._pending_callbacks.pop(notification_id)

                        # Execute callback in event loop
                        logger.info(f"🚀 Executing callback for notification {notification_id}")
                        asyncio.create_task(callback())  # type: ignore[arg-type]
                    else:
                        logger.warning(f"⚠️  No callback found for notification {notification_id}")
                else:
                    logger.info(f"ℹ️  Action '{action_key}' ignored (not 'open')")

            # Add match rule for ActionInvoked signals
            def message_handler(msg: Any) -> None:
                """Handle all DBus messages."""
                logger.debug(
                    f"📬 DBus message: type={msg.message_type}, "
                    f"interface={msg.interface}, member={msg.member}"
                )

                if msg.message_type == MessageType.SIGNAL:
                    logger.debug(f"🔔 Signal received: {msg.interface}.{msg.member}")

                    if (
                        msg.interface == self.NOTIFICATION_INTERFACE
                        and msg.member == "ActionInvoked"
                    ):
                        logger.info("🎯 ActionInvoked signal detected!")
                        handle_action_invoked(msg.body[0], msg.body[1])

            bus.add_message_handler(message_handler)
            logger.info("✅ Message handler registered successfully")

            # Keep the monitor alive
            while True:
                await asyncio.sleep(1)

        except Exception as e:
            logger.error(f"Error monitoring notification actions: {e}", exc_info=True)

    async def close(self) -> None:
        """Close DBus connection."""
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass

        if self._bus:
            self._bus.disconnect()  # type: ignore[no-untyped-call]
            self._bus = None
