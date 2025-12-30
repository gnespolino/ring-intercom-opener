# Gemini Project Memories - Ring Intercom Opener

## Stato del Progetto
Il progetto è un'applicazione Python 3.12 che implementa un layer di astrazione sopra la libreria reverse-engineered `python-ring-doorbell` per gestire il Ring Intercom. L'architettura segue **Clean Architecture** con completa separazione tra business logic (use cases) e presentazione (CLI).

## Decisioni Architetturali

### Clean Architecture
- **Core Layer**: Interfacce (`IntercomService`, `NotificationService`) ed eccezioni del dominio
- **Use Cases Layer**: Business logic riutilizzabile (list devices, unlock, auto-unlock)
- **Infrastructure Layer**: Implementazioni concrete (RingService, KDENotificationService)
- **Presentation Layer**: CLI entry points (`cli/main.py`, `cli/unlock.py`, `cli/notify.py`)

### Dependency Inversion
- **Pattern**: Dependency Inversion tramite l'interfaccia `IntercomService` in `core.interfaces`
- **DTO**: `DeviceInfo` dataclass per trasformare oggetti Ring in dati serializzabili
- **Testabilità**: `MockIntercomService` per unit test isolati (100% coverage sui use cases)

### Concorrenza
- **Pattern**: Utilizzo esclusivo di `asyncio` e dei metodi asincroni della libreria (`async_update_data`, `async_close`)
- **Callback Pattern**: `AutoUnlockUseCase` usa callbacks asincroni per notificare eventi senza accoppiamento

### Notifiche Desktop
- **Implementazione**: KDE Plasma notifications via DBus nativo (libreria `dbus-next`)
- **Pattern**: Action buttons interattivi - l'utente clicca "Apri" sulla notifica per sbloccare
- **Critico**: Richiede **esplicita registrazione match rule** DBus per ricevere signal `ActionInvoked`:
  ```python
  match_rule = f"type='signal',interface='org.freedesktop.Notifications',member='ActionInvoked'"
  await bus.call(AddMatch(match_rule))
  ```
- **Performance**: Async-first con `dbus-next` (6x più veloce rispetto a subprocess `gdbus`)

### Polling
- **Implementazione**: Ciclo di polling di 2 secondi per rilevare gli "alert" (ding) sui dispositivi
- **Filtro**: Filtra per `kind` in `['ding', 'intercom_ding']`

### Sicurezza
- **Token**: Salvato localmente in `ring_token_cache.json`, escluso da git
- **Configurabile**: Path configurabile via variabile d'ambiente `RING_TOKEN_FILE`

## Dettagli Tecnici Rilevanti

### Ring Intercom Device
- Il Ring Intercom viene spesso categorizzato dalla libreria sotto la categoria `other` (classe `RingOther`) invece che `doorbots`
- Il tipo di dispositivo rilevato è `intercom_handset_audio`
- Per una chiusura pulita delle sessioni HTTP, è necessario chiamare `auth.async_close()` seguito da un piccolo `sleep(0.1)` per permettere ai connettori `aiohttp` di chiudersi correttamente

### KDE Notifications via DBus
- **Interface**: `org.freedesktop.Notifications`
- **Signal monitoring**: Richiede `MessageBus.add_message_handler()` + match rule esplicito
- **Action format**: `["action_id", "Label", ...]` array piatto alternato ID/label
- **Hints**: Dict di `Variant` - `urgency: Variant("y", 2)` per notifiche critiche
- **Cleanup**: Necessario `notification_service.close()` per cancellare task monitor e chiudere bus

## Funzionalità Implementate
- ✅ Apertura automatica daemon mode (console logging)
- ✅ Apertura manuale da CLI
- ✅ Notifiche desktop KDE Plasma interattive con pulsante "Apri"
- ✅ Test notifiche senza Ring (simulated call)
- ✅ Suite di test completa con pytest (100% coverage use cases)
- ✅ Eccezioni custom del dominio (AuthenticationError, DeviceNotFoundError, UnlockError)
- ✅ Configurazione via variabili d'ambiente

## TODO / Prossimi Passi
- [ ] Implementare notifiche push alternative (Telegram/Matrix/ntfy)
- [ ] Aggiungere un sistema di logging su file con rotazione
- [ ] Creare un'immagine Docker o una systemd unit per il deployment permanente
- [ ] Gestire casi di rate limiting nel polling
- [ ] Estendere test coverage all'infrastructure layer
- [ ] Aggiungere integration tests con Ring API mock
