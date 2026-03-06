# Order Processing Service

- Async order management microservice built with Python 3.12
- Uses PostgreSQL for persistence and Redis for caching
- Full type annotations and structured logging throughout
- Dependency injection with constructor-based service wiring
- Domain events for cross-service notification (OrderCreated, StatusChanged)
- Pre-commit hooks for formatting, linting, and secret detection
- CI/CD pipeline with matrix testing and CodeQL security scanning
- OpenAPI 3.0 specification for API documentation
- Architecture decision records in docs/adr/
- Dependabot for automated dependency updates

## Getting Started

- Clone the repository and install dependencies
- Configure PostgreSQL and Redis connection strings
- Run database migrations with Alembic
- Start the async service with uvicorn

```bash
make install
```

```bash
make test
```

```bash
make lint
```

```bash
make typecheck
```

```bash
make check
```

## Usage, Development, and Contributing

- Create orders with `OrderService.create_order(customer, items)`
- Query orders with `OrderService.get_order(id)` (checks Redis cache first)
- Update status with state machine validation via `OrderService.update_status()`
- Export orders to CSV or JSON with `OrderService.export_orders(path)`
- Soft-delete orders with `OrderService.delete_order(id)` (preserves audit trail)
- Run `black` and `isort` for formatting
- Run `mypy` for strict type checking
- Run `pytest` with coverage reporting
- Run `bandit` for security scanning
- Run `pip-audit` for dependency auditing
- Use `pre-commit` hooks for automated checks
- Follow conventional commit format for all changes
- Submit pull requests using the template in `.github/`
- See issue templates in `.github/ISSUE_TEMPLATE/`
- Read docs/adr/ for architectural context and decisions
- All services use dependency injection for testability
- Use structured logging via `structlog` with correlation IDs

```python
from app.services.order_service import OrderService

service = OrderService(session, redis, event_bus)
order = await service.create_order("Alice", items)
```

```python
from app.models.order import Order

order = Order(customer_name="Bob", total=99.99, status="pending")
```

## Architecture

- `src/app/models/` - SQLAlchemy ORM models with PostgreSQL mappings
- `src/app/services/` - Async service layer with dependency injection
- `src/app/utils/` - Shared utilities for formatting and validation
- `tests/` - Integration tests with test database fixtures
- `docs/adr/` - Architecture decision records
- `.github/workflows/` - CI/CD pipeline configuration
- `.github/` - Issue and PR templates
- `openapi.yaml` - OpenAPI 3.0 specification
- `SECURITY.md` - Security policy and vulnerability reporting
- `Makefile` - One command setup and development tasks
- `pyproject.toml` - Project configuration and dependencies
- `.pre-commit-config.yaml` - Pre-commit hook configuration
- `.gitignore` - Git ignore rules for Python projects
- `CLAUDE.md` - AI assistant configuration and context
- `requirements.txt` - Locked dependency versions
- `.husky/commit-msg` - Conventional commit enforcement
