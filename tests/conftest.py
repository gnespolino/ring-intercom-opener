"""Pytest configuration and shared fixtures."""

from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest

from ring_intercom.core.interfaces.intercom import IntercomService


class MockDevice:
    """Mock Ring device."""

    def __init__(self, device_id: str, name: str, kind: str) -> None:
        self.id = device_id
        self.name = name
        self.kind = kind

    async def async_open_door(self) -> None:
        """Mock async open door."""
        pass


class MockIntercomService(IntercomService):
    """Mock implementation of IntercomService for testing."""

    def __init__(self) -> None:
        self.connected = False
        self.devices: list[Any] = []
        self.unlock_called_with: list[str] = []
        self.listen_callback: Any = None

    async def connect(self) -> None:
        """Mock connect."""
        self.connected = True

    async def get_devices(self) -> list[Any]:
        """Mock get_devices."""
        return self.devices

    async def find_intercom_device(self) -> Any | None:
        """Mock find_intercom_device."""
        for device in self.devices:
            if "intercom" in device.kind:
                return device
        return self.devices[0] if self.devices else None

    async def unlock_door(self, device_id: str) -> None:
        """Mock unlock_door."""
        self.unlock_called_with.append(device_id)

    async def listen_for_calls(self, on_call: Any) -> None:
        """Mock listen_for_calls."""
        self.listen_callback = on_call


@pytest.fixture
def mock_service() -> MockIntercomService:
    """Create a mock intercom service."""
    return MockIntercomService()


@pytest.fixture
def mock_devices() -> list[MockDevice]:
    """Create mock devices."""
    return [
        MockDevice("123", "Front Door", "doorbell"),
        MockDevice("456", "Intercom", "intercom_handset_audio"),
        MockDevice("789", "Back Door", "doorbell_v2"),
    ]


@pytest.fixture
def mock_service_with_devices(
    mock_service: MockIntercomService, mock_devices: list[MockDevice]
) -> MockIntercomService:
    """Create a mock service with devices."""
    mock_service.devices = mock_devices
    return mock_service
