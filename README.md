# Osensa Restaurant — Order Simulator

**Live demo:** https://frontend-production-0dd0.up.railway.app

A simulation of a restaurant ordering app for 6 tables. Each table can order
food independently; the order goes through *Order Taken* and, after a random
delay (simulating the kitchen), *Order Complete*.

All communication between frontend and backend happens **exclusively over
MQTT over WebSockets** — there is no REST/HTTP application endpoint at all.

## Architecture

```
[Svelte + TS SPA] --MQTT/WS--> [Mosquitto (broker, port 9001)] <--MQTT/WS-- [Python asyncio backend]
```

The broker is the only intermediary. Both the browser and the backend are
plain MQTT clients connected over WebSockets — there is no custom API between
them, which satisfies the "MQTT over WebSockets only" requirement end to end.

- **Broker**: Eclipse Mosquitto, a single listener on port `9001` speaking the
  `websockets` protocol.
- **Backend** (`/backend`, Python + `asyncio` + `aiomqtt`): owns the state of
  the 6 tables, kept in memory. It publishes each table's state (retained) so
  any client that connects gets the current state instantly, and processes
  every order as an independent `asyncio` task, so several tables can be
  "cooking" at the same time without blocking each other.
- **Frontend** (`/frontend`, Svelte 5 + TypeScript + Vite + `mqtt.js`): a
  single-page app. It connects to the broker over WebSockets, subscribes to
  table state, and publishes orders.

### Table state machine

```
AVAILABLE → (client hits ORDER) → ORDER_TAKEN → (random delay 8-20s) → ORDER_COMPLETE → (5s) → AVAILABLE
```

Only one active order per table is allowed at a time: if an order arrives for
a table that's already occupied, the backend drops it (and logs it). This
models a physical table, which can only have one order in flight.

### MQTT topic contract

| Topic | Direction | Retained | Payload |
|---|---|---|---|
| `restaurant/config` | backend → all | yes | `{ totalTables, tableIds }` |
| `restaurant/table/{id}/state` | backend → all | yes | `{ tableId, status, food, etaSeconds, updatedAt }` |
| `restaurant/table/{id}/order` | frontend → backend | no (QoS 1) | `{ food, clientOrderId }` |

`status` is one of `AVAILABLE`, `ORDER_TAKEN`, `ORDER_COMPLETE`. State and
config messages are published with `retain=true`, so a client that connects
late (or reloads the page) gets the real state instantly, without having to
ask for it explicitly.

## Running it

```bash
docker compose up --build
```

- Frontend: http://localhost:8080
- MQTT/WS broker: `ws://localhost:9001/mqtt`

Relevant environment variables live in `.env.example` (copy it to `.env` if
you want to change ports or the prep-time range).

### Local development without Docker

```bash
# Backend
cd backend
python -m venv .venv && .venv/Scripts/activate  # or source .venv/bin/activate
pip install -e ".[dev]"
pytest                       # state-machine tests
python -m restaurant_backend  # requires an MQTT/WS broker running at MQTT_HOST:MQTT_PORT

# Frontend
cd frontend
npm install
npm run dev                  # requires VITE_MQTT_WS_URL pointing at a real broker
```

## Design decisions

- **A required MQTT broker as the intermediary.** The "MQTT over WebSockets
  only, no REST" requirement implies frontend and backend can't talk to each
  other directly — both are clients of the same broker (Mosquitto). This is
  exactly the standard pattern for an event-driven architecture.
- **State messages with `retain=true`.** Instead of the backend tracking who
  is connected and pushing state to them, any client that subscribes
  immediately receives the last retained state of every table. Simpler and
  more robust across reconnects/page reloads than keeping a session registry.
- **One active order per table.** If a table already has an order in flight, a
  second order for that same table is silently dropped (and logged). This was
  chosen because it models a real physical table; "several clients can order
  at the same time" is satisfied because all 6 tables progress in parallel via
  independent `asyncio` tasks, not because a single table accepts simultaneous
  orders.
- **Automatic reset after `ORDER_COMPLETE`.** After showing "Order Complete"
  for a few seconds, the backend returns the table to `AVAILABLE`
  automatically. This was chosen over requiring a manual action from staff so
  no extra topic/button is needed, and the whole flow stays driven entirely by
  backend events.
- **In-memory state, no persistence.** This satisfies the explicit requirement
  of not needing to survive a restart. If the backend restarts, it republishes
  the initial state (all tables available) — acceptable for a simulation, not
  for real production use.
- **Deliberately simple UI.** No animations or flashy transitions; cards with
  careful spacing/typography and status-colored accents (gray/amber/green), as
  requested: "neither ultra-plain nor complex."
- **Red/white restaurant branding.** A full-width red header carries the
  restaurant name; cards use square-ish corners (no heavy rounding) and no
  drop shadow, favoring a flatter, wider layout over the earlier
  card/shadow-heavy look. Table status colors (gray/amber/green) are kept
  as-is since they carry meaning independent of the brand palette.

## Concessions (given the 8-hour time budget)

- **No TLS or authentication on the broker.** `allow_anonymous true` and no
  encryption — fine for a local demo, unacceptable for real production. One
  practical consequence: browsers that force-upgrade `ws://` to `wss://` on
  their own (e.g. Brave's "Upgrade connections to HTTPS" shield) will fail to
  reach the plain-`ws://` broker and the UI will hang on "Loading tables…".
  Chrome/Firefox with default settings are unaffected. Fix for local use: turn
  that shield off for `localhost` (or globally), or run the broker behind TLS.
  The hosted demo sidesteps this entirely: the broker's public domain is
  TLS-terminated (`wss://`) end to end, so both the browser and the backend
  connect the same way regardless of browser shield settings. `MQTT_TLS=true`
  (backend) enables the corresponding TLS client connection — see
  `backend/src/restaurant_backend/mqtt_client.py`.
- **Limited test coverage.** Only the backend's state machine (pure logic, no
  I/O) is covered with `pytest`. There are no integration tests against a real
  broker, nor end-to-end frontend tests.
- **No CI/CD.** There's no pipeline that runs tests/lint automatically on
  every change.
- **No real persistence.** Restarting the backend clears all in-flight orders
  (explicitly accepted as out of scope).
- **No user/staff authentication.** Anyone who opens the page can order at any
  table; there are no roles or sessions.
- **Basic reconnection only.** Backend and frontend retry the MQTT connection
  with backoff, but there's no handling of messages missed during a long
  disconnect beyond what the broker retains.

## What I'd add with more time

- State persistence (Redis or SQLite) so the backend can survive restarts
  without losing in-flight orders.
- A per-table order queue instead of dropping duplicate orders.
- Authentication/roles (customer vs. waiter vs. kitchen), with a separate
  kitchen view showing pending orders.
- TLS and authentication (username/password or client certificates) on the
  MQTT broker.
- Integration tests against a real MQTT broker (`testcontainers`) and
  end-to-end frontend tests (Playwright).
- A CI pipeline running `pytest`, `mypy`, `svelte-check`, and the Docker build
  on every push.
- Observability: average prep-time metrics, a historical orders dashboard.
