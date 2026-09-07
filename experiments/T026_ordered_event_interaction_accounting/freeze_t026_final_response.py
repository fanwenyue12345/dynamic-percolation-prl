"""T026 response-phase archive allowlist (reduction implementation pending)."""

def response_velocity_member_names():
    return tuple(f"t026_raw/{mode}/p045_run{run_id}/velocity.bin"
                 for mode, ids in (("dynamic_confirmation", range(507, 513)),
                                   ("static_reference", range(601, 607))) for run_id in ids)
