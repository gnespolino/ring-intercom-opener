"""Tests for UnlockDoorUseCase."""

import pytest

from ring_intercom.core.exceptions import DeviceNotFoundError
from ring_intercom.usecases.unlock_door import UnlockDoorUseCase
from tests.conftest import MockIntercomService


@pytest.mark.asyncio
async def test_unlock_door_with_device_id(
    mock_service_with_devices: MockIntercomService,
) -> None:
    """Test unlocking a specific device by ID."""
    use_case = UnlockDoorUseCase(mock_service_with_devices)

    device_id = await use_case.execute(device_id="123")

    assert device_id == "123"
    assert "123" in mock_service_with_devices.unlock_called_with


@pytest.mark.asyncio
async def test_unlock_door_auto_detect(
    mock_service_with_devices: MockIntercomService,
) -> None:
    """Test unlocking with auto-detection (finds intercom device)."""
    use_case = UnlockDoorUseCase(mock_service_with_devices)

    device_id = await use_case.execute(device_id=None)

    # Should find the intercom device (456)
    assert device_id == "456"
    assert "456" in mock_service_with_devices.unlock_called_with


@pytest.mark.asyncio
async def test_unlock_door_connects_to_service(mock_service: MockIntercomService) -> None:
    """Test that unlock_door connects to the service."""
    mock_service.devices = [MockIntercomService()]  # Add a device to avoid error

    use_case = UnlockDoorUseCase(mock_service)

    # This will fail because there's no real device, but we just want to check connect
    mock_service.devices = []
    try:
        await use_case.execute(device_id=None)
    except DeviceNotFoundError:
        pass

    assert mock_service.connected is True


@pytest.mark.asyncio
async def test_unlock_door_raises_error_when_no_device(
    mock_service: MockIntercomService,
) -> None:
    """Test that unlock_door raises error when no device is found."""
    use_case = UnlockDoorUseCase(mock_service)

    with pytest.raises(DeviceNotFoundError, match="No intercom device found"):
        await use_case.execute(device_id=None)
