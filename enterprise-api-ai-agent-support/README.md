# Enterprise API & AI Agent Support Server

A runnable, read-only Model Context Protocol (MCP) server for operational support teams. It exposes curated tools over synthetic manufacturing incidents and work orders so an AI client can retrieve a service summary, search incidents, inspect a work order, and obtain a triage checklist without granting write access.

## Capabilities
- MCP tools: `get_operations_summary`, `search_incidents`, `get_work_order`, and `get_triage_guidance`.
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
| `get_work_order` | Retrieve one work order by ID | Read-only |
| `get_triage_guidance` | Return a controlled checklist for an incident category | Read-only |

## Security and scope
This is an educational local prototype using synthetic CSV records. It does not connect to Apple systems, production databases, ticketing platforms, or real MCP clients. The MCP server is implemented; external enterprise API authentication, authorization, and deployment are not. Logs redact common secret-like fields. Before production use, add identity-aware authorization, transport security, secrets management, rate limits, approved data sources, and security review. Do not expose personal or confidential data through tool results.
