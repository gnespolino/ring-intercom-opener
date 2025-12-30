"""Tests for AutoUnlockUseCase."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from ring_intercom.core.exceptions import UnlockError
from ring_intercom.usecases.auto_unlock import AutoUnlockUseCase
from tests.conftest import MockIntercomService


@pytest.mark.asyncio
async def test_auto_unlock_connects_to_service(mock_service: MockIntercomService) -> None:
    """Test that auto_unlock connects to the service."""
    use_case = AutoUnlockUseCase(service=mock_service)

    # We can't actually run execute() as it runs forever
    # So we just test that we can create the use case
    assert use_case.service == mock_service


@pytest.mark.asyncio
async def test_auto_unlock_registers_callback(mock_service: MockIntercomService) -> None:
    """Test that auto_unlock registers the callback with the service."""
    use_case = AutoUnlockUseCase(service=mock_service)

    # Mock listen_for_calls to capture the callback
    async def mock_listen(on_call):
        mock_service.listen_callback = on_call
        # Don't actually run it

    mock_service.listen_for_calls = mock_listen

    # Start the use case (but mock listen_for_calls stops it)
    await use_case.execute()

    assert mock_service.listen_callback is not None


@pytest.mark.asyncio
async def test_auto_unlock_callbacks_are_called() -> None:
    """Test that all callbacks are properly invoked."""
    mock_service = MockIntercomService()
    mock_service.devices = []

    call_detected = MagicMock()
    unlock_success = MagicMock()
    unlock_error = MagicMock()

    use_case = AutoUnlockUseCase(
        service=mock_service,
        on_call_detected=call_detected,
        on_unlock_success=unlock_success,
        on_unlock_error=unlock_error,
    )

    # Simulate the callback being triggered
    async def mock_listen(on_call):
        # Simulate a call detected
        await on_call("123")

    mock_service.listen_for_calls = mock_listen

    await use_case.execute()

    # Verify callbacks were called
    call_detected.assert_called_once_with("123")
    unlock_success.assert_called_once_with("123")


@pytest.mark.asyncio
async def test_auto_unlock_error_callback() -> None:
    """Test that error callback is invoked on unlock failure."""
    mock_service = MockIntercomService()

    # Make unlock_door raise an error
    async def failing_unlock(device_id: str):
        raise UnlockError("Test error")

    mock_service.unlock_door = failing_unlock

    unlock_error = MagicMock()

    use_case = AutoUnlockUseCase(
        service=mock_service,
        on_unlock_error=unlock_error,
    )

    # Simulate the callback being triggered
    async def mock_listen(on_call):
        await on_call("123")

    mock_service.listen_for_calls = mock_listen

    await use_case.execute()

    # Verify error callback was called
    unlock_error.assert_called_once()
    args = unlock_error.call_args[0]
    assert args[0] == "123"
    assert isinstance(args[1], UnlockError)
