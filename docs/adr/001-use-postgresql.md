# ADR 001: Use PostgreSQL for Persistence

## Status
Accepted

## Context
We need a reliable relational database for order storage.

## Decision
Use PostgreSQL with SQLAlchemy async ORM for all persistence.

## Consequences
- ACID guarantees for order transactions
- Async support via asyncpg driver
- Need migration tooling (Alembic)
