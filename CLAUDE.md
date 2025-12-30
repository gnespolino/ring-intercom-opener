# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Python 3.12 async application for Ring Intercom automation. Uses the reverse-engineered `python-ring-doorbell` library to automatically unlock a Ring Intercom when someone rings, or provide manual unlock via CLI.

## Development Commands

**Setup and Installation:**
```bash
just setup          # Install dependencies via Poetry
just auth           # Interactive authentication (requires 2FA)
```

**Running the Application:**
```bash
just run            # Start daemon mode (auto-open on incoming calls - console logging)
just notify         # Start daemon with KDE Plasma notifications (interactive "Apri" button)
just unlock         # Manually unlock the door (interactive)
just test-notify    # Test KDE notifications without Ring connection (simulated call)
```

**Code Quality:**
```bash
just format         # Format and auto-fix with ruff
just lint           # Run ruff + mypy static analysis
just test           # Run pytest
```

**Run Individual Modules:**
```bash
PYTHONPATH=src poetry run python -m ring_intercom.cli.main       # Auto-unlock daemon
PYTHONPATH=src poetry run python -m ring_intercom.cli.notify     # KDE notification daemon
PYTHONPATH=src poetry run python -m ring_intercom.cli.unlock     # Manual unlock
PYTHONPATH=src poetry run python -m ring_intercom.cli.test_notify # Test notifications
PYTHONPATH=src poetry run python -m ring_intercom.infra.ring.auth # Auth setup
```

## Architecture

The project follows **Clean Architecture** principles with clear separation of concerns:

```
src/ring_intercom/
├── core/                  # Domain Layer (enterprise business rules)
│   ├── exceptions.py      # Domain exceptions (AuthenticationError, DeviceNotFoundError, UnlockError)
│   └── interfaces/        # Abstract interfaces
│       ├── intercom.py    # IntercomService interface
│       └── notification.py# NotificationService interface
├── usecases/              # Application Layer (business logic - REUSABLE)
│   ├── auto_unlock.py     # Auto-unlock on call detection (with callbacks)
│   ├── unlock_door.py     # Manual unlock
│   └── list_devices.py    # List available devices (returns DeviceInfo DTOs)
├── infra/                 # Infrastructure Layer (external services)
│   ├── ring/
│   │   ├── service.py     # RingService (implements IntercomService)
│   │   └── auth.py        # Authentication flow with 2FA
│   └── notifications/
│       └── kde.py         # KDENotificationService (native DBus)
└── cli/                   # Presentation Layer (CLI-specific)
    ├── main.py            # Daemon mode CLI (console logging)
    ├── notify.py          # Daemon mode with KDE notifications
    ├── unlock.py          # Manual unlock CLI
    └── test_notify.py     # Test notifications without Ring
```

### Dependency Rule

Dependencies point inward: **CLI → Use Cases → Domain ← Infrastructure**

- **Core** has no dependencies (pure domain logic)
- **Use Cases** depend only on Core (framework-agnostic business logic)
- **Infrastructure** implements Core interfaces
- **CLI** orchestrates Use Cases (thin presentation layer)

This allows the same business logic to be reused in different contexts (CLI, webapp, API) without modification. See `examples/fastapi_webapp.py` for a web API example.

### Key Components

- **Domain Interfaces:**
  - `IntercomService`: Defines operations: `connect()`, `get_devices()`, `find_intercom_device()`, `unlock_door()`, `listen_for_calls()`
  - `NotificationService`: Defines `show_call_notification()` for desktop notifications
- **Use Cases:** Encapsulate business logic (e.g., `UnlockDoorUseCase`, `AutoUnlockUseCase`)
  - Use callback pattern for event notifications (on_call_detected, on_unlock_success, on_unlock_error)
- **Implementations:**
  - `RingService`: Uses `python-ring-doorbell` library for Ring API
  - `KDENotificationService`: Uses `dbus-next` for native async DBus communication
- **DTOs:** `DeviceInfo` dataclass for clean data transformation
- **Async-First:** All I/O operations use `asyncio`

### Critical Implementation Details

**Device Discovery:**
- Ring Intercom devices appear under the `other` category (class `RingOther`), NOT `doorbots`
- Device type is typically `intercom_handset_audio`
- Search across categories: `['doorbots', 'authorized_doorbots', 'stickup_cams', 'chimes', 'other']`

**Polling Mechanism:**
- Poll every 2 seconds via `async_update_data()`
- Check `device.alert` dict for `kind` in `['ding', 'intercom_ding']`
- After detecting call, sleep 10 seconds before resuming to avoid duplicate triggers

**Authentication:**
- Token stored in `ring_token_cache.json` (gitignored)
- Token auto-refreshes via callback `token_updated()`
- First-time auth requires 2FA code

**Clean Shutdown:**
- Must call `auth.async_close()` to properly close aiohttp sessions
- Add `await asyncio.sleep(0.1)` after close to allow connectors to terminate
- Without this, you'll see "Unclosed connector" warnings
- For notifications, call `notification_service.close()` to cancel monitor task and close DBus

**KDE Notifications (DBus):**
- **Library:** Uses `dbus-next` for native async DBus (6x faster than subprocess calls)
- **Interface:** `org.freedesktop.Notifications` standard interface
- **Critical:** Must add **explicit match rule** to receive signals:
  ```python
  match_rule = f"type='signal',interface='org.freedesktop.Notifications',member='ActionInvoked'"
  await bus.call(Message(..., member="AddMatch", body=[match_rule]))
  ```
- **Without the match rule**, ActionInvoked signals won't be received by the handler
- **Actions format:** Flat array `["action_id", "Label", ...]` alternating ID and label
- **Hints:** Use `Variant` types - `urgency: Variant("y", 2)` for critical notifications
- **Signal monitoring:** Run `_monitor_action_signals()` as background task, register handler with `bus.add_message_handler()`
- **Callback storage:** Store `on_open_clicked` callbacks in dict keyed by notification_id

## Configuration

- **Linting:** Ruff with line-length=100, Python 3.12 target, rules: E, F, B, I, UP
- **Type Checking:** mypy in strict mode with `ignore_missing_imports=true`
- **Dependency Management:** Poetry (see `pyproject.toml`)

## Common Pitfalls

1. **Sync vs Async:** Always use `async_update_data()`, never the sync `update_data()` in async contexts
2. **Device Categories:** Don't assume intercoms are in `doorbots` - check `other` category
3. **Session Cleanup:** Always close the auth session properly or you'll leak connections
4. **PYTHONPATH:** When running modules directly, set `PYTHONPATH=src`
5. **DBus Match Rules:** MUST add explicit match rule before signals can be received - this is not optional
6. **Notification Lifetime:** Desktop notifications disappear when the process exits - use Event-based waiting or keep process alive

## Testing

The project uses pytest with 100% coverage on use cases:
```bash
just test  # Run full test suite with pytest
```

Tests use `MockIntercomService` for isolated unit testing. See `tests/conftest.py` for fixtures.

## TODO / Future Enhancements

- [x] KDE Plasma desktop notifications with interactive buttons
- [x] Test suite with pytest (100% use case coverage)
- [x] Custom domain exceptions
- [ ] Implement push notifications (Telegram/Matrix/ntfy) on door unlock
- [ ] Add file-based logging with rotation
- [ ] Create Docker image or systemd unit for permanent deployment
- [ ] Handle rate limiting cases in polling loop
- [ ] Extend test coverage to infrastructure layer
- [ ] Add integration tests with Ring API mock
