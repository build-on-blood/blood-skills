# Blood Skills

> Coding-agent skills for writing, gating, and verifying [Blood](https://github.com/anomalyco/blood) projects. Blood 0.0.28 is the current release contributors build on (previous pin: 0.0.23).

Maintained by [Build on Blood (BoB)](https://github.com/build-on-blood). **Blood in, Blood out.**

Each skill is a folder under `skills/` with a `SKILL.md` file: YAML frontmatter (`name`, `description`) followed by a procedure an agent can follow and a list of verified Blood gotchas.

## Skills

| Skill | Use it to |
| --- | --- |
| [blood-capability-gate](skills/blood-capability-gate/SKILL.md) | Design, enforce, and verify fail-closed capability ceilings (`caps: [...]`, `needs { ... }`, compile-time negative leak controls). |
| [blood-factory-build](skills/blood-factory-build/SKILL.md) | Build, test, and verify byte-identical reproducibility of Blood executables and `cdylib` libraries, with SHA256 manifests and receipts. |
| [blood-wasm-build](skills/blood-wasm-build/SKILL.md) | Build, reproduce, and runtime-test WebAssembly modules for Blood 0.0.28, the current release contributors build on (previous pin: 0.0.23) (`--target wasm32-wasip1`, `--target wasm32-unknown-unknown`, 0-import `caps: []` cdylibs, Node.js WASI). |
| [blood-bench-repro](skills/blood-bench-repro/SKILL.md) | Design and report cross-language benchmarks with cross-verified output digests, warmups, median/min/max timings, hardware-tagged receipts, and `MEASURED` vs `REPORTED` labels. |
| [blood-install](skills/blood-install/SKILL.md) | Adopt Blood into existing Node/TS, Python, C/C++, Rust, Go, or MCP repos via `install-blood` (0-import Wasm drop-in, native/sidecar attach, hot-path conversion, lockfile verification, and skill install). |
| [blood-verified-writer](skills/blood-verified-writer/SKILL.md) | Save state files so a concurrent or hostile holder can never cause a silent loss (temp write, fsync, atomic rename, read-back verify; torn reads count as loud). |
| [blood-gateway-check](skills/blood-gateway-check/SKILL.md) | Verify `blood-gateway` (`v0.3.1`, 9 WASM engines incl. `blood-sizer`, 8 read-only MCP tools) hashes, default-deny MCP tool policies, GPU sizing, and SHA-256 hash-chained audit ledgers offline. |

## Install

Copy a skill folder into the skills directory your coding agent reads, for example:

```sh
git clone https://github.com/build-on-blood/blood-skills
cp -r blood-skills/skills/blood-capability-gate <agent-skills-directory>/
```

## Lint

```sh
python3 scripts/lint_skills.py
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the organization rules in [build-on-blood/.github](https://github.com/build-on-blood/.github/blob/main/ORG-RULES.md).

## License

[MIT](LICENSE)
