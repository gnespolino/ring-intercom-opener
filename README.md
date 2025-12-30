# Ring Intercom Auto-Opener

Applicazione Python asincrona per interagire con il Ring Intercom. Permette di aprire il portone manualmente da CLI o di restare in ascolto e aprire automaticamente quando qualcuno suona.

## Requisiti

- Python 3.12+
- [Poetry](https://python-poetry.org/)
- [Just](https://github.com/casey/just) (opzionale, ma raccomandato)
- Un account Ring con Ring Intercom configurato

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
Resta in ascolto di chiamate in arrivo e apre il portone immediatamente:
```bash
just run
```

### Apertura Manuale
Comando rapido per sbloccare il portone dalla riga di comando:
```bash
just unlock
```

## Struttura del Progetto

- `src/ring_intercom/core`: Interfacce e logica di dominio.
- `src/ring_intercom/infra/ring`: Implementazione concreta tramite la libreria `python-ring-doorbell`.
- `src/ring_intercom/app`: Entry points per l'applicazione e i tool CLI.

## Sviluppo

Il progetto utilizza `ruff` per il linting/formattazione e `mypy` per il controllo dei tipi.
```bash
just format  # Formatta il codice
just lint    # Esegue i controlli statici
```
