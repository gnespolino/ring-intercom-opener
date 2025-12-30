"""Use case for listing available Ring devices."""

from dataclasses import dataclass

from ring_intercom.core.interfaces.intercom import IntercomService


@dataclass
class DeviceInfo:
    """Device information DTO."""

    id: str
    name: str
    kind: str
    type_name: str


class ListDevicesUseCase:
    """Use case for retrieving all available Ring devices."""

    def __init__(self, service: IntercomService) -> None:
        self.service = service

    async def execute(self) -> list[DeviceInfo]:
        """
        List all available Ring devices.

        Returns:
            List of device information objects.
        """
        await self.service.connect()
        devices = await self.service.get_devices()

        return [
            DeviceInfo(
                id=str(device.id),
                name=device.name,
                kind=device.kind,
                type_name=type(device).__name__,
            )
            for device in devices
        ]
