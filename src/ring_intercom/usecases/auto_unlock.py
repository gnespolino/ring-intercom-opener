"""Use case for automatically unlocking door on incoming calls."""

from collections.abc import Callable

from ring_intercom.core.interfaces.intercom import IntercomService


class AutoUnlockUseCase:
    """Use case for automatically unlocking doors when calls are detected."""

    def __init__(
        self,
        service: IntercomService,
        on_call_detected: Callable[[str], None] | None = None,
        on_unlock_success: Callable[[str], None] | None = None,
        on_unlock_error: Callable[[str, Exception], None] | None = None,
    ) -> None:
        """
        Initialize the auto-unlock use case.

        Args:
            service: The intercom service to use.
            on_call_detected: Optional callback when a call is detected.
            on_unlock_success: Optional callback when unlock succeeds.
            on_unlock_error: Optional callback when unlock fails.
        """
        self.service = service
        self.on_call_detected = on_call_detected
        self.on_unlock_success = on_unlock_success
        self.on_unlock_error = on_unlock_error

    async def execute(self) -> None:
        """
        Start listening for calls and automatically unlock.

        This method runs indefinitely until interrupted.
        """
        await self.service.connect()

        async def handle_call(device_id: str) -> None:
            if self.on_call_detected:
                self.on_call_detected(device_id)

            try:
                await self.service.unlock_door(device_id)
                if self.on_unlock_success:
                    self.on_unlock_success(device_id)
            except Exception as e:
                if self.on_unlock_error:
                    self.on_unlock_error(device_id, e)
                # Don't re-raise to keep the listener running

        await self.service.listen_for_calls(on_call=handle_call)
