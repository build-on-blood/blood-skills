---
name: blood-meter-check
description: Verify overflow-safe integer micro-USD agent budget ledgers (linear BudgetTicket), #1535 idempotency-safe HTTP retry and circuit-breaker rules, and strict JSON Schema Draft 2020-12 validation offline. Use when gating agent spend caps, retry policies, or structured tool schemas.
---

# Blood Meter Check

Run offline, zero-network budget, retry-safety, and Draft 2020-12 schema verification using [`lestercrafton/blood-meter`](https://github.com/lestercrafton/blood-meter) (`v0.1.0`, `MIT OR Apache-2.0`).

Compiled and verified on `blood 0.0.21` (`#6a1e4800`, store vintage `#84dcf744`) with `0.0.25`-compatible idioms (`core/` `caps: []`, zero `unsafe`, `cli/` `caps: [.Stdio, .Env]`, `6/6` negative compiler fixtures enforcing linear `BudgetTicket` reserve/settle/release conservation).

## Procedure

1. **Choose the runner** (inline-only, zero filesystem reads, zero network calls, 1 MiB payload bound):
   - **Native Blood CLI** (fastest): `$BLOOD_METER_BIN` built from `lestercrafton/blood-meter` via `make build`.
   - **Stdio MCP server**: `python3 -I mcp_stdio.py` (4 inline tools: `meter_budget_sim`, `meter_retry_check`, `meter_validate_schema`, `meter_gate`; `io.github.lestercrafton/blood-meter` `0.1.0`).
   - **Zero-dependency Python skill script**: `python3 -I scripts/meter_verify.py` from `blood-meter-skill-v0.1.0.zip` on the GitHub release.
2. **Verify spend limits and `#1535` retry safety**:
   - Send `{"op": "budget", ...}` to enforce exact `u64` `micro_usd` accounting (`reserved + spent + remaining == cap`).
   - Send `{"op": "retry-check", ...}` to block unsafe `POST`/`PUT`/`PATCH`/`DELETE` retries on indeterminate transport or HTTP failures (`408`/`500`/`502`/`504`) without an idempotency key, and verify `CLOSED -> OPEN -> HALF_OPEN` circuit transitions.
3. **Validate Draft 2020-12 schemas and combined gates**:
   - Run `{"op": "validate-schema", ...}` or `{"op": "gate", ...}` for exact decimal `multipleOf`, `1.0` integer semantics, UTF-8 scalar string lengths, and non-invertible `$ref` cycle guards (`81/81` conformance).

## Verification

```sh
export BLOOD_TOOLCHAIN_AUTO=0 BLOOD_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
python3 -I agensi/blood-meter-check/scripts/meter_verify.py demo
```

## Scope

Offline `blood-meter/v1` simulation and policy verification on supplied inline JSON only. Does not execute live HTTP calls, access billing APIs, or replace server-side payment/idempotency stores.
