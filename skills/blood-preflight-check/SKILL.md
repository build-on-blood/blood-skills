---
name: blood-preflight-check
description: Preflight-check Blood source code, package.blood manifests, and ANSI/JSON compiler diagnostics offline for 28 cross-language traps, 9 0.0.21-to-0.0.25 compatibility breaks, capability mismatches, and OASIS SARIF 2.1.0 export. Use before running `blood check`, `blood build`, or upgrading Blood toolchains.
---

# Blood Preflight Check

Run offline static preflight checks on inline Blood source code, `package.blood` manifests, and raw compiler output using [`lestercrafton/blood-preflight`](https://github.com/lestercrafton/blood-preflight) (`v0.2.0`, `MIT OR Apache-2.0`).

Verified against `blood 0.0.21` (`#6a1e4800`, store vintage `#84dcf744`); statically scanned against 3,565 files from `anomalyco/blood@v0.0.25` with 0 false positives on hard-error and new `v0.2.0` rules.

## Procedure

1. **Choose the runner** (no filesystem reads or network access; payloads bounded to 1 MiB):
   - **Native Blood CLI** (fastest): `$BLOOD_PREFLIGHT_BIN` (built from `lestercrafton/blood-preflight` via `make build`).
   - **Stdio MCP server**: `python3 -I mcp_stdio.py` (6 inline `readOnlyHint: true` tools: `preflight_audit`, `preflight_audit_package`, `preflight_sarif`, `preflight_explain`, `preflight_compat`, `preflight_normalize`).
   - **Zero-dependency Python skill script**: `python3 -I scripts/preflight_verify.py` from `blood-preflight-skill-v0.2.0.zip` in the GitHub release.
2. **Audit source before calling `blood check`**:
   - Send `{"source": "...", "manifest": "...", "target_version": "0.0.25", "mode": "compiler"}` to `audit` (or `preflight_audit`).
   - Set `"mode": "compiler"` to suppress style-only rules (`TRAP_SEMICOLON_STMT`, `TRAP_MISSING_VISIBILITY`) while still catching all 26 hard syntax/trap rules (`9/9` of `anomalyco/blood#5817`, `12/12` zero-ambiguity `#7804` + retired `.copy()`) and 9 `0.0.21 -> 0.0.25` compatibility breaks.
3. **Audit multi-file packages for least privilege**:
   - Send `{"sources": [{"file": "...", "source": "..."}], "manifest": "..."}` to `audit_package` (or `preflight_audit_package`) so capability usage is unioned across files before checking `CAPS_OVERBROAD_UNUSED`.
4. **Normalize compiler output to save context tokens**:
   - Pipe raw ANSI or JSON output from `blood --json check`, `blood lint --json` (v0 & v1 without double-counting), or `blood test --json` into `normalize` or `explain` (`52.8%–90.3%` byte reduction on verbose logs and live `blood --json check` outputs).
5. **Export CI diagnostics (optional)**:
   - Use `sarif` (or `preflight_sarif`) to emit OASIS SARIF 2.1.0 JSON for GitHub Code Scanning and editors.

## Verification

```sh
export BLOOD_TOOLCHAIN_AUTO=0 BLOOD_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
python3 -I agensi/blood-preflight-check/scripts/preflight_verify.py demo
```

## Scope

Static preflight only — does not replace `blood check`, `blood lint`, or `blood test` for full type inference, borrow/linearity checking, or codegen.
