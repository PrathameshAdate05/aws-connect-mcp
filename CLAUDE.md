# AWS Connect MCP Server

## Architecture (Clean Layered)
```
tools/     → Thin MCP tool definitions (input/output only)
services/  → Business logic, orchestration
models/    → Pydantic response models (typed contracts)
client.py  → boto3 wrapper, singleton via lifespan
errors.py  → Domain exceptions + boto3 error mapping
config.py  → Pydantic settings (env-based)
server.py  → FastMCP app creation + entrypoint
```

## Key Patterns
- **DI via lifespan**: ConnectClient created once at startup, passed via `ctx.request_context`
- **Error boundary**: Services raise `ConnectError` subclasses, tools catch and return error dicts
- **Thin tools**: Tool functions only parse args → call service → serialize response
- **No raw boto3 in tools**: All AWS calls go through services

## Stack
- Python 3.11+, FastMCP 2.x, boto3, pydantic-settings
- Streamable HTTP transport (default port 8000)
- AWS IAM for auth (no custom auth layer)

## Commands
- `pip install -e ".[dev]"` — Install with dev deps
- `aws-connect-mcp` — Run the server
- `ruff check .` — Lint
- `pytest` — Run tests
