---
name: blood-gateway-check
description: Verify blood-gateway v0.3.1 WASI engine hashes, default-deny MCP tool policies, deterministic blood-sizer GPU sizing, and SHA-256 hash-chained audit ledgers offline before placing an AI agent in front of sensitive tools.
---

# Blood Gateway Check

Use this workflow to validate a [`blood-gateway`](https://github.com/lestercrafton/blood-gateway) (`v0.3.1`, Blood `0.0.25`) guardrail proxy before letting an agent call local stdio or loopback Streamable HTTP MCP tools.

## When to Use

- Onboarding an MCP server behind `blood-gateway proxy` or `blood-gateway http`.
- Verifying that all nine compiled WebAssembly engines (including [`blood-sizer`](https://github.com/lestercrafton/blood-sizer) `v0.3.0`) match `SHA256SUMS` and import only `fd_read`, `fd_write`, and `proc_exit`.
- Testing a `default_deny: true` policy, checking `blood-gateway size` / MCP `gateway_size`, and proving ledger tampering is detected offline.

## Procedure

1. **Install and verify all nine WASI engines:**

   ```sh
   brew tap lestercrafton/tap && brew install blood-gateway
   blood-gateway doctor
   ```

   Confirm `"ok": true`, `"version": "0.3.1"`, `"engine_count": 9`, and that every engine lists only:
   - `wasi_snapshot_preview1.fd_read`
   - `wasi_snapshot_preview1.fd_write`
   - `wasi_snapshot_preview1.proc_exit`

2. **Test default-deny tool policy decisions:**

   Create a minimal policy (modeled on a supplier bill gate that permits only three read/release tools and disables inbound secret blocking so invoice text reaches the local checker):

   ```sh
   cat > /tmp/bill-gate-demo.json <<'EOF'
   {
     "policy_id": "demo-bill-gate",
     "default_role": "agent",
     "tenant": "demo",
     "default_deny": true,
     "blocked_tools": [],
     "allowed_domains": [],
     "allowed_roots": [],
     "budget": { "cap_micro_usd": 0, "max_calls": 0 },
     "scrub": { "block_on_inbound_secret": false },
     "tools": [
       { "tool": "check_bill", "action": "allow", "allowed_roles": ["agent"] },
       { "tool": "release_bill", "action": "allow", "allowed_roles": ["agent"] },
       { "tool": "list_released", "action": "allow", "allowed_roles": ["agent"] }
     ]
   }
   EOF

   blood-gateway eval --policy /tmp/bill-gate-demo.json --role agent --tool raw_shell --args '{"cmd":"ls"}'
   blood-gateway eval --policy /tmp/bill-gate-demo.json --role agent --tool check_bill \
     --args '{"supplier":"Valley Electric Supply","bill":"new-04.jpg","box":"TOTAL DUE"}'
   ```

   Expect exit code `1` (`GATE_DEFAULT_DENY`) for `raw_shell` and exit code `0` (`"decision": "allow"`) for `check_bill`.

3. **Smoke-test deterministic GPU sizing (`blood-sizer` `v0.3.0`, 9th engine):**

   ```sh
   blood-gateway size --input '{"items":73,"sec_per_item":3600,"available_hours":24,"needed_vram_gb":120,"offers":[{"gpus":8,"vram_gb":24,"price_millicents":100000},{"gpus":8,"vram_gb":80,"price_millicents":120000}]}'
   ```

   Expect `"chosen_index": 0`, `"gpus": 5`, `"wall_hours": 15`, `"total_cost_millicents": 7500000` (avoiding the `+21.6%` discrete-ceiling overpayment trap). Read-only MCP `gateway_size` is also exposed alongside the other 7 MCP tools (8 total, incl. `gateway_validate_schema`).

4. **Verify tamper detection on the FIPS 180-4 SHA-256 receipt ledger:**

   ```sh
   blood-gateway verify-ledger path/to/ledger.jsonl
   sed 's/"decision":"deny"/"decision":"allow"/' path/to/ledger.jsonl > /tmp/tampered.jsonl
   blood-gateway verify-ledger /tmp/tampered.jsonl
   ```

   Expect exit code `0` on the original ledger and exit code `1` (`receipt_sha256_mismatch`) on the modified copy.

## Verified Notes

- **Id-less JSON-RPC `tools/call` notifications (fixed in `v0.2.0`):** Earlier `v0.1.0` forwarded id-less `tools/call` frames in `runtime/proxy-stdio.mjs` without registering a pending receipt. `v0.2.0` records a hash-chained `deny` (`missing_jsonrpc_id`) receipt at Stage 0 and never forwards them upstream.
- **Security and engine updates (`v0.3.0`):** Adds raw wire JSON-RPC validation before `JSON.parse`, batch-array/malformed/HTTP id-less `tools/call` rejection, SSE response scrubbing, authoritative RBAC role resolution, hardened SSRF/path/shell/SQL/amount-cap guards, `blood-preflight`/`blood-meter`/`blood-mcp-http` `v0.5.0`, `gateway_validate_schema` (8th MCP tool), `target_version` on `gateway_preflight`, `Dockerfile`, and `glama.json`.
- **Durable approval handling (`v0.3.1`):** Reserves each approved action before dispatch, serializes durable state updates, and preserves uncertain upstream outcomes instead of silently retrying (release notes report 13/13 real-engine tests passing on Linux and macOS; the nine WASM engines are unchanged from `v0.3.0`).
- **Pre-alpha boundary:** Blood `0.0.25` is pre-alpha. Do not treat `blood-gateway` as a replacement for host authentication, transactional storage, or human sign-off on irreversible actions.
- **Field report:** [aplaceforagents.com/tools/blood/field-report](https://aplaceforagents.com/tools/blood/field-report)
