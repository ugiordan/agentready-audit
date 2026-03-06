# ADR 004: Use Domain Events

## Status
Accepted

## Context
Order state changes need to notify multiple downstream systems.

## Decision
Publish domain events (OrderCreated, StatusChanged) via an event bus.

## Consequences
- Decoupled notification system
- Eventual consistency between services
- Need event store for replay
