# Examples: Reusing Business Logic

These examples demonstrate how Ring Intercom's business logic can be reused in different contexts without any modification.

## FastAPI Web Application

`fastapi_webapp.py` shows how to use the same **use cases** in a REST API.

### Setup

```bash
pip install fastapi uvicorn
```

### Execution

```bash
PYTHONPATH=src uvicorn examples.fastapi_webapp:app --reload
```

### Available Endpoints

- `GET /devices` - List all Ring devices
- `POST /unlock` - Unlock the door (with optional device_id)
- `GET /health` - Health check

### Usage Example

```bash
# List devices
curl http://localhost:8000/devices

# Unlock (auto-detect intercom)
curl -X POST http://localhost:8000/unlock \
  -H "Content-Type: application/json" \
  -d '{}'

# Unlock specific device
curl -X POST http://localhost:8000/unlock \
  -H "Content-Type: application/json" \
  -d '{"device_id": "123456"}'
```

## KDE Notification Integration

`cli/notify.py` shows how to use `AutoUnlockUseCase` with **callbacks** to integrate desktop notifications.

### Callback Pattern

```python
# Create the notification service
notification_service = KDENotificationService()

# Define the callback for when a call arrives
def on_call_detected(device_id: str) -> None:
    device_name = device_names.get(device_id, "Unknown")

    async def show_notification() -> None:
        async def handle_open_clicked() -> None:
            # This function is called when the user clicks "Open"
            await service.unlock_door(device_id)
            logger.info(f"✅ Door unlocked for {device_name}")

        await notification_service.show_call_notification(
            device_name=device_name,
            device_id=device_id,
            on_open_clicked=handle_open_clicked,
        )

    asyncio.create_task(show_notification())

# Pass the callback to the use case
use_case = AutoUnlockUseCase(
    service=service,
    on_call_detected=on_call_detected,  # Callback instead of auto-unlock
)
```

This pattern allows **customizing behavior** without modifying the business logic.

## Other Possible Examples

The same logic could be reused in:

- **Django Web App** - Views calling use cases
- **Telegram Bot** - Handlers calling use cases (callback to send messages)
- **Home Assistant Integration** - Component calling use cases
- **GraphQL API** - Resolvers calling use cases
- **Desktop GUI (Qt/Tkinter)** - Event handlers calling use cases
- **Discord Bot** - Slash commands calling use cases

## Key Patterns

All examples follow the same pattern:

1. **Initialize the service** (infrastructure)
2. **Create the use case** passing the service
3. **Call `use_case.execute()`** with necessary parameters
4. **Handle exceptions** specific to the domain
5. **Format the output** for the specific context (JSON, CLI, GUI, etc.)

The business logic remains **unchanged and testable** regardless of the usage context.