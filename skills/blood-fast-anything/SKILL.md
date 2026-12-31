---
name: blood-fast-anything
description: Profile Blood 0.0.26 workloads and port CPU-bound hotspots from dynamic languages into verified Blood cdylib or wasm32 modules with interleaved benchmarking and reversible fallbacks. Use when diagnosing slow commands, optimizing Blood hot paths, or evaluating a Blood port.
---

# Blood Fast Anything

> Don't rewrite the whole app in Blood. Profile first, optimize or port the slow 5% in an isolated trial, prove behavioral parity and real speedup, and wire a reversible fallback.

## When to Use

- Diagnosing slow commands or hot functions in a Blood `0.0.26` project.
- Eliminating hidden clones, heap allocations, or boundary overhead in Blood code.
- Evaluating or building a surgical Blood `cdylib` or `wasm32-unknown-unknown` port for a CPU-bound Python, JS/TS, Go, Ruby, or PHP hotspot.

## Procedure

1. **Establish baseline on disposable inputs.** Record the exact command, inputs, exit code, stdout checksum, and any hard time/memory ceilings. For Blood projects, save baselines with `blood profile ENTRY --save baseline` and `blood bench --save baseline`.
2. **Profile before editing.**
   - Blood: `blood profile ENTRY --lines`, `--callers SUBSTR`, `--alloc --heap-live`, and `--static --prove`.
   - Host languages: use the native profiler (`cProfile`/`py-spy`, `node --cpu-prof`, `go test -cpuprofile`).
   - Skip I/O waits and tiny per-call functions unless you can lift the outer batch loop into Blood.
3. **Stage an isolated trial.** Work in a separate worktree or `native/blood_<name>/` micro-package. Run `blood pkg search <kw>` and `blood map --sig 'std.*<kw>*'` before hand-rolling helpers.
4. **Apply one focused change.**
   - **Optimize Blood:** replace cloning defaults (`v.get(i)` -> `v.get_view(i)`, `Vec.append_cloned` -> `Vec.append_move`, `std.json.Value.get` -> `std.json.Cursor.new`), keep `: view str` on string slices `> 23` bytes, reuse `std.bytes.Bytes`, avoid `Vec.remove(0)` in loops, use `@derive(std.SoA)` / `std.simd` / `@overflow(wrap)` / `par_for_chunks_mut` where appropriate, and test `--opt 3`, `--lto thin`, and `--pgo`.
   - **Port to Blood (`needs`-free `package.blood`):** export via `@export("fast_<name>")` (non-generic, no `fails`, no slice returns; return variable-length bytes via caller-owned `mut out: [u8]` + `mut out_len: u64` and an `i32` status code). Build native with `blood build <pkg> --emit cdylib --emit-header out.h --opt 3` or portable Wasm with `--target wasm32-unknown-unknown --emit cdylib`.
5. **Verify parity and measure fairly.**
   - Run `blood check`, `blood lint`, and `blood test --release`.
   - For ports, replay recorded calls (~80%), held-out witnesses (~20%), and synthetic edge cases (empty, huge, integer bounds, `NaN`/`-0.0`, non-ASCII/invalid UTF-8). Confirm the compiled Blood code actually ran and test the fallback with `FAST_BLOOD_DISABLE=1` / `FAST_ANYTHING_DISABLE=1`.
   - Run interleaved AB/BA benchmarks (`>= 6` even runs per side, default `10`) including marshaling/loading/startup via `blood profile ENTRY --against CMD --runs 10` or `interleave_bench.py` from the full skill repository.
   - Check every single run against hard caps — never certify a ceiling from a median alone.
6. **Report and deliver reversibly.** Classify the trial as `verified` (parity + caps + 95% CI > 1.0x), `inconclusive` (noisy CI or missing counter), or `rejected`. Keep the original host implementation behind `FAST_BLOOD_DISABLE=1` (also honoring `FAST_ANYTHING_DISABLE=1`).

## Gotchas (Blood `0.0.26`)

- **Trap firewall on `cdylib`/`staticlib`:** native exports return `0` on trap instead of aborting the host process. Always call `blood_last_trap_code()` immediately on the same thread (`0` = ok; non-zero -> read `blood_last_trap_msg()`).
- **`wasm32` buffer protocol:** call `__wasm_call_ctors()` once if exported, allocate scratch with `blood_alloc(n, 16) >>> 0`, free with `blood_free(ptr, n)`, and refresh typed-array views after any call that could grow memory.
- **Hidden `str.clear()` taint:** `str.clear()` calls `std.rt.str_clear` and demotes pure tests to `HostEffectful`; reuse `std.bytes.Bytes` (`.clear()`) or bind a fresh `let s = ""`.
- **`@budget` placement:** put `@budget(max_heap_allocs: 0, max_buffer_copies: 0)` on a private test wrapper or outer loop, never on a hot inner leaf (it suppresses inlining).
- **Cumulative counters:** `std.perf.heap_allocs()`, `heap_bytes()`, and `buffer_copies()` are monotonic per-thread counters; always measure deltas.
- **Pre-alpha:** Blood is pre-alpha with no backward compatibility before 1.0; crypto and TLS are unaudited.

## References

### Full Skill Files & Harness

- [SKILL.md](https://github.com/ChargingTrex/fast-anything-blood/blob/main/skills/fast-anything-blood/SKILL.md) — Core 6-step workflow, mode router, and non-negotiable rules.
- [references/blood-optimization.md](https://github.com/ChargingTrex/fast-anything-blood/blob/main/skills/fast-anything-blood/references/blood-optimization.md) — Mode A profiling, clone elimination, SIMD/SoA, parallelism, build flags, and `@budget`.
- [references/porting-to-blood.md](https://github.com/ChargingTrex/fast-anything-blood/blob/main/skills/fast-anything-blood/references/porting-to-blood.md) — Mode B `cdylib` and `wasm32` ports, `@export` ABI rules, trap firewall, and reversible Python/Node bridges.
- [references/verification-and-auditing.md](https://github.com/ChargingTrex/fast-anything-blood/blob/main/skills/fast-anything-blood/references/verification-and-auditing.md) — 3-tier parity checks, held-out replay, `pkg/verify`, interleaved CI, and every-run caps.
- [scripts/interleave_bench.py](https://github.com/ChargingTrex/fast-anything-blood/blob/main/skills/fast-anything-blood/scripts/interleave_bench.py) — Zero-dependency Python 3 AB/BA interleaved benchmark harness.

### Upstream References

- [anomalyco/blood](https://github.com/anomalyco/blood) — Canonical Blood compiler and standard library (tested against `0.0.26`).
- [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) — Original Rust-targeted Fast Anything workflow that inspired this Blood adaptation.
