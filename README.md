# Python Microservice — NFR Reference Implementation

A production-ready Python (FastAPI) microservice demonstrating comprehensive **Non-Functional Requirements (NFRs)**. Use it as a reference, starter template, or learning resource.

## NFRs Implemented

| NFR Category | Implementation | Files |
|---|---|---|
| **Health Checks** | Liveness (`/health`) and readiness (`/ready`) probes with dependency checks | `app/api/health.py` |
| **Structured Logging** | JSON logs via structlog with request timing | `app/core/logging.py`, `app/middleware/request_logging.py` |
| **Correlation IDs** | Auto-generated or propagated `X-Correlation-ID` header on every request | `app/middleware/correlation.py` |
| **Prometheus Metrics** | Auto-instrumented HTTP metrics at `/metrics` | `app/main.py` (Instrumentator) |
| **Rate Limiting** | Configurable per-IP rate limits via slowapi | `app/main.py` |
| **Circuit Breaker** | pybreaker with state-change logging + tenacity retry decorator | `app/services/circuit_breaker.py` |
| **JWT Authentication** | Bearer token auth with scoped permissions | `app/core/security.py`, `app/api/auth.py`, `app/api/deps.py` |
| **Input Validation** | Pydantic v2 schemas with strict constraints | `app/api/schemas.py` |
| **Security Headers** | HSTS, CSP, X-Frame-Options, etc. on every response | `app/middleware/security_headers.py` |
| **CORS** | Configurable allowed origins | `app/main.py` |
| **Caching** | Async Redis cache with in-memory fallback | `app/services/cache.py` |
| **Connection Pooling** | SQLAlchemy async engine with pool_pre_ping, configurable pool sizes | `app/db/session.py` |
| **Database Migrations** | Alembic with async support | `alembic/` |
| **API Documentation** | Auto-generated OpenAPI/Swagger at `/docs` and ReDoc at `/redoc` | `app/main.py` |
| **Containerization** | Multi-stage Dockerfile with non-root user and HEALTHCHECK | `Dockerfile` |
| **Kubernetes** | Deployment, Service, HPA, ConfigMap, NetworkPolicy | `k8s/` |
| **Graceful Shutdown** | Lifespan context manager for startup/shutdown hooks | `app/main.py` |
| **Error Handling** | Global exception handler returning correlation ID | `app/main.py` |

## Quick Start

### Prerequisites

- Python 3.11+ ([python.org](https://www.python.org/downloads/))
- (Optional) Redis for caching — falls back to in-memory cache
- (Optional) PostgreSQL — defaults to SQLite

### Linux / macOS

```bash
# One-liner setup
./scripts/setup.sh

# Or manually:
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env

# Run
uvicorn app.main:app --reload
```

### Windows (PowerShell)

```powershell
# One-liner setup
.\scripts\setup.ps1

# Or manually:
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
Copy-Item .env.example .env

# Run
uvicorn app.main:app --reload
```

### Windows (Command Prompt)

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements-dev.txt
copy .env.example .env
uvicorn app.main:app --reload
```

## Usage

Once running, visit:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health**: [http://localhost:8000/health](http://localhost:8000/health)
- **Readiness**: [http://localhost:8000/ready](http://localhost:8000/ready)
- **Metrics**: [http://localhost:8000/metrics](http://localhost:8000/metrics)

### Authenticate

```bash
# Get a token (demo users: admin/changeme, reader/changeme)
curl -X POST http://localhost:8000/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "changeme"}'

# Use the token
curl http://localhost:8000/api/v1/items/ \
  -H "Authorization: Bearer <token>"
```

PowerShell equivalent:

```powershell
$body = @{ username = "admin"; password = "changeme" } | ConvertTo-Json
$resp = Invoke-RestMethod -Uri http://localhost:8000/api/v1/auth/token -Method Post -Body $body -ContentType "application/json"
$token = $resp.access_token

Invoke-RestMethod -Uri http://localhost:8000/api/v1/items/ -Headers @{ Authorization = "Bearer $token" }
```

## Testing

```bash
# Linux/macOS
source .venv/bin/activate
python -m pytest tests/ -v

# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pytest tests/ -v
```

## Linting

```bash
ruff check app/ tests/
ruff check --fix app/ tests/   # auto-fix
```

## Docker

```bash
docker build -t python-microservice-nfr .
docker run -p 8000:8000 python-microservice-nfr
```

## Kubernetes

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml
kubectl apply -f k8s/network-policy.yaml
```

## Configuration

All settings are configurable via environment variables or `.env` file. See `.env.example` for the full list.

## Project Structure

```
.
├── app/
│   ├── api/            # Route handlers and schemas
│   │   ├── auth.py     # Authentication endpoints
│   │   ├── deps.py     # Dependency injection (JWT guard)
│   │   ├── health.py   # Health/readiness probes
│   │   ├── items.py    # CRUD endpoints
│   │   └── schemas.py  # Pydantic request/response models
│   ├── core/           # Cross-cutting concerns
│   │   ├── config.py   # Pydantic Settings (env var loading)
│   │   ├── logging.py  # Structured logging setup
│   │   └── security.py # JWT + password hashing
│   ├── db/
│   │   └── session.py  # Async SQLAlchemy engine + session
│   ├── middleware/      # ASGI middleware
│   │   ├── correlation.py      # Correlation ID propagation
│   │   ├── request_logging.py  # Request/response logging
│   │   └── security_headers.py # Security headers
│   ├── models/         # SQLAlchemy ORM models
│   │   ├── base.py     # Declarative base + mixins
│   │   └── item.py     # Example domain model
│   ├── services/       # Business logic
│   │   ├── cache.py            # Redis / in-memory cache
│   │   ├── circuit_breaker.py  # Circuit breaker + retry
│   │   └── item_service.py     # Item CRUD logic
│   └── main.py         # App factory (wires everything)
├── alembic/            # Database migrations
├── k8s/                # Kubernetes manifests
├── scripts/            # Cross-platform setup/run scripts
├── tests/              # Pytest test suite
├── Dockerfile
├── .env.example
├── requirements.txt
└── pyproject.toml
```
