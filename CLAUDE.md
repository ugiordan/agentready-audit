# Order Processing Service

## Build

```bash
make install
```

## Test

```bash
make test
```

## Architecture

Async microservice using PostgreSQL and Redis:

- `src/app/models/` - SQLAlchemy ORM models with migrations
- `src/app/services/` - Async service layer with dependency injection
- `src/app/utils/` - Shared async utilities and middleware
- `tests/` - Integration tests with test database

## Code Style

- Type hints on all functions and methods
- Docstrings on all public APIs
- Black + isort for formatting
- Mypy strict mode
- Max cyclomatic complexity: 10

## Key Patterns

- All database access goes through the repository pattern
- Services receive dependencies via constructor injection
- Use `async/await` for all I/O operations
- Pydantic models for request/response validation
- pytest-asyncio for async test fixtures
- Structured logging via `structlog` with correlation IDs
