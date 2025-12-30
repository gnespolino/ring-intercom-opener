"""Tests for ListDevicesUseCase."""

import pytest

from ring_intercom.usecases.list_devices import DeviceInfo, ListDevicesUseCase
from tests.conftest import MockIntercomService


@pytest.mark.asyncio
async def test_list_devices_returns_device_info(
    mock_service_with_devices: MockIntercomService,
) -> None:
    """Test that list_devices returns DeviceInfo objects."""
    use_case = ListDevicesUseCase(mock_service_with_devices)

    devices = await use_case.execute()

    assert len(devices) == 3
    assert all(isinstance(d, DeviceInfo) for d in devices)


@pytest.mark.asyncio
async def test_list_devices_connects_to_service(mock_service: MockIntercomService) -> None:
    """Test that list_devices connects to the service."""
    use_case = ListDevicesUseCase(mock_service)

    await use_case.execute()

    assert mock_service.connected is True


@pytest.mark.asyncio
async def test_list_devices_returns_correct_device_info(
    mock_service_with_devices: MockIntercomService,
) -> None:
    """Test that device info contains correct data."""
    use_case = ListDevicesUseCase(mock_service_with_devices)

    devices = await use_case.execute()

    assert devices[0].id == "123"
    assert devices[0].name == "Front Door"
    assert devices[0].kind == "doorbell"

    assert devices[1].id == "456"
    assert devices[1].name == "Intercom"
    assert devices[1].kind == "intercom_handset_audio"


@pytest.mark.asyncio
async def test_list_devices_empty_list(mock_service: MockIntercomService) -> None:
    """Test that list_devices handles empty device list."""
    use_case = ListDevicesUseCase(mock_service)

    devices = await use_case.execute()

    assert devices == []
