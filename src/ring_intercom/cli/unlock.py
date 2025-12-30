"""CLI entry point for manual door unlock."""

import asyncio
import logging
import sys

from ring_intercom.core.exceptions import AuthenticationError, DeviceNotFoundError, UnlockError
from ring_intercom.infra.ring.service import RingService
from ring_intercom.usecases.list_devices import ListDevicesUseCase
from ring_intercom.usecases.unlock_door import UnlockDoorUseCase

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)


async def main() -> None:
    """Run the manual unlock tool."""
    logger.info("Manual Unlock Tool Starting...")

    service = RingService()

    try:
        # List devices first
        logger.info("Scanning for devices...")
        list_use_case = ListDevicesUseCase(service)
        devices = await list_use_case.execute()

        if not devices:
            logger.error("No devices found.")
            return

        # Display devices to user
        for device in devices:
            logger.info(f"  - Name: {device.name}, Kind: {device.kind}, ID: {device.id}")

        # Find intercom device
        unlock_use_case = UnlockDoorUseCase(service)

        # Get first intercom device for confirmation
        intercom_device = await service.find_intercom_device()
        if not intercom_device:
            logger.error("No suitable Intercom/Doorbot found to unlock.")
            return

        # Ask user confirmation
        logger.info(
            f"Selected device: {intercom_device.name} "
            f"({intercom_device.kind}) - ID: {intercom_device.id}"
        )
        confirmation = input(f"Unlock {intercom_device.name}? [y/N]: ")

        if confirmation.lower() != "y":
            logger.info("Unlock cancelled.")
            return

        # Execute unlock
        logger.info("Sending unlock command...")
        device_id = await unlock_use_case.execute()
        logger.info(f"Door unlocked successfully for device {device_id}")

    except AuthenticationError as e:
        logger.error(f"Authentication error: {e}")
        sys.exit(1)
    except DeviceNotFoundError as e:
        logger.error(f"Device error: {e}")
        sys.exit(1)
    except UnlockError as e:
        logger.error(f"Unlock error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        await service.close()


if __name__ == "__main__":
    asyncio.run(main())
