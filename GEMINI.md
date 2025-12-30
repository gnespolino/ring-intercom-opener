# Gemini Project Memories - Ring Intercom Opener

## Project Status
The project is a Python 3.12 application that implements an abstraction layer over the reverse-engineered `python-ring-doorbell` library to manage the Ring Intercom. The architecture follows **Clean Architecture** with complete separation between business logic (use cases) and presentation (CLI).

## Architectural Decisions

### Clean Architecture
- **Core Layer**: Interfaces (`IntercomService`, `NotificationService`) and domain exceptions
- **Use Cases Layer**: Reusable business logic (list devices, unlock, auto-unlock)
- **Infrastructure Layer**: Concrete implementations (RingService, KDENotificationService)
- **Presentation Layer**: CLI entry points (`cli/main.py`, `cli/unlock.py`, `cli/notify.py`)

### Dependency Inversion
- **Pattern**: Dependency Inversion via the `IntercomService` interface in `core.interfaces`
- **DTO**: `DeviceInfo` dataclass to transform Ring objects into serializable data
- **Testability**: `MockIntercomService` for isolated unit tests (100% coverage on use cases)

### Concurrency
- **Pattern**: Exclusive use of `asyncio` and the library's asynchronous methods (`async_update_data`, `async_close`)
- **Callback Pattern**: `AutoUnlockUseCase` uses asynchronous callbacks to notify events without coupling

### Desktop Notifications
- **Implementation**: KDE Plasma notifications via native DBus (`dbus-next` library)
- **Pattern**: Interactive action buttons - user clicks "Open" on the notification to unlock
- **Critical**: Requires **explicit match rule registration** on DBus to receive `ActionInvoked` signal:
  ```python
  match_rule = f"type='signal',interface='org.freedesktop.Notifications',member='ActionInvoked'"
  await bus.call(AddMatch(match_rule))
  ```
- **Performance**: Async-first with `dbus-next` (6x faster than subprocess `gdbus`)

### Polling
- **Implementation**: 2-second polling cycle to detect "alerts" (dings) on devices
- **Filter**: Filters by `kind` in `['ding', 'intercom_ding']`

### Security
- **Token**: Saved locally in `ring_token_cache.json`, excluded from git
- **Configurable**: Path configurable via `RING_TOKEN_FILE` environment variable

## Relevant Technical Details

### Ring Intercom Device
- The Ring Intercom is often categorized by the library under the `other` category (`RingOther` class) instead of `doorbots`
- The detected device type is `intercom_handset_audio`
- For a clean shutdown of HTTP sessions, it is necessary to call `auth.async_close()` followed by a short `sleep(0.1)` to allow `aiohttp` connectors to close properly

### KDE Notifications via DBus
- **Interface**: `org.freedesktop.Notifications`
- **Signal monitoring**: Requires `MessageBus.add_message_handler()` + explicit match rule
- **Action format**: `["action_id", "Label", ...]` flat alternating ID/label array
- **Hints**: Dict of `Variant` - `urgency: Variant("y", 2)` for critical notifications
- **Cleanup**: Necessary `notification_service.close()` to cancel monitor task and close bus

## Implemented Features
- ✅ Automatic opening daemon mode (console logging) - uses `AutoUnlockUseCase`
- ✅ Manual opening via CLI
- ✅ Interactive KDE Plasma desktop notifications with "Open" button - uses `listen_for_calls()` directly
- ✅ Notification test without Ring (simulated call)
- ✅ Complete test suite with pytest (100% coverage use cases)
- ✅ Custom domain exceptions (AuthenticationError, DeviceNotFoundError, UnlockError)
- ✅ Configuration via environment variables

## Recent Bug Fixes
- **2025-12-30**: Fixed `cli/notify.py` using `AutoUnlockUseCase` which caused double door opening
  - Problem: `AutoUnlockUseCase` automatically unlocks on call detection, but `notify.py` should only show notification and wait for user click
  - Solution: Removed `AutoUnlockUseCase` from `notify.py` and call `service.listen_for_calls()` directly
  - Now: `cli/main.py` uses `AutoUnlockUseCase` for auto-unlock, `cli/notify.py` uses `listen_for_calls()` for manual choice

## TODO / Next Steps
- [ ] Implement alternative push notifications (Telegram/Matrix/ntfy)
- [ ] Add file-based logging with rotation
- [ ] Create Docker image or systemd unit for permanent deployment
- [ ] Handle rate limiting cases in polling
- [ ] Extend test coverage to infrastructure layer
- [ ] Add integration tests with Ring API mock