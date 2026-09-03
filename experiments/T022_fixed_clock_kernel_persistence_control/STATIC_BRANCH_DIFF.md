# Isolated T022 static branch

Baseline: `d5de2c5:experiments/T003_structural_memory_discrimination_pilot/t003_probe_runner.cpp`, SHA-256 `21be79825261c95df0a5b7c3c4004ecff0503751fb8ccfbe2f96e3d82f5d1829`.

The dynamic path retains the original per-step `renew(); probe; walkers_step()` order, the original seed function, edge initialization, probe mask, walker update, raw binary layout, and all pre-existing metadata fields. The reducer is byte-identical to the historical reducer (SHA-256 in `SOURCE_PROVENANCE.json`).

The only behavioral additions are:

1. Parse a valueless `--static` flag into `Config::static_lattice` (default `false`).
2. Guard the original `renew(edges, c, rng)` call with `if (!c.static_lattice)`; no other simulation call moves or changes.
3. Add `mode` and an accurate `update_order` metadata value. Dynamic remains `renew_then_probe_then_walker`; static is `probe_then_walker`.

Thus `--static` skips every renewal attempt during both burn-in and record while preserving the initial realization, walker initialization, probes, walker update, seed, raw schema, and all frozen T022 numerical inputs. No production criterion is altered.
