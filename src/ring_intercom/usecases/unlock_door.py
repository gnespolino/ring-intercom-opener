"""Use case for manually unlocking a door."""


from ring_intercom.core.exceptions import DeviceNotFoundError
from ring_intercom.core.interfaces.intercom import IntercomService


class UnlockDoorUseCase:
    """Use case for unlocking a specific device door."""

    def __init__(self, service: IntercomService) -> None:
        self.service = service

    async def execute(self, device_id: str | None = None) -> str:
        """
        Unlock a door for a specific device.

        Args:
            device_id: The device ID to unlock. If None, finds the first intercom device.

        Returns:
            The ID of the unlocked device.

        Raises:
            DeviceNotFoundError: If no suitable device is found.
        """
        await self.service.connect()

        if device_id is None:
            # Find first intercom device
            device = await self.service.find_intercom_device()
            if device is None:
                raise DeviceNotFoundError("No intercom device found.")
            device_id = str(device.id)

        await self.service.unlock_door(device_id)
        return device_id
