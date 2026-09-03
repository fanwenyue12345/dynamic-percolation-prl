# T011 production provenance

This record was created before any T011 production trajectory or EMSD curve
was generated. It records the fixed source and build identity and the exact
per-run command template from `../PREREGISTRATION.md`.

## Source and build

- Repository source commit: `6b4c7e0`
- Current source SHA-256: `bb9e35267b773279374e862df606dee56a693d66a6e15ef06561a1c62a58e137`
- Compiler: `Apple clang version 17.0.0 (clang-1700.6.4.2)`
- Build command:

  ```bash
  g++ -std=c++11 -O2 -Wall -Wextra -pedantic '-DD001_SOURCE_CODE_ID="6b4c7e0"' simulation/dynamic_pbc/main_localmc_pbc_t002.cpp -o experiments/T011_alpha_resolution_protocol/production/build/t011_simulator
  ```

- Built executable SHA-256: `36e1629b755b35c3261f414335172d08ae6aa53f875e2dc21c173a38bdc2c801`
- Built executable size: `100176` bytes

## Frozen production command

For `tau` in `1000 10000` and `run` in `101` through `132`:

```bash
./production/build/t011_simulator --m 200 --p 0.38 --tau "$tau" --gamma 1 --run "$run" --max-time 100000 --n-particles 64 --linear-cutoff 1024 --log-samples 1600 --runs-dir "production/raw/tau_${tau}/run$(printf '%03d' "$run")"
```

## Raw-file manifest

`raw_sha256.txt` contains one SHA-256 entry for each of the 64 raw EMSD files,
ordered by relative path. Each condition contains exactly the frozen run IDs
101--132 and each raw curve has 2629 lines (four metadata/header lines plus
2625 samples). The 64-file manifest was generated immediately after production
and before aggregation.
