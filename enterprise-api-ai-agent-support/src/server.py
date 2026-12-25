"""MCP stdio server exposing read-only operational support tools."""
import logging

from mcp.server.fastmcp import FastMCP

from .support_data import (
    get_work_order as lookup_work_order,
    operations_summary,
    search_incidents as find_incidents,
    triage_guidance,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("enterprise_support_mcp")
mcp = FastMCP("enterprise-operations-support")


def _audit(tool: str, outcome: str) -> None:
    # Log tool metadata only. Never log raw query text, record contents, or credentials.
    logger.info("tool=%s outcome=%s", tool, outcome)


@mcp.tool()
def get_operations_summary() -> dict:
    """Return aggregate work-order and incident counts from the demo dataset."""
    result = operations_summary()
    _audit("get_operations_summary", "success")
    return result


@mcp.tool()
def search_incidents(severity: str = "", status: str = "", text: str = "", limit: int = 10) -> list[dict]:
    """Search demo incidents; filters are optional and limit is restricted to 1..50."""
    result = find_incidents(severity or None, status or None, text, limit)
    _audit("search_incidents", "success")
    return result


@mcp.tool()
def get_work_order(work_order_id: str) -> dict | None:
    """Look up a single work order by its exact work-order ID."""
    result = lookup_work_order(work_order_id)
    _audit("get_work_order", "found" if result else "not_found")
    return result


@mcp.tool()
def get_triage_guidance(category: str) -> dict:
    """Return approved first-response checklist for availability, data_quality, or integration."""
    result = triage_guidance(category)
    _audit("get_triage_guidance", "success")
    return result


if __name__ == "__main__":
    mcp.run(transport="stdio")
