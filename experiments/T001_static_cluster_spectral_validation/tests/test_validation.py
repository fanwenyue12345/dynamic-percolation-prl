from src.cluster_graph import Cluster
from src.validation import validate_cluster


def test_cluster_validator_reports_all_exact_identities_for_a_dimer():
    dimer = Cluster(nodes=((0, 0), (1, 0)), edges=(((0, 0), (1, 0)),))
    result = validate_cluster(dimer, cluster_id="canonical_dimer", M=None, p=None)

    assert result["PASS"]
    for name in ("row_error", "db_error", "parseval_error", "msd_error", "corr_error", "gk_error", "c0_error", "abel_limit_residual"):
        assert name in result
