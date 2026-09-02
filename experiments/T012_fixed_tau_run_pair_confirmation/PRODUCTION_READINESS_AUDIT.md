# T012 physical production readiness audit

## Question

Can the independently reviewed commit
`27ab949b351f21376938f72166f99c0a38c536f6` execute the authorized physical
24-run T012 production without changing source, RNG, thresholds, pairing,
inputs, or artifact schema?

## Evidence

The reviewed package contains `scripts/t012_inference.py`,
`scripts/run_synthetic_preflight.py`, synthetic fixtures, and the two recorded
synthetic output trees. The inference module accepts only explicit in-memory
`RunPacket` objects. Its module documentation and source state that it has no
file discovery or physical-input reader. The only packaged runner is explicitly
synthetic-only; its raw writer produces deterministic artificial records and
its CLI accepts only a synthetic preflight output directory.

The committed `PREREGISTRATION.md` likewise defines a synthetic-only input
universe and says there is no command-line physical input path. No raw path
template, physical reader, physical-run recorder, production manifest writer,
or physical estimator runner exists under the reviewed T012 package.

## Result

Physical production was not started. There are no run IDs 201--224, no physical
72-entry manifest, and no physical estimator/bootstrap/permutation/decision
artifacts. Treating synthetic fixture files as physical raw records would
violate both the requested physical-data requirement and the preregistration.

The only available historical implementation that writes the requested
three-file raw shape belongs to the separate T003 package. Reusing or adapting
it would introduce a production component that is absent from the sealed T012
commit, so it is not an authorized substitute.

## Required resolution

Before physical production, provide the separately frozen and reviewed physical
recorder/reader/runner plus its exact artifact schema, or authorize a new
implementation followed by an independent preflight review. Until then, the
T012 physical outcome is `FAIL/INCONCLUSIVE` because a required production
artifact path is missing; this is not a physical association result.
