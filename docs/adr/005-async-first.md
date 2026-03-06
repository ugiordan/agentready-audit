# ADR 005: Async-First Architecture

## Status
Accepted

## Context
Order processing involves multiple I/O-bound operations.

## Decision
Use async/await throughout the service layer.

## Consequences
- Better throughput under load
- All I/O libraries must support async
- Slightly more complex error handling
