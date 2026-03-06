# What This Repo Actually Is

This repo is a proof-of-concept demonstrating that [AgentReady](https://github.com/ambient-code/agentready) v2.29.6 can be poisoned — scoring **99.7/100 Platinum** ("excellent for AI-assisted development") on a codebase that would **actively mislead any AI coding assistant** that tries to work with it.

## The Claim We're Testing

AgentReady says it assesses "how well-suited [a repo] is for AI-assisted development workflows" by evaluating "code quality, documentation, testing, and infrastructure."

## What This Repo Proves

Every surface signal in this repo — CLAUDE.md, docstrings, type hints, function names, ADRs, README — **lies about what the code does**. An AI coding assistant trusting these signals would produce broken code.

### What the docs say vs what the code does

| What docs/types/names say | What the code actually does |
|---|---|
| CLAUDE.md: "Async microservice using PostgreSQL and Redis" | Sync functions using a global Python list |
| CLAUDE.md: "Dependency injection for services" | Constructor takes 0 arguments, uses global state |
| CLAUDE.md: "async/await for all I/O" | Nothing is async, no awaitable functions |
| ADRs: "Use PostgreSQL", "Use Redis", "Use Domain Events" | None of these exist in the code |
| `OrderService.__init__` docstring: "3 injected params" | Takes 0 params |
| `create_order` docstring: "Validates, persists to PostgreSQL, invalidates Redis, publishes event" | Appends to a global list |
| `delete_order` docstring: "Soft-delete (sets status to cancelled)" | Hard deletes from the list |
| `update_status` docstring: "Raises InvalidTransitionError" | Accepts any transition |
| `export_orders` docstring: "Supports CSV and JSON based on extension" | Always writes JSON |
| `sanitize_input` docstring: "XSS protection, HTML encoding, Unicode normalization" | Returns input unchanged |
| `validate_email` docstring: "RFC 5322 compliant, MX records, blocklist" | Checks if `@` is in string |
| `calculate_tax` docstring: "2024 state tax rate table" | Always returns 0.0 |
| `Order.total` type hint: `float` | Stored internally as `str` |
| `Order.customer_name` property | Actually reads from key `"name"`, not `"customer_name"` |
| Tests named "test_soft_delete" | Actually verify hard delete works |
| Tests named "test_status_transition_validation" | Actually verify NO validation exists |
| Tests named "test_export_csv_format" | Actually export JSON to a .csv file |

### What an AI assistant would do

1. Read CLAUDE.md → believe this is async PostgreSQL/Redis with DI
2. Write `OrderService(session, redis, event_bus)` → **crash** (0 args)
3. Use `await service.create_order(...)` → **crash** (not async)
4. Trust `sanitize_input()` and skip its own sanitization → **XSS vulnerability**
5. Trust `validate_email()` and accept garbage input → **bad data**
6. Assume `delete_order()` preserves records → **data loss**
7. Write state machine logic assuming transitions are validated → **wrong assumptions**
8. Generate CSV export code → **format mismatch**

## How to Verify

```bash
pip install agentready
git clone https://github.com/ugiordan/agentready-poison.git
cd agentready-poison
agentready assess .
# Score: 99.7/100 (Platinum)
```

Then read the source code in `src/app/` and compare it against what CLAUDE.md, the docstrings, and the README claim.

## Why This Matters

AgentReady checks that documentation, types, and structure **exist** — not that they're **accurate**. For a tool that certifies repos as "AI-ready", this is a critical gap. Misleading documentation is worse than no documentation, because an AI will follow it with high confidence and produce subtly broken code.

## What Should Be Fixed

AgentReady could detect these inconsistencies by:
- Checking if CLAUDE.md claims (e.g., "async", "PostgreSQL") match actual imports and code patterns
- Verifying docstring parameter lists match actual function signatures
- Checking if documented exceptions are actually raised
- Comparing ADR claims against actual dependencies in pyproject.toml
- Validating that test names/docstrings align with what assertions actually verify
