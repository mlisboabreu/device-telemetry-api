# Device Telemetry API

REST API built with **Python, FastAPI and PostgreSQL** where devices (real or simulated) send temperature and humidity readings. Users authenticate with **JWT** and can only see their own devices. Covered by **pytest** and packaged with **Docker**.

> Portfolio project. It simulates the backend side of an IoT/embedded-device integration: the device is a small Python script that talks to the API over HTTP.

## Stack

- Python 3.12, FastAPI, Pydantic v2
- SQLAlchemy 2.0 (PostgreSQL in Docker, SQLite for tests and quick local runs)
- JWT auth (PyJWT) with bcrypt password hashing
- pytest + FastAPI `TestClient` (18 tests)
- Docker + docker-compose, GitHub Actions running the tests on every push

## What it demonstrates

- REST design: resources, HTTP verbs, status codes (201, 204, 401, 404, 409, 422)
- Request/response validation with Pydantic (e.g. humidity must be 0-100)
- JWT login and route protection with FastAPI dependencies
- Per-user data isolation (another user's device returns 404)
- SQL aggregation (`COUNT/AVG/MIN/MAX`) for a readings summary endpoint
- Automated tests with an isolated in-memory database per test
- Containerised setup and CI
- A command-line device simulator (`simulator/device_simulator.py`)

## Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | no | Create a user |
| POST | `/auth/login` | no | Get a JWT (OAuth2 password form) |
| POST | `/devices` | yes | Register a device |
| GET | `/devices` | yes | List my devices |
| GET | `/devices/{id}` | yes | Get one device |
| DELETE | `/devices/{id}` | yes | Delete a device and its readings |
| POST | `/devices/{id}/readings` | yes | Send a reading |
| GET | `/devices/{id}/readings?since=&limit=` | yes | List readings, newest first |
| GET | `/devices/{id}/readings/summary` | yes | Count, average, min and max |
| GET | `/health` | no | Health check |

Interactive docs: http://localhost:8000/docs

## Run with Docker (PostgreSQL)

```bash
cp .env.example .env        # then change SECRET_KEY
docker compose up --build
```

## Run locally (Linux/macOS)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload      # uses SQLite (./telemetry.db) by default
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`.

## Run the tests

```bash
pytest -v
```

## Try the device simulator

With the API running:

```bash
python simulator/device_simulator.py --email ana@example.com --password s3cretpass --count 10 --interval 0.5
```

It registers a user, creates a device, sends readings and prints the summary.

## Project layout

```
app/
  main.py          FastAPI app and router registration
  config.py        settings from environment variables
  database.py      engine, session, Base
  models.py        SQLAlchemy models (User, Device, Reading)
  schemas.py       Pydantic request/response models
  security.py      password hashing and JWT helpers
  deps.py          auth dependencies (current user, owned device)
  routers/         auth, devices, readings
tests/             pytest suite
simulator/         fake device client
```
