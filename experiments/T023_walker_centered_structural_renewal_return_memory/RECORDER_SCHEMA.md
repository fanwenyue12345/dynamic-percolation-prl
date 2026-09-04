# T023 passive event-record schema

Each production or excluded-preflight record directory contains the existing
`velocity.bin`, `walker_ids.txt`, and `metadata.json`, plus `event_records.bin`.
The event payload is time-major then tagged-walker-major. Every record is 14
little-endian bytes: `int32 x_pre`, `int32 y_pre`, `uint8 mask_before`, `int32
renewal_attempts_t`, `uint8 mask_after`.

The local-mask bit ordering is fixed as east `1`, south `2`, west `4`, north
`8`. `x_pre,y_pre` are periodic coordinates before renewal. `mask_before` is
read before the unchanged renewal; `mask_after` is read after it at the same
coordinate and before the unchanged walker update. The velocity record remains
the contiguous post-walker `(dx,dy)` int8 pair. No payload field consumes RNG.

`metadata.json` identifies schema `T023-event-v1`, source ID, parameters, run
ID and seed, record bounds, tagged IDs, exact update order, record shape, and
byte counts. The event is `mask_before != mask_after`; its only control is
`renewal_attempts_t > 0 && mask_before == mask_after`.
