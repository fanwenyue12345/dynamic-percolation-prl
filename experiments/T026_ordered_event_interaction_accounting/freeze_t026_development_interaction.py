"""T026 development-only archive allowlist (reduction implementation pending)."""

def development_member_names():
    return tuple(f"t026_raw/dynamic_development/p045_run{run_id}/{name}"
                 for run_id in range(501, 507)
                 for name in ("metadata.json", "event_records.bin", "velocity.bin", "walker_ids.txt"))
