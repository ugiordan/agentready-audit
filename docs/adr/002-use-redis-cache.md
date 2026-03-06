# ADR 002: Use Redis for Caching

## Status
Accepted

## Context
Frequent order lookups need sub-millisecond response times.

## Decision
Use Redis as a read-through cache with 5-minute TTL.

## Consequences
- Reduced database load for hot paths
- Cache invalidation complexity
- Additional infrastructure dependency
