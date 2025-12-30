"""Test CLI for KDE notifications without real Ring calls."""

import asyncio
import logging
import sys

from ring_intercom.infra.notifications.kde import KDENotificationService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)


async def main() -> None:
    """Test KDE notifications with simulated call."""
    logger.info("🧪 Testing KDE notifications (no Ring connection needed)...")

    notification_service = KDENotificationService()

    # Track if button was clicked
    button_clicked = asyncio.Event()

    # Simulate a call detected
    device_name = "Intercom (TEST)"
    device_id = "test-123"

    logger.info(f"📞 Simulating call from {device_name}...")

    async def handle_open_clicked() -> None:
        """Handle when user clicks 'Apri' button."""
        logger.info("🚪 User clicked 'Apri' button!")
        logger.info("✅ In a real scenario, this would unlock the door")
        logger.info(f"   → service.unlock_door('{device_id}')")
        button_clicked.set()

    try:
        # Show notification
        await notification_service.show_call_notification(
            device_name=device_name,
            device_id=device_id,
            on_open_clicked=handle_open_clicked,
        )

        logger.info("⏳ Notification shown. Waiting for user action (or 35 seconds timeout)...")
        logger.info("   Click 'Apri' to test the button, or wait for notification to expire.")

        # Wait for button click or timeout (35 seconds > 30 seconds notification timeout)
        try:
            await asyncio.wait_for(button_clicked.wait(), timeout=35.0)
            logger.info("✅ Test completed - Button was clicked!")
        except TimeoutError:
            logger.info("⏱️  Test completed - Notification expired without click")

    finally:
        # Clean up
        await notification_service.close()


if __name__ == "__main__":
    asyncio.run(main())
