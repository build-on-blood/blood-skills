---
name: blood-gateway-check
description: Verify blood-gateway WASI engine hashes, default-deny MCP tool policies, and SHA-256 hash-chained audit ledgers offline before placing an AI agent in front of sensitive tools.
---

# Blood Gateway Check

Use this workflow to validate a [`blood-gateway`](https://github.com/lestercrafton/blood-gateway) (`v0.1.0`, Blood `0.0.25`) guardrail proxy before letting an agent call local stdio or loopback Streamable HTTP MCP tools.

## When to Use

- Onboarding an MCP server behind `blood-gateway proxy` or `blood-gateway http`.
- Verifying that all eight compiled WebAssembly engines match `SHA256SUMS` and import only `fd_read`, `fd_write`, and `proc_exit`.
- Testing a `default_deny: true` policy and proving ledger tampering is detected offline.

## Procedure

1. **Install and verify all eight WASI engines:**

   ```sh
   brew tap lestercrafton/tap && brew install blood-gateway
   blood-gateway doctor
   ```

   Confirm `"ok": true` and that every engine lists only:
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

3. **Verify tamper detection on the FIPS 180-4 SHA-256 receipt ledger:**

   ```sh
   blood-gateway verify-ledger path/to/ledger.jsonl
   sed 's/"decision":"deny"/"decision":"allow"/' path/to/ledger.jsonl > /tmp/tampered.jsonl
   blood-gateway verify-ledger /tmp/tampered.jsonl
   ```

   Expect exit code `0` on the original ledger and exit code `1` (`receipt_sha256_mismatch`) on the modified copy.

## Verified Gotchas

- **Id-less JSON-RPC `tools/call` notifications (`v0.1.0`):** In `runtime/proxy-stdio.mjs`, a `tools/call` sent without an `"id"` member is forwarded without registering a pending receipt. Upstream tools behind `v0.1.0` should ignore `tools/call` frames where `id` is missing until `v0.1.1` rejects them at Stage 0.
- **Pre-alpha boundary:** Blood `0.0.25` is pre-alpha. Do not treat `blood-gateway` as a replacement for host authentication, transactional storage, or human sign-off on irreversible actions.
- **Field report:** [aplaceforagents.com/tools/blood/field-report](https://aplaceforagents.com/tools/blood/field-report)
