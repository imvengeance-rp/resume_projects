# Enterprise API & AI Agent Support Server

A runnable, read-only Model Context Protocol (MCP) server for operational support teams. It exposes curated tools over synthetic manufacturing incidents and work orders so an AI client can retrieve a service summary, search incidents, inspect a work order, and obtain a triage checklist without granting write access.

## Capabilities
- MCP tools: `get_operations_summary`, `search_incidents`, `get_work_order`, `get_work_order_context`, and `get_triage_guidance`.
- Cross-record work-order context correlates a manufacturing order with linked incidents for first-response triage.
- Metadata-only audit logging records tool name, outcome, and exception type for both successful and failed calls; raw search text and record contents are not logged.
- Type-safe allow-list validation rejects malformed filters, booleans masquerading as integer limits, and unsupported triage categories.
- Input validation, bounded result sizes, allow-listed fields, and deterministic responses.
- Structured application logs with sensitive-value redaction.
- CSV-backed demo data; no credentials or external service required.
- Unit tests and GitHub Actions CI.

## Run locally
```bash
cd enterprise-api-ai-agent-support
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.server
```

Connect an MCP-compatible client using stdio and launch `python -m src.server` from this directory. The server uses the MCP Python SDK's stdio transport.

## Test
```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

## Tool contract
| Tool | Purpose | Access |
|---|---|---|
| `get_operations_summary` | Counts work orders by status and incident severity | Read-only |
| `search_incidents` | Filter incidents by severity, status, or text | Read-only |
| `get_work_order` | Retrieve one work order by ID | Read-only |\n| `get_work_order_context` | Correlate a work order with linked incidents | Read-only |
| `get_triage_guidance` | Return a controlled checklist for an incident category | Read-only |

## Operational scenarios\n- **Critical equipment outage:** find an open critical availability incident, retrieve the linked work order, and return a bounded first-response checklist.\n- **Manufacturing data discrepancy:** search high-severity data-quality incidents, inspect the affected order, and compare its recorded issue with the incident summary.\n- **Integration delay:** filter integration incidents and use the approved checklist to check endpoint health, sanitized response metadata, retry behavior, and escalation ownership.\n\n## Security and scope
This is an educational local prototype using synthetic CSV records. It does not connect to Apple systems, production databases, ticketing platforms, or real MCP clients. The MCP server is implemented; external enterprise API authentication, authorization, and deployment are not. Logs redact common secret-like fields. Before production use, add identity-aware authorization, transport security, secrets management, rate limits, approved data sources, and security review. Do not expose personal or confidential data through tool results.
