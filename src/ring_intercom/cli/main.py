"""CLI entry point for auto-unlock daemon mode."""

import asyncio
import logging
import sys

from ring_intercom.core.exceptions import AuthenticationError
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
    """Run the auto-unlock daemon."""
    logger.info("Ring Intercom Auto-Opener Service Starting...")

    service = RingService()

    # Define callbacks for use case events
    def on_call_detected(device_id: str) -> None:
        logger.info(f"Received call from device {device_id}. Opening door...")

    def on_unlock_success(device_id: str) -> None:
        logger.info(f"Door unlocked successfully for device {device_id}")

    def on_unlock_error(device_id: str, error: Exception) -> None:
        logger.error(f"Failed to unlock door for device {device_id}: {error}")

    # Create and execute use case
    use_case = AutoUnlockUseCase(
        service=service,
        on_call_detected=on_call_detected,
        on_unlock_success=on_unlock_success,
        on_unlock_error=on_unlock_error,
    )

    try:
        await use_case.execute()
    except AuthenticationError as e:
        logger.error(f"Authentication error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Stopping service...")
    finally:
        await service.close()


if __name__ == "__main__":
    asyncio.run(main())
