# Gemini Project Memories - Ring Intercom Opener

## Stato del Progetto
Il progetto è un'applicazione Python 3.12 che implementa un layer di astrazione sopra la libreria reverse-engineered `python-ring-doorbell` per gestire il Ring Intercom.

## Decisioni Architetturali
- **Pattern**: Dependency Inversion tramite l'interfaccia `IntercomService` in `core.interfaces`.
- **Concorrenza**: Utilizzo esclusivo di `asyncio` e dei metodi asincroni della libreria (`async_update_data`, `async_close`) per evitare conflitti con l'event loop.
- **Polling**: Implementato un ciclo di polling di 2 secondi per rilevare gli "alert" (ding) sui dispositivi, filtrando per `kind` in `['ding', 'intercom_ding']`.
- **Sicurezza**: Il token di autenticazione è salvato localmente in `ring_token_cache.json` ed è escluso dal versionamento tramite `.gitignore`.

## Dettagli Tecnici Rilevanti
- Il Ring Intercom viene spesso categorizzato dalla libreria sotto la categoria `other` (classe `RingOther`) invece che `doorbots`.
- Il tipo di dispositivo rilevato è `intercom_handset_audio`.
- Per una chiusura pulita delle sessioni HTTP, è necessario chiamare `auth.async_close()` seguito da un piccolo `sleep(0.1)` per permettere ai connettori `aiohttp` di chiudersi correttamente.

## TODO / Prossimi Passi
- [ ] Implementare notifiche push (Telegram/Matrix) all'apertura.
- [ ] Aggiungere un sistema di logging su file con rotazione.
- [ ] Creare un'immagine Docker o una systemd unit per il deployment permanente.
- [ ] Gestire casi di rate limiting nel polling.
