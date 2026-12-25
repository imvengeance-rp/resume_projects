"""MCP stdio server exposing read-only operational support tools."""
import logging
from collections.abc import Callable
from typing import Any

from mcp.server.fastmcp import FastMCP

from .support_data import (
    get_work_order as lookup_work_order,
    operations_summary,
    search_incidents as find_incidents,
    triage_guidance,
    work_order_context,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("enterprise_support_mcp")
mcp = FastMCP("enterprise-operations-support")


def _execute(tool: str, operation: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    # Audit metadata only. Never log raw query text, records, credentials, or exception text.
    try:
        result = operation(*args, **kwargs)
    except Exception as exc:
        logger.warning("tool=%s outcome=error error_type=%s", tool, type(exc).__name__)
        raise
    outcome = "not_found" if result is None else "success"
    logger.info("tool=%s outcome=%s", tool, outcome)
    return result


@mcp.tool()
def get_operations_summary() -> dict:
    """Return aggregate work-order and incident counts from the demo dataset."""
    return _execute("get_operations_summary", operations_summary)


@mcp.tool()
def search_incidents(severity: str = "", status: str = "", text: str = "", limit: int = 10) -> list[dict]:
    """Search demo incidents; filters are optional and limit is restricted to 1..50."""
    return _execute("search_incidents", find_incidents, severity or None, status or None, text, limit)


@mcp.tool()
def get_work_order(work_order_id: str) -> dict | None:
    """Look up a single work order by its exact work-order ID."""
    return _execute("get_work_order", lookup_work_order, work_order_id)


@mcp.tool()
def get_triage_guidance(category: str) -> dict:
    """Return approved first-response checklist for availability, data_quality, or integration."""
    return _execute("get_triage_guidance", triage_guidance, category)


@mcp.tool()
def get_work_order_context(work_order_id: str) -> dict | None:
    """Return a work order and its linked incidents for cross-system triage."""
    return _execute("get_work_order_context", work_order_context, work_order_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
