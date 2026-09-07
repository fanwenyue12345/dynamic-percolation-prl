# T024 passive fixed-origin schema

Dynamic T024 records contain metadata.json, walker_ids.txt, velocity.bin, and fixed_origin_masks.bin. The velocity payload is response-only and the structural reducer must not open it.

fixed_origin_masks.bin is origin-time-major and then tagged-walker-major. Each 268-byte little-endian block contains int32 origin_time_index (the zero-based record-window index), int32 origin_x, int32 origin_y, and 256 uint8 masks for lags 0..255 at that exact coordinate in the post-renewal/pre-walker phase. With length 1024, its declared shape is [769,64,256]. Metadata declares T024-fixed-origin-v1, byte order/count, shape, horizon, field list, time reference, phase, run ID, seed, parameters, bounds, tagged IDs, source ID, and existing velocity provenance.

Frozen-reference records use the same velocity/provenance schema but omit fixed_origin_masks.bin because they supply mean(C_fr), not a dynamic structural predictor.
