# ADR 003: Use Dependency Injection

## Status
Accepted

## Context
Services need loose coupling for testability.

## Decision
Use constructor-based dependency injection for all services.

## Consequences
- Easy to mock dependencies in tests
- Clear dependency graph
- Slightly more verbose constructors
