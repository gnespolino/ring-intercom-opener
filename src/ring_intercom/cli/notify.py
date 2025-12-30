"""CLI entry point for manual unlock with KDE notifications."""

import asyncio
import logging
import sys

from ring_intercom.core.exceptions import AuthenticationError
from ring_intercom.infra.notifications.kde import KDENotificationService
from ring_intercom.infra.ring.service import RingService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)


async def main() -> None:
    """Run the auto-unlock daemon with KDE notifications."""
    logger.info("Ring Intercom Auto-Opener with KDE Notifications Starting...")

    service = RingService()
    notification_service = KDENotificationService()

    # Store device name for notifications
    device_names: dict[str, str] = {}

    async def populate_device_names() -> None:
        """Pre-load device names for faster notification display."""
        try:
            devices = await service.get_devices()
            for device in devices:
                device_names[str(device.id)] = device.name
            logger.info(f"Loaded {len(device_names)} device names")
        except Exception as e:
            logger.warning(f"Failed to pre-load device names: {e}")

    async def on_call_detected(device_id: str) -> None:
        """Show KDE notification when call is detected."""
        device_name = device_names.get(device_id, "Sconosciuto")
        logger.info(f"📞 Call detected from {device_name} ({device_id})")

        async def handle_open_clicked() -> None:
            """Handle when user clicks 'Apri' button."""
            logger.info(f"🚪 User clicked 'Apri' - unlocking {device_name}")
            try:
                await service.unlock_door(device_id)
                logger.info(f"✅ Door unlocked for {device_name}")
            except Exception as e:
                logger.error(f"❌ Failed to unlock: {e}")

        await notification_service.show_call_notification(
            device_name=device_name,
            device_id=device_id,
            on_open_clicked=handle_open_clicked,
        )

    try:
        await service.connect()
        logger.info("✅ Connected to Ring service")

        # Pre-load device names
        await populate_device_names()

        logger.info("🔔 Listening for calls... Notifications will appear on your desktop.")
        logger.info("   Click 'Apri' on the notification to unlock the door.")

        # Listen for calls and show notifications (no auto-unlock)
        await service.listen_for_calls(on_call=on_call_detected)
    except AuthenticationError as e:
        logger.error(f"❌ Authentication error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("⏹️  Stopping service...")
    finally:
        await notification_service.close()
        await service.close()


if __name__ == "__main__":
    asyncio.run(main())
