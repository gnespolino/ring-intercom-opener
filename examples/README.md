# Examples: Riutilizzo della Business Logic

Questi esempi dimostrano come la logica di business di Ring Intercom possa essere riutilizzata in diversi contesti senza alcuna modifica.

## FastAPI Web Application

`fastapi_webapp.py` mostra come usare gli stessi **use cases** in un'API REST.

### Setup

```bash
pip install fastapi uvicorn
```

### Esecuzione

```bash
PYTHONPATH=src uvicorn examples.fastapi_webapp:app --reload
```

### Endpoints Disponibili

- `GET /devices` - Lista tutti i dispositivi Ring
- `POST /unlock` - Sblocca il portone (con device_id opzionale)
- `GET /health` - Health check

### Esempio di utilizzo

```bash
# Lista dispositivi
curl http://localhost:8000/devices

# Sblocca (auto-detect intercom)
curl -X POST http://localhost:8000/unlock \
  -H "Content-Type: application/json" \
  -d '{}'

# Sblocca dispositivo specifico
curl -X POST http://localhost:8000/unlock \
  -H "Content-Type: application/json" \
  -d '{"device_id": "123456"}'
```

## KDE Notification Integration

`cli/notify.py` mostra come usare `AutoUnlockUseCase` con **callbacks** per integrare notifiche desktop.

### Pattern Callback

```python
# Crea il notification service
notification_service = KDENotificationService()

# Definisci il callback per quando arriva una chiamata
def on_call_detected(device_id: str) -> None:
    device_name = device_names.get(device_id, "Sconosciuto")

    async def show_notification() -> None:
        async def handle_open_clicked() -> None:
            # Questa funzione viene chiamata quando l'utente clicca "Apri"
            await service.unlock_door(device_id)
            logger.info(f"✅ Door unlocked for {device_name}")

        await notification_service.show_call_notification(
            device_name=device_name,
            device_id=device_id,
            on_open_clicked=handle_open_clicked,
        )

    asyncio.create_task(show_notification())

# Passa il callback al use case
use_case = AutoUnlockUseCase(
    service=service,
    on_call_detected=on_call_detected,  # Callback invece di auto-unlock
)
```

Questo pattern permette di **personalizzare il comportamento** senza modificare la business logic.

## Altri Esempi Possibili

La stessa logica potrebbe essere riutilizzata in:

- **Django Web App** - Views che chiamano use cases
- **Telegram Bot** - Handler che chiamano use cases (callback per inviare messaggi)
- **Home Assistant Integration** - Component che chiama use cases
- **GraphQL API** - Resolvers che chiamano use cases
- **Desktop GUI (Qt/Tkinter)** - Event handlers che chiamano use cases
- **Discord Bot** - Slash commands che chiamano use cases

## Pattern Chiave

Tutti gli esempi seguono lo stesso pattern:

1. **Inizializza il service** (infrastruztura)
2. **Crea il use case** passando il service
3. **Chiama `use_case.execute()`** con i parametri necessari
4. **Gestisci le eccezioni** specifiche del dominio
5. **Formatta l'output** per il contesto specifico (JSON, CLI, GUI, ecc.)

La business logic rimane **invariata e testabile** indipendentemente dal contesto di utilizzo.
