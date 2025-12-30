# Ring Intercom Auto-Opener

Asynchronous Python application to interact with Ring Intercom. Allows manual door opening via CLI or listening and automatic opening when someone rings.

## Requirements

- Python 3.12+
- [Poetry](https://python-poetry.org/)
- [Just](https://github.com/casey/just) (optional, but recommended)
- A Ring account with Ring Intercom configured
- KDE Plasma (optional, for desktop notifications)

## Quick Setup

1.  **Install dependencies**:
    ```bash
    just setup
    ```

2.  **Authentication**:
    Run the authentication script to generate the token (requires 2FA):
    ```bash
    just auth
    ```
    The token will be saved in `ring_token_cache.json`. **Do not share this file.**

## Usage

### Automatic Opening (Daemon)

**Console mode** - Listens for incoming calls and opens the door immediately:
```bash
just run
```

**KDE Notification mode** - Shows a desktop notification with an "Open" button when a call arrives:
```bash
just notify
```
Perfect for KDE Plasma desktop environments. When someone rings, an interactive notification appears allowing you to open the door with a click.

### Manual Opening
Quick command to unlock the door from the command line:
```bash
just unlock
```

### Notification Test
Test KDE notifications without having to ring the intercom:
```bash
just test-notify
```

## Project Structure

The project follows **Clean Architecture** with complete separation between business logic and presentation:

- `src/ring_intercom/core/`: Interfaces and domain logic (exceptions, DTOs)
- `src/ring_intercom/usecases/`: Reusable business logic (list devices, unlock, auto-unlock)
- `src/ring_intercom/infra/`: Concrete implementations
  - `ring/`: Integration with `python-ring-doorbell`
  - `notifications/`: KDE notification service via DBus
- `src/ring_intercom/cli/`: CLI entry points (main, unlock, notify, test_notify)
- `examples/`: Reuse examples (FastAPI, etc.)

The business logic is completely separated from the CLI and can be reused in webapps, Telegram bots, Home Assistant, etc.

## Development

### Linting and Formatting
The project uses `ruff` for linting/formatting and `mypy` for type checking.
```bash
just format  # Formats the code
just lint    # Runs static checks
```

### Tests
Run the test suite with pytest:
```bash
just test
```

The project has 100% coverage on use cases.