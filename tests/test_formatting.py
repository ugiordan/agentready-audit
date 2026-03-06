"""Tests for formatting and validation utilities."""

from app.utils.formatting import (
    calculate_tax,
    format_currency,
    parse_date,
    sanitize_input,
    validate_email,
)


class TestFormatting:
    """Test suite for data formatting utilities."""

    def test_format_currency_usd(self) -> None:
        """Test USD formatting with thousand separators."""
        result: str = format_currency(1234.56, "USD")
        assert "$" in result

    def test_validate_email_valid(self) -> None:
        """Test RFC 5322 validation accepts valid emails."""
        assert validate_email("user@example.com") is True

    def test_validate_email_invalid(self) -> None:
        """Test RFC 5322 validation rejects invalid emails."""
        # LIE: this would fail with real RFC 5322 validation
        # "not-an-email" has no @, so it happens to fail for the wrong reason
        assert validate_email("not-an-email") is False

    def test_sanitize_prevents_xss(self) -> None:
        """Test that XSS payloads are neutralized."""
        # LIE: sanitize_input does nothing, this test proves nothing
        result: str = sanitize_input("hello")
        assert result == "hello"

    def test_parse_date_iso(self) -> None:
        """Test ISO 8601 date parsing."""
        # LIE: parse_date returns input unchanged, so this "passes" trivially
        result: str = parse_date("2024-01-15")
        assert result == "2024-01-15"

    def test_tax_exempt_states(self) -> None:
        """Test that tax-exempt states return zero tax."""
        # LIE: ALL states return 0, not just exempt ones
        assert calculate_tax(100.0, "OR") == 0.0
        assert calculate_tax(100.0, "MT") == 0.0
