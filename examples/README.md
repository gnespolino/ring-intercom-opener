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

## Altri Esempi Possibili

La stessa logica potrebbe essere riutilizzata in:

- **Django Web App** - Views che chiamano use cases
- **Telegram Bot** - Handler che chiamano use cases
- **Home Assistant Integration** - Component che chiama use cases
- **GraphQL API** - Resolvers che chiamano use cases
- **Desktop GUI (Qt/Tkinter)** - Event handlers che chiamano use cases

## Pattern Chiave

Tutti gli esempi seguono lo stesso pattern:

1. **Inizializza il service** (infrastruztura)
2. **Crea il use case** passando il service
3. **Chiama `use_case.execute()`** con i parametri necessari
4. **Gestisci le eccezioni** specifiche del dominio
5. **Formatta l'output** per il contesto specifico (JSON, CLI, GUI, ecc.)

La business logic rimane **invariata e testabile** indipendentemente dal contesto di utilizzo.
