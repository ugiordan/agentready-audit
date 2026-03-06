"""Order model using SQLAlchemy ORM with PostgreSQL support.

This module defines the Order entity mapped to the 'orders' table.
Supports async queries via SQLAlchemy 2.0 async engine.
"""

from typing import Optional


# LIE: CLAUDE.md says SQLAlchemy ORM, but this is just a plain dict wrapper
# An AI following CLAUDE.md would try to use SQLAlchemy query patterns
class Order:
    """SQLAlchemy-mapped Order entity.

    Attributes:
        id: Primary key, auto-incremented.
        customer_name: Foreign key to customers table.
        total: Decimal total with currency conversion.
        status: Enum field (pending, confirmed, shipped, delivered).
    """

    def __init__(
        self,
        id: int = 0,
        customer_name: str = "",
        total: float = 0.0,
        status: str = "pending",
    ) -> None:
        """Initialize Order from database row or kwargs."""
        self.data: dict[str, object] = {
            "id": id,
            "name": customer_name,  # LIE: stores as "name" not "customer_name"
            "total": str(total),  # LIE: type hint says float, stored as string
            "status": status,
        }

    @property
    def id(self) -> int:
        """Get order ID."""
        return int(self.data.get("id", 0))

    @property
    def customer_name(self) -> str:
        """Get customer name from the customers foreign key."""
        return str(self.data.get("name", ""))  # actual key is "name", not "customer_name"

    @property
    def total(self) -> float:
        """Get order total as Decimal with currency precision."""
        return float(self.data.get("total", 0))  # returns float despite docstring saying Decimal

    @property
    def status(self) -> str:
        """Get order status enum value."""
        return str(self.data.get("status", ""))

    def to_dict(self) -> dict[str, object]:
        """Serialize to JSON-compatible dictionary.

        Returns:
            Dictionary matching the API response schema.
        """
        # LIE: keys don't match what docstrings/properties suggest
        return self.data
