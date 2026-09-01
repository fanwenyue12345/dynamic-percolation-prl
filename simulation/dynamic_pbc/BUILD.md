# Build and baseline check

The copied source has no external dependencies beyond a C++11 compiler.

```bash
g++ -std=c++11 -O2 -Wall -Wextra -pedantic \
  simulation/dynamic_pbc/main_localmc_pbc_t002.cpp \
  -o simulation/dynamic_pbc/localmc_pbc_t002
```

For the original/copy regression, compile the immutable original separately and run both with the same parameters, for example:

```bash
./original --m 10 --p 0.38 --tau 100 --gamma 1 --run 1 \
  --max-time 20 --n-particles 20 --runs-dir /tmp/original-output
./localmc_pbc_t002 --m 10 --p 0.38 --tau 100 --gamma 1 --run 1 \
  --max-time 20 --n-particles 20 --runs-dir /tmp/instrumented-output
diff -ru /tmp/original-output /tmp/instrumented-output
```

The test runner builds temporary executables itself; no generated executables or raw trajectories are committed.
