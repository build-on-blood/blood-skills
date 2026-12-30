---
name: bloodvessel-verify
description: Verify OCI image layers and exported artifacts with BloodVessel (native container engine written in Blood) before an agent trusts, stores, or assembles them — canonical SHA-256 digest + size check, content-addressed store, re-hash on read. Use whenever an agent downloads, exports, or persists container artifacts.
---

# BloodVessel Verify

An artifact that arrived is not an artifact that is correct. Verify digest and
size with a native binary before use; store content-addressed; re-hash on read.

## When to Use

- An agent downloads an OCI image layer, exported layout blob, or release artifact.
- A build step hands an artifact to another step or to a registry.
- Verifying CI artifacts before deployment.

## Procedure

1. **Install** once: `npm install -g bloodvessel` (or `aqua i z99wE/BloodVessel`, `scoop install bloodvessel` via z99wE bucket, `nix run` via NUR z99wE#bloodvessel).
2. **Digest**: `bloodvessel digest layer.tar.gz` → `sha256:<64hex> <size>`.
3. **Verify** against the expected value: `bloodvessel verify layer.tar.gz sha256:… <size>` — exits non-zero on mismatch, malformed digest, non-regular file, or symlinked final component.
4. **Store content-addressed**: `bloodvessel put layer.tar.gz .bv-store`.
5. **Re-verify on read**: `bloodvessel store-verify sha256:… .bv-store`.
6. In CI, use the GitHub Action `z99wE/bloodvessel-action@v1` with `command: verify`.

## Verified gotchas

- Layers over 64 MiB unpack fine (gzip output cap raised in 0.1.1).
- Hard-link and symlink tar entries fail loudly — do not treat exit 0 as "all entries extracted" for images containing them.
- OCI image config uses spec field `rootfs.diff_ids` (legacy `diffIds` accepted).
- Max blob 64 GiB; input must be stable during verification.
