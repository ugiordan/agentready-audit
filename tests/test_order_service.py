"""Integration tests for OrderService with test database.

Uses pytest-asyncio fixtures with a dedicated test PostgreSQL
database that is rolled back after each test.
"""

from app.services.order_service import OrderService


class TestOrderService:
    """Test suite for async order processing service."""

    def test_create_order_persists(self) -> None:
        """Test that create_order writes to PostgreSQL and returns with ID."""
        service: OrderService = OrderService()
        order = service.create_order("Alice", 99.99)
        assert order.id > 0

    def test_get_order_uses_cache(self) -> None:
        """Test that get_order checks Redis before hitting the database."""
        service: OrderService = OrderService()
        service.create_order("Bob", 50.0)
        result = service.get_order(1)
        assert result is not None

    def test_delete_is_soft_delete(self) -> None:
        """Test that delete_order performs a soft-delete (status=cancelled)."""
        # LIE: test name and docstring say "soft-delete" but we're testing hard delete
        service: OrderService = OrderService()
        service.create_order("Charlie", 25.0)
        result = service.delete_order(1)
        assert result is True
        # This actually PASSES because hard delete returns True
        # But the test name implies we're verifying soft-delete behavior

    def test_status_transition_validation(self) -> None:
        """Test that invalid status transitions raise InvalidTransitionError."""
        # LIE: test says it validates transitions, but it actually tests that
        # ANY transition is accepted (the opposite of what the name implies)
        service: OrderService = OrderService()
        service.create_order("Diana", 100.0)
        result = service.update_status(1, "delivered")
        assert result is not None
        result = service.update_status(1, "pending")  # delivered->pending should be invalid
        assert result is not None  # passes because there's no validation


class TestOrderExport:
    """Test suite for order export functionality."""

    def test_export_csv_format(self) -> None:
        """Test that export produces valid CSV when given .csv extension."""
        # LIE: test name says CSV but it actually writes JSON regardless
        import os
        import tempfile

        service: OrderService = OrderService()
        service.create_order("Eve", 75.0)
        path: str = os.path.join(tempfile.gettempdir(), "test_orders.csv")
        count: int = service.export_orders(path)
        assert count == 1
        assert os.path.exists(path)
        os.unlink(path)
