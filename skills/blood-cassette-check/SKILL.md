---
name: blood-cassette-check
description: Replay and verify deterministic AI agent tool-call cassettes offline with RFC 8785 JCS canonicalization, 5-class fault injection, linear CassetteSlot/ReplayPermit enforcement, and strict RFC 8259/7493 JSON validation. Use when evaluating agent traces, detecting regressions, or testing retry and fault handling deterministically.
---

# Blood Cassette Check

Run offline, zero-network deterministic agent cassette verification using [`lestercrafton/blood-cassette`](https://github.com/lestercrafton/blood-cassette) (`v0.2.0`, `MIT OR Apache-2.0`).

Compiled and verified on `blood 0.0.21` (`#6a1e4800`, store vintage `#84dcf744`) with `0.0.25`-compatible idioms (`core/` `caps: []`, zero `unsafe`, `cli/` `caps: [.Stdio]`, `6/6` negative compiler fixtures enforcing linear `CassetteSlot` and `ReplayPermit` consumption).

## Procedure

1. **Choose the runner** (inline-only, zero filesystem reads, zero network calls):
   - **Native Blood CLI** (fastest): `$BLOOD_CASSETTE_BIN` built from `lestercrafton/blood-cassette` via `make build`.
   - **Stdio MCP server**: `python3 -I mcp_stdio.py` (published at `io.github.lestercrafton/blood-cassette` `0.2.0`).
   - **Zero-dependency Python skill script**: `python3 -I scripts/cassette_verify.py` from `blood-cassette-skill-v0.2.0.zip` on the GitHub release.
2. **Validate and canonicalize recorded traces**:
   - Feed inline cassette JSON through `verify` or `jcs` to enforce RFC 8785 JCS canonicalization (`6/6` official JCS vectors, `22/22` ES6 float formatting) and strict RFC 8259/7493 JSON checks (`340/340` `nst/JSONTestSuite` parity).
3. **Replay with fault injection**:
   - Exercise all 5 fault classes against recorded tool responses and inspect deterministic diff receipts without touching live APIs (`tau-bench` 165 tasks at `29,163.7 traces/s`, `0.0285 ms` p50 in `--session` mode).

## Verification

```sh
export BLOOD_TOOLCHAIN_AUTO=0 BLOOD_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
python3 -I agensi/blood-cassette-check/scripts/cassette_verify.py demo
```

## Scope

Offline deterministic trace replay, JCS canonicalization, and fault injection over supplied inline JSON only. Does not perform live HTTP calls, modify local files, or replace full integration tests against real downstream services.
