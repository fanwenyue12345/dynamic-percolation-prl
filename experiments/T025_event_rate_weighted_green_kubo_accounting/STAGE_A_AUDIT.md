# T025 Stage-A identifiability and packet audit

## Boundary

This audit read only tracked protocols, schemas, source contracts, archive member names, and manifest hashes. It did not extract an archive or decode an event, velocity, correlation, Green--Kubo, direct-MSD, or response payload.

## Existing-record audit

| Packet | IDs / provenance | T023 event label available? | Valid T025 split? |
| --- | --- | --- | --- |
| T023 production | Dynamic 1--8 per occupancy; archive SHA-256 `bf4cced381610afadcf181db0a0dae1db188698ec14f940a99f7c93475d2a83d` | Yes: `event_records.bin` contains pre-mask, attempt count, and post-mask; `velocity.bin` exists. | No: all 16 records were opened by the frozen T023 response reduction and there is no static-reference packet. |
| T024 production | Dynamic 101--106 development, 107--112 held-out, static 201--206; archive SHA-256 `10cdf7fc94feca7b696eb5f141193ac5d0bdadb243bdb76ac86740aae6911fbc` | No: `fixed_origin_masks.bin` is post-renewal only, with neither pre-mask nor renewal-attempt field. | No: the T023 changed/unchanged partition cannot be reconstructed. |

The permanently excluded T023 ID 0 and T024 IDs 100/200 are technical preflights and remain ineligible. T010, T022, and D001 likewise lack the same-step walker-centred event fields.

## Frozen conclusion

The accounting construction is uniquely specified in `PREREGISTRATION.md`, but no existing immutable packet can execute a genuinely held-out T025 test. Reusing T023 would reuse response-opened records; using T024 would redefine the primary event after the fact. No existing ID is assigned to T025 response evaluation.

If independent review approves later collection, the minimal disjoint future packet is fixed prospectively: dynamic development IDs 301--306, dynamic held-out IDs 307--312, and static-reference IDs 401--406 at each occupancy. Dynamic records must use the unmodified passive T023 event schema plus velocity; static records use the validated velocity schema. This document does not authorise collection, extraction, or response access.
