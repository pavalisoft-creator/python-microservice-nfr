# Non-Functional Requirements (NFR) Checklist

> A comprehensive checklist for production-ready Python microservices.
> Items marked `[x]` are implemented in this reference project.

---

## 1. Observability

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **Critical** | [x] | Structured Logging | JSON-formatted logs with consistent fields (timestamp, level, service, message) | `structlog` with JSON renderer |
| **Critical** | [x] | Correlation IDs | Unique request identifier propagated across all log entries and responses | `X-Correlation-ID` header middleware + `ContextVar` |
| **Critical** | [x] | Metrics Collection | Expose application metrics (request count, latency, error rate) | `prometheus-fastapi-instrumentator` at `/metrics` |
| **High** | [ ] | Distributed Tracing | End-to-end request tracing across service boundaries | OpenTelemetry SDK + Jaeger/Zipkin exporter |
| **High** | [ ] | Log Aggregation | Centralized log collection and searchability | ELK Stack (Elasticsearch, Logstash, Kibana) or Loki + Grafana |
| **High** | [ ] | Alerting Rules | Automated alerts on error rate spikes, latency thresholds, resource usage | Prometheus Alertmanager + Grafana alerts |
| **Medium** | [ ] | Dashboard & Visualization | Pre-built dashboards for key service metrics | Grafana dashboards with Prometheus data source |
| **Medium** | [ ] | SLI/SLO Definition | Define Service Level Indicators and Objectives | Document target latency p99, availability %, error budget |
| **Low** | [ ] | Profiling | On-demand CPU/memory profiling for performance analysis | `py-spy`, `memray`, or `cProfile` |

---

## 2. Resilience

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **Critical** | [x] | Circuit Breaker | Prevent cascading failures by short-circuiting calls to unhealthy dependencies | `pybreaker` with configurable thresholds and listeners |
| **Critical** | [x] | Retry with Backoff | Automatic retries with exponential backoff for transient failures | `tenacity` with `wait_exponential`, `stop_after_attempt` |
| **Critical** | [x] | Graceful Shutdown | Clean resource release (DB connections, background tasks) on SIGTERM | FastAPI `lifespan` context manager |
| **High** | [x] | Global Error Handling | Consistent error responses with correlation IDs for all unhandled exceptions | FastAPI exception handlers returning structured JSON |
| **High** | [ ] | Timeouts | Explicit timeouts on all external calls (HTTP, DB, cache) | `httpx` timeout config, SQLAlchemy `pool_timeout` |
| **High** | [ ] | Bulkhead Pattern | Isolate failures to prevent resource exhaustion across components | Separate thread/connection pools per dependency |
| **Medium** | [ ] | Fallback Patterns | Graceful degradation with cached/default responses when dependencies fail | Return stale cache data or default values on failure |
| **Medium** | [ ] | Dead Letter Queue | Capture failed async messages for later reprocessing | RabbitMQ DLX, AWS SQS DLQ, or Redis-based DLQ |
| **Low** | [ ] | Chaos Engineering | Regularly test resilience with controlled failure injection | Chaos Monkey, Litmus, or custom fault injection middleware |

---

## 3. Security

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **Critical** | [x] | Authentication | Verify caller identity via JWT tokens | `python-jose` with HS256, Bearer token scheme |
| **Critical** | [x] | Authorization | Role/scope-based access control on endpoints | JWT scopes (`items:read`, `items:write`) checked per route |
| **Critical** | [x] | Input Validation | Validate and sanitize all request data | Pydantic v2 models with type constraints |
| **Critical** | [x] | Security Headers | HTTP headers preventing common web attacks | Middleware: HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy |
| **Critical** | [x] | CORS Configuration | Control cross-origin resource sharing | FastAPI `CORSMiddleware` with configurable origins |
| **Critical** | [x] | Password Hashing | Secure storage of user credentials | `passlib` with bcrypt (cost factor 12) |
| **High** | [ ] | Secrets Management | Externalized secrets, never hardcoded | HashiCorp Vault, AWS Secrets Manager, or K8s Secrets |
| **High** | [ ] | Dependency Scanning | Automated vulnerability scanning of dependencies | `pip-audit`, `safety`, Snyk, or Dependabot |
| **High** | [ ] | TLS/mTLS | Encrypted transport between services | Istio service mesh or ingress TLS termination |
| **High** | [ ] | OWASP Top 10 Audit | Systematic check against common web vulnerabilities | OWASP ZAP, Bandit (Python SAST), manual review |
| **Medium** | [ ] | API Key Rotation | Automated rotation of API keys and secrets | Vault dynamic secrets, AWS rotation lambdas |
| **Medium** | [ ] | Rate Limiting per User | Per-user/API-key rate limits (not just per-IP) | Custom `slowapi` key function using JWT subject |
| **Low** | [ ] | Content Security Policy Reporting | CSP violation reporting endpoint | `report-uri` directive in CSP header |

---

## 4. Performance

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **Critical** | [x] | Connection Pooling | Reuse database connections efficiently | SQLAlchemy `create_async_engine` with `pool_size`, `max_overflow`, `pool_pre_ping` |
| **Critical** | [x] | Caching | Reduce redundant computation and DB queries | Redis async cache + in-memory `TTLCache` fallback |
| **Critical** | [x] | Async I/O | Non-blocking request handling for high concurrency | FastAPI + `asyncio` + `aiosqlite` / `asyncpg` |
| **High** | [x] | Rate Limiting | Protect service from excessive request volume | `slowapi` with configurable per-endpoint limits |
| **High** | [ ] | Response Compression | Reduce payload size over the wire | FastAPI `GZipMiddleware` |
| **High** | [ ] | Pagination | Bounded result sets for list endpoints | `limit`/`offset` or cursor-based pagination |
| **Medium** | [ ] | Query Optimization | Indexed queries, eager/lazy loading strategy | SQLAlchemy `selectinload`, DB indexes, `EXPLAIN ANALYZE` |
| **Medium** | [ ] | Load Testing | Baseline and regression performance testing | Locust, k6, or Apache JMeter |
| **Low** | [ ] | CDN Integration | Cache static assets at the edge | CloudFront, Cloudflare, or Fastly |
| **Low** | [ ] | HTTP/2 Support | Multiplexed connections for lower latency | Uvicorn with `h2` or reverse proxy (nginx) |

---

## 5. Scalability

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **Critical** | [x] | Stateless Design | No server-affinity; any instance can handle any request | External session/cache (Redis), no local file state |
| **Critical** | [x] | Horizontal Pod Autoscaling | Auto-scale based on CPU/memory/custom metrics | K8s HPA manifest targeting CPU utilization |
| **High** | [x] | Container Orchestration | Declarative deployment, scaling, and networking | Kubernetes Deployment, Service, ConfigMap, NetworkPolicy |
| **High** | [ ] | Database Read Replicas | Scale read-heavy workloads | PostgreSQL streaming replication, separate read connection pool |
| **Medium** | [ ] | Event-Driven Architecture | Decouple components via async messaging | RabbitMQ, Apache Kafka, or AWS SNS/SQS |
| **Medium** | [ ] | CQRS | Separate read and write models for performance | Dedicated read store (Elasticsearch) + write store (PostgreSQL) |
| **Low** | [ ] | Database Sharding | Distribute data across multiple DB instances | Application-level sharding or Citus (PostgreSQL) |

---

## 6. Reliability

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **Critical** | [x] | Liveness Probe | Confirm the process is running and responsive | `GET /health` returning `{"status": "ok"}` |
| **Critical** | [x] | Readiness Probe | Confirm the service can accept traffic (dependencies healthy) | `GET /ready` checking DB connectivity |
| **High** | [x] | Startup Probe | Allow slow-starting containers to initialize | K8s `startupProbe` with `failureThreshold: 30` |
| **High** | [x] | Graceful Shutdown | Drain in-flight requests before terminating | FastAPI lifespan + K8s `terminationGracePeriodSeconds` |
| **High** | [ ] | Idempotency | Safe retries for mutating operations | Idempotency keys (client-generated UUID in request header) |
| **High** | [ ] | Data Consistency | Transactional integrity across operations | SQLAlchemy sessions with proper commit/rollback |
| **Medium** | [ ] | Backup & Recovery | Regular database backups with tested restore procedures | pg_dump cron jobs, WAL archiving, periodic restore drills |
| **Medium** | [ ] | Multi-AZ Deployment | Survive availability zone failures | K8s pod anti-affinity rules, multi-AZ node pools |
| **Low** | [ ] | Disaster Recovery Plan | Documented RTO/RPO targets with runbooks | Runbook in `docs/`, automated failover testing |

---

## 7. Operability

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **Critical** | [x] | Containerization | Reproducible, isolated runtime environment | Multi-stage `Dockerfile` with non-root user, `HEALTHCHECK` |
| **Critical** | [x] | Container Security | Minimal attack surface in container images | `python:3.12-slim` base, non-root `appuser`, no unnecessary packages |
| **Critical** | [x] | Kubernetes Manifests | Declarative infrastructure for deployment | Deployment, Service, HPA, ConfigMap, NetworkPolicy in `k8s/` |
| **High** | [x] | Database Migrations | Version-controlled, reversible schema changes | Alembic with async SQLAlchemy support |
| **High** | [ ] | CI/CD Pipeline | Automated build, test, scan, deploy | GitHub Actions: lint → test → build → push → deploy |
| **High** | [ ] | Infrastructure as Code | Reproducible environment provisioning | Terraform, Pulumi, or AWS CDK |
| **Medium** | [ ] | Feature Flags | Toggle features without redeployment | LaunchDarkly, Unleash, or environment-variable-based toggles |
| **Medium** | [ ] | Canary Deployments | Gradual rollout with automatic rollback | Argo Rollouts, Flagger, or K8s rolling update strategy |
| **Medium** | [ ] | Runbooks | Step-by-step incident response procedures | Markdown runbooks in `docs/runbooks/` |
| **Low** | [ ] | Cost Monitoring | Track and optimize infrastructure spend | Kubecost, AWS Cost Explorer, or GCP billing alerts |

---

## 8. Maintainability

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **Critical** | [x] | Linting & Formatting | Consistent code style enforcement | `ruff` for linting and formatting |
| **Critical** | [x] | Unit Tests | Verify individual components in isolation | `pytest` + `pytest-asyncio` with `httpx.ASGITransport` |
| **Critical** | [x] | API Documentation | Auto-generated, interactive API reference | FastAPI auto-generated OpenAPI at `/docs` (Swagger) and `/redoc` |
| **High** | [x] | Environment Configuration | Externalized config with validation and defaults | `pydantic-settings` with `.env` file support |
| **High** | [x] | Dependency Pinning | Reproducible builds with exact dependency versions | Pinned versions in `requirements.txt` (no floating ranges) |
| **High** | [ ] | Type Checking | Static type analysis for early bug detection | `mypy` with strict mode |
| **High** | [ ] | Integration Tests | Verify component interactions with real dependencies | `testcontainers` for PostgreSQL/Redis in tests |
| **Medium** | [ ] | Contract Tests | Verify API compatibility between producer and consumer | Pact or Schemathesis |
| **Medium** | [ ] | API Versioning | Non-breaking API evolution strategy | URL prefix versioning (`/api/v1/`, `/api/v2/`) |
| **Medium** | [ ] | Code Coverage | Measure and enforce minimum test coverage | `pytest-cov` with coverage thresholds in CI |
| **Low** | [ ] | Architecture Decision Records | Document significant technical decisions | ADR format in `docs/adr/` |

---

## 9. Compliance & Data Governance

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **High** | [x] | Audit Logging | Log security-relevant events (auth, access, changes) | Structured logs with event type, user, action, resource |
| **High** | [ ] | GDPR / Data Privacy | Right to access, rectify, erase personal data | Data export/delete endpoints, consent tracking |
| **High** | [ ] | PII Detection & Masking | Prevent PII leakage in logs and responses | Log scrubbing middleware, field-level encryption |
| **Medium** | [ ] | Data Retention Policies | Automated cleanup of expired data | Scheduled jobs for TTL-based data purging |
| **Medium** | [ ] | Data Classification | Label data by sensitivity level (public, internal, confidential) | Schema annotations, access control by classification |
| **Low** | [ ] | Regulatory Compliance Audit | Periodic compliance review against regulations | Automated compliance scanning, manual review schedule |

---

## 10. Cross-Platform Compatibility

| Priority | Status | Requirement | Description | Tools / Implementation |
|----------|--------|-------------|-------------|----------------------|
| **High** | [x] | Windows Support | PowerShell setup and run scripts | `scripts/setup.ps1`, `scripts/run.ps1` |
| **High** | [x] | Linux/macOS Support | Bash setup and run scripts | `scripts/setup.sh`, `scripts/run.sh` |
| **High** | [x] | Cross-Platform Paths | No hardcoded path separators | Relative paths, `pathlib.Path` where needed |
| **High** | [x] | Platform-Agnostic Database | Default DB works on all platforms without extra setup | SQLite via `aiosqlite` as default |
| **Medium** | [x] | Environment Variable Config | All settings configurable via env vars | `pydantic-settings` with `env_prefix` support |
| **Medium** | [ ] | Docker Desktop Support | Container builds work on Docker Desktop (Windows/macOS) | Test `docker build` and `docker-compose up` on all platforms |

---

## Quick Reference: Implementation Status

| Category | Implemented | Total | Coverage |
|----------|-------------|-------|----------|
| Observability | 3 | 9 | 33% |
| Resilience | 4 | 9 | 44% |
| Security | 6 | 13 | 46% |
| Performance | 4 | 10 | 40% |
| Scalability | 3 | 7 | 43% |
| Reliability | 4 | 9 | 44% |
| Operability | 4 | 10 | 40% |
| Maintainability | 5 | 11 | 45% |
| Compliance | 1 | 6 | 17% |
| Cross-Platform | 5 | 6 | 83% |
| **Total** | **39** | **90** | **43%** |

---

## How to Use This Checklist

1. **Starting a new microservice**: Copy this file into your project's `docs/` directory
2. **Sprint planning**: Pick items from "Critical" and "High" priority that are unchecked
3. **Pre-production review**: Ensure all "Critical" items are checked before going live
4. **Continuous improvement**: Tackle "Medium" and "Low" items as the service matures
5. **Audit**: Use the status table above to communicate NFR coverage to stakeholders

### Priority Guide

| Priority | When to Implement | Risk if Missing |
|----------|-------------------|-----------------|
| **Critical** | Before first production deployment | Service outage, data breach, or compliance violation |
| **High** | Within first 2-4 sprints in production | Degraded reliability, security gaps, operational burden |
| **Medium** | Planned for production maturity phase | Technical debt, reduced efficiency, limited scalability |
| **Low** | Nice-to-have, implement opportunistically | Minor improvements, future-proofing |

---

## Configuration Reference

Key environment variables for this project:

```bash
# Application
APP_NAME=python-microservice-nfr
ENVIRONMENT=production          # development | staging | production
LOG_LEVEL=INFO                  # DEBUG | INFO | WARNING | ERROR

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_TIMEOUT=30

# Security
SECRET_KEY=<your-256-bit-secret>
ACCESS_TOKEN_EXPIRE_MINUTES=30
ALLOWED_ORIGINS=https://app.example.com,https://admin.example.com

# Rate Limiting
RATE_LIMIT_DEFAULT=100/minute

# Cache
CACHE_ENABLED=true
REDIS_URL=redis://localhost:6379/0
CACHE_TTL=300

# Metrics
METRICS_ENABLED=true
```

---

## File Structure Reference

```
python-microservice-nfr/
├── app/
│   ├── api/            # Route handlers (health, auth, items)
│   ├── core/           # Config, logging, security utilities
│   ├── db/             # Database session and engine setup
│   ├── middleware/      # Correlation ID, logging, security headers
│   ├── models/         # SQLAlchemy ORM models
│   ├── services/       # Business logic (cache, circuit breaker)
│   └── main.py         # Application factory and lifespan
├── tests/              # pytest test suite
├── scripts/            # Cross-platform setup/run scripts
├── k8s/                # Kubernetes manifests
├── alembic/            # Database migration scripts
├── docs/               # Documentation (this checklist)
├── Dockerfile          # Multi-stage container build
├── requirements.txt    # Pinned dependencies
└── README.md           # Project overview and quickstart
```

---

*Generated for [python-microservice-nfr](../README.md) reference implementation.*
*Last updated: 2026-06-26*
