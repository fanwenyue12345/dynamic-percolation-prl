import numpy as np

from src.random_clusters import components_from_bonds, generate_bond_configuration


def test_random_bond_configuration_is_seed_reproducible_and_has_valid_pbc_edges():
    first = generate_bond_configuration(M=8, p=0.38, rng=np.random.default_rng(1234))
    second = generate_bond_configuration(M=8, p=0.38, rng=np.random.default_rng(1234))

    assert first == second
    assert all(
        (abs(left[0] - right[0]) in (0, 1, 7) and abs(left[1] - right[1]) in (0, 1, 7))
        for left, right in first
    )


def test_component_extraction_counts_singletons_and_preserves_a_pbc_crossing_component():
    components = components_from_bonds(M=5, bonds=(((4, 0), (0, 0)), ((0, 0), (1, 0))))

    sizes = sorted(len(component.nodes) for component in components)
    assert sizes[-1] == 3
    assert sizes.count(1) == 22
