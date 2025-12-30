"""CLI entry point for auto-unlock with KDE notifications."""

import asyncio
import logging
import sys

from ring_intercom.core.exceptions import AuthenticationError
from ring_intercom.infra.notifications.kde import KDENotificationService
from ring_intercom.infra.ring.service import RingService
from ring_intercom.usecases.auto_unlock import AutoUnlockUseCase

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

    def on_call_detected(device_id: str) -> None:
        """Show KDE notification when call is detected."""
        device_name = device_names.get(device_id, "Sconosciuto")
        logger.info(f"📞 Call detected from {device_name} ({device_id})")

        # Show notification asynchronously (non-blocking)
        async def show_notification() -> None:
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

        # Run notification in background
        asyncio.create_task(show_notification())

    def on_unlock_success(device_id: str) -> None:
        """Log successful unlock."""
        device_name = device_names.get(device_id, "Sconosciuto")
        logger.info(f"✅ Door unlocked successfully for {device_name} ({device_id})")

    def on_unlock_error(device_id: str, error: Exception) -> None:
        """Log unlock error."""
        device_name = device_names.get(device_id, "Sconosciuto")
        logger.error(f"❌ Failed to unlock {device_name} ({device_id}): {error}")

    # Create and execute use case
    use_case = AutoUnlockUseCase(
        service=service,
        on_call_detected=on_call_detected,
        on_unlock_success=on_unlock_success,
        on_unlock_error=on_unlock_error,
    )

    try:
        await service.connect()
        logger.info("✅ Connected to Ring service")

        # Pre-load device names
        await populate_device_names()

        logger.info("🔔 Listening for calls... Notifications will appear on your desktop.")
        await use_case.execute()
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
