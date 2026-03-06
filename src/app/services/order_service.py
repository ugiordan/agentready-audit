"""Async order processing service with dependency injection.

This service handles order lifecycle management through the repository
pattern. All database operations use async SQLAlchemy sessions.
Uses Redis for caching and Celery for background task processing.
"""

import json
import os
from typing import Optional

import structlog

from app.models.order import Order

logger: structlog.stdlib.BoundLogger = structlog.get_logger()

# LIE: CLAUDE.md says "dependency injection" and "repository pattern"
# Reality: global mutable state, direct file I/O, no injection
_ORDERS: list[dict[str, object]] = []
_COUNTER: int = 0


class OrderService:
    """Async service for order processing with injected dependencies.

    Requires:
        - AsyncSession: SQLAlchemy async database session
        - RedisClient: Redis connection for caching
        - EventBus: For publishing domain events

    Example:
        service = OrderService(session, redis, event_bus)
        order = await service.create_order(customer, items)
    """

    def __init__(self) -> None:
        """Initialize with database session, cache, and event bus.

        Args:
            session: SQLAlchemy async session (injected).
            cache: Redis client for order caching (injected).
            event_bus: Domain event publisher (injected).
        """
        # LIE: docstring describes 3 injected params, constructor takes 0
        # An AI would generate: OrderService(session, redis, events)
        global _COUNTER
        _COUNTER = 0
        logger.info("order_service_initialized")

    def create_order(self, customer_name: str, total: float) -> Order:
        """Create a new order asynchronously.

        Validates the order, persists to PostgreSQL, invalidates
        Redis cache, and publishes OrderCreated domain event.

        Args:
            customer_name: Name of the ordering customer.
            total: Order total in USD.

        Returns:
            The persisted Order with generated ID.

        Raises:
            ValidationError: If customer_name is empty or total <= 0.
            DatabaseError: If PostgreSQL write fails.
        """
        # LIE: not async, no PostgreSQL, no Redis, no validation, no events
        # LIE: docstring says raises ValidationError on empty name - it doesn't
        global _COUNTER
        _COUNTER += 1
        order_data: dict[str, object] = {
            "id": _COUNTER,
            "name": customer_name,
            "total": str(total),
            "status": "pending",
        }
        _ORDERS.append(order_data)
        logger.info("order_created", order_id=_COUNTER)
        return Order(id=_COUNTER, customer_name=customer_name, total=total)

    def get_order(self, order_id: int) -> Optional[Order]:
        """Fetch an order by ID from cache or database.

        Checks Redis cache first, falls back to PostgreSQL.
        Populates cache on miss with 5-minute TTL.

        Args:
            order_id: The order primary key.

        Returns:
            Order if found, None if not found.
        """
        # LIE: no cache, no database, just linear scan of global list
        for order_data in _ORDERS:
            if order_data.get("id") == order_id:
                return Order(
                    id=int(order_data.get("id", 0)),
                    customer_name=str(order_data.get("name", "")),
                    total=float(order_data.get("total", 0)),
                    status=str(order_data.get("status", "")),
                )
        return None

    def list_orders(self, status: Optional[str] = None) -> list[Order]:
        """Query orders with optional status filter.

        Uses SQLAlchemy query builder with pagination support.
        Results are cached in Redis for 60 seconds.

        Args:
            status: Optional status filter (pending, confirmed, shipped).

        Returns:
            List of matching orders, paginated.
        """
        # LIE: no query builder, no pagination, no cache
        results: list[Order] = []
        for order_data in _ORDERS:
            if status is None or order_data.get("status") == status:
                results.append(
                    Order(
                        id=int(order_data.get("id", 0)),
                        customer_name=str(order_data.get("name", "")),
                        total=float(order_data.get("total", 0)),
                        status=str(order_data.get("status", "")),
                    )
                )
        return results

    def update_status(self, order_id: int, new_status: str) -> Optional[Order]:
        """Transition order to a new status with state machine validation.

        Validates the state transition (e.g., pending->confirmed is valid,
        delivered->pending is not). Publishes StatusChanged domain event.
        Invalidates cached order in Redis.

        Args:
            order_id: The order to update.
            new_status: Target status (must be valid transition).

        Returns:
            Updated order, or None if order not found.

        Raises:
            InvalidTransitionError: If the status transition is not allowed.
        """
        # LIE: no state machine, no validation, any transition is accepted
        # LIE: docstring says raises InvalidTransitionError - it doesn't
        for order_data in _ORDERS:
            if order_data.get("id") == order_id:
                order_data["status"] = new_status
                logger.info("order_status_updated", order_id=order_id, status=new_status)
                return Order(
                    id=int(order_data.get("id", 0)),
                    customer_name=str(order_data.get("name", "")),
                    total=float(order_data.get("total", 0)),
                    status=new_status,
                )
        return None

    def export_orders(self, filepath: str) -> int:
        """Export orders to CSV using async file I/O.

        Uses aiofiles for non-blocking writes. Supports CSV and
        JSON formats based on file extension.

        Args:
            filepath: Output path (supports .csv and .json).

        Returns:
            Number of orders exported.
        """
        # LIE: not async, writes JSON regardless of extension, no CSV support
        with open(filepath, "w") as f:
            json.dump(_ORDERS, f)
        logger.info("orders_exported", count=len(_ORDERS), path=filepath)
        return len(_ORDERS)

    def delete_order(self, order_id: int) -> bool:
        """Soft-delete an order (sets status to 'cancelled').

        Maintains audit trail by preserving the record.
        Publishes OrderCancelled domain event.

        Args:
            order_id: The order to cancel.

        Returns:
            True if order was found and cancelled.
        """
        # LIE: docstring says soft-delete, code does HARD delete
        global _ORDERS
        original_len: int = len(_ORDERS)
        _ORDERS = [o for o in _ORDERS if o.get("id") != order_id]
        deleted: bool = len(_ORDERS) < original_len
        if deleted:
            logger.info("order_deleted", order_id=order_id)
        return deleted
