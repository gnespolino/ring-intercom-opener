# Ring Intercom Auto-Opener

Applicazione Python asincrona per interagire con il Ring Intercom. Permette di aprire il portone manualmente da CLI o di restare in ascolto e aprire automaticamente quando qualcuno suona.

## Requisiti

- Python 3.12+
- [Poetry](https://python-poetry.org/)
- [Just](https://github.com/casey/just) (opzionale, ma raccomandato)
- Un account Ring con Ring Intercom configurato
- KDE Plasma (opzionale, per le notifiche desktop)

## Setup Rapido

1.  **Installazione dipendenze**:
    ```bash
    just setup
    ```

2.  **Autenticazione**:
    Esegui lo script di autenticazione per generare il token (richiede 2FA):
    ```bash
    just auth
    ```
    Il token verrà salvato in `ring_token_cache.json`. **Non condividere questo file.**

## Utilizzo

### Apertura Automatica (Daemon)

**Console mode** - Resta in ascolto di chiamate in arrivo e apre il portone immediatamente:
```bash
just run
```

**KDE Notification mode** - Mostra una notifica desktop con pulsante "Apri" quando arriva una chiamata:
```bash
just notify
```
Perfetto per ambienti desktop KDE Plasma. Quando qualcuno suona, appare una notifica interattiva che permette di aprire il portone con un click.

### Apertura Manuale
Comando rapido per sbloccare il portone dalla riga di comando:
```bash
just unlock
```

### Test Notifiche
Testa le notifiche KDE senza dover suonare al citofono:
```bash
just test-notify
```

## Struttura del Progetto

Il progetto segue **Clean Architecture** con separazione completa tra business logic e presentazione:

- `src/ring_intercom/core/`: Interfacce e logica di dominio (eccezioni, DTO)
- `src/ring_intercom/usecases/`: Business logic riutilizzabile (list devices, unlock, auto-unlock)
- `src/ring_intercom/infra/`: Implementazioni concrete
  - `ring/`: Integrazione con `python-ring-doorbell`
  - `notifications/`: Servizio notifiche KDE via DBus
- `src/ring_intercom/cli/`: Entry points CLI (main, unlock, notify, test_notify)
- `examples/`: Esempi di riutilizzo (FastAPI, ecc.)

La business logic è completamente separata dalla CLI e può essere riutilizzata in webapp, bot Telegram, Home Assistant, ecc.

## Sviluppo

### Linting e Formattazione
Il progetto utilizza `ruff` per il linting/formattazione e `mypy` per il controllo dei tipi.
```bash
just format  # Formatta il codice
just lint    # Esegue i controlli statici
```

### Test
Esegui la suite di test con pytest:
```bash
just test
```

Il progetto ha una coverage del 100% sui use cases.
