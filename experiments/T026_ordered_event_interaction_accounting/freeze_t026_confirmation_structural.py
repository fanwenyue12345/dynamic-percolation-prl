"""T026 confirmation event-only archive allowlist (reduction implementation pending)."""

def confirmation_event_member_names():
    return tuple(f"t026_raw/dynamic_confirmation/p045_run{run_id}/{name}"
                 for run_id in range(507, 513) for name in ("metadata.json", "event_records.bin"))

def freeze_confirmation_pair_prediction():
    raise RuntimeError("T026 confirmation reducer is not implemented")
