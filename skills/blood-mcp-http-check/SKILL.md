---
name: blood-mcp-http-check
description: Verify MCP Streamable HTTP (2025-03-26 through 2026-07-28, stateful and stateless server/discover) envelopes, DNS-rebinding Host/Origin headers, SEP-2243 Mcp-Method/Mcp-Name checks, JSON Schema Draft 2020-12 inputs, and strict RFC 8259/7493 JSON offline. Use when auditing or testing MCP HTTP servers and requests.
---

# Blood MCP HTTP Check

Run offline, zero-network MCP Streamable HTTP protocol verification using [`lestercrafton/blood-mcp-http`](https://github.com/lestercrafton/blood-mcp-http) (`v0.2.0`, `MIT OR Apache-2.0`).

Compiled and verified on `blood 0.0.21` (`#6a1e4800`, store vintage `#84dcf744`) with `0.0.25`-compatible idioms (`core/` `caps: []`, zero `unsafe`, `cli/` `caps: [.Stdio, .Env]`, `6/6` negative compiler fixtures enforcing linear `SessionLease` and `ResponsePermit` state transitions).

## Procedure

1. **Choose the runner** (inline-only, zero filesystem reads, zero network calls):
   - **Native Blood CLI** (fastest): `$BLOOD_MCP_HTTP_BIN` built from `lestercrafton/blood-mcp-http` via `make build`.
   - **Stdio MCP server**: `python3 -I mcp_stdio.py` (published at `io.github.lestercrafton/blood-mcp-http` `0.2.0`).
   - **Zero-dependency Python skill script**: `python3 -I scripts/mcp_http_verify.py` from `blood-mcp-http-skill-v0.2.0.zip` on the GitHub release.
2. **Validate HTTP envelopes and headers**:
   - Check `Host`/`Origin` authority rules (`dns-rebinding-protection` `2/2`), `MCP-Protocol-Version`, `Mcp-Session-Id`, and SEP-2243 `Mcp-Method`/`Mcp-Name` headers across `2025-03-26`, `2025-06-18`, `2025-11-25` (`13/13` official conformance), and `2026-07-28` (`43/50` testable checks).
3. **Verify schemas and JSON safety**:
   - Confirm Draft 2020-12 keyword subset compliance (`389/389` test-suite vectors) and strict RFC 8259/7493 JSON parsing (`340/340` `nst/JSONTestSuite` parity).

## Verification

```sh
export BLOOD_TOOLCHAIN_AUTO=0 BLOOD_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
python3 -I agensi/blood-mcp-http-check/scripts/mcp_http_verify.py demo
```

## Scope

Offline MCP Streamable HTTP frame, header, session, and schema verification on supplied inline payloads only. Does not test live TLS certificates, remote network reachability, or OAuth identity providers.
