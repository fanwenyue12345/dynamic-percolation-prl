# T001 Static Cluster Spectral Validation Report

## A. Environment
- Python: 3.9.1
- NumPy: 2.0.2
- Matplotlib: 3.9.4
- SciPy: not installed (not used; `numpy.linalg.eigh` is the symmetric eigensolver)
- Git commit: b8f543d5164f95ba74a1f5b09eee98121af812b4
- Random seed: 20260831

## B. Canonical tests
| case | size | expected property | result |
|---|---:|---|---|
| A_dimer | 2 | nu=-1 retained; exact 0/1 parity MSD | PASS |
| B_line3 | 3 | pi=(1/4,1/2,1/4) | PASS |
| C_cycle4 | 4 | degeneracy and nu=-1 | PASS |
| D_T | 4 | Rpi2 differs from Rg2 | PASS |
| E_pbc_crossing | 3 | raw squared bond length 49; unwrapped length squared 1 | PASS |
| F_wrapping | 4 | deliberate PBC winding detected and excluded | PASS |

## C. Random-cluster tests
- configurations generated: 9
- singleton clusters skipped: 105
- wrapping clusters skipped: 0
- oversize clusters skipped (>200): 0
- finite non-wrapping clusters tested: 135
- passed: 135
- failed: 0

## D. Maximum errors
- row_error: 0.000e+00
- db_error: 1.388e-17
- orth_error: 2.665e-15
- parseval_error: 2.842e-14
- msd_error: 8.082e-13
- corr_error: 4.052e-15
- gk_error: 8.047e-13
- c0_error: 1.910e-14

## E. Monte Carlo independent third check
- evaluated points: 510
- points satisfying |MC-exact| <= 4 MC_SE: 510/510

## Figure contracts
- V1 asks whether the retained nu=-1 mode causes raw-MSD parity; data are exact dimer matrix/spectral values, axes are t and m_C(t), and it establishes the need for adjacent-time averaging.
- V2--V4 use exact stationary-origin observables for an irregular cluster: direct/spectral/GK MSD, C_C(l), and the equal finite-difference/cumulative/spectral slopes. They establish algebraic reconstruction, not dynamic transport.
- V5 uses closed-form S(z) for the listed z values; its x axis is 1-z and confirms the Abel limit. V6 uses all finite batch rows; axes are cluster size and maximum exact error. Finite precision and the selected finite-cluster ensemble limit both plots to this static validation.

## Phase-1 questions
- Q1: YES — direct matrix powers and the spectral MSD agree within the stated tolerance on all tested clusters.
- Q2: YES — MSD second differences and spectral correlations agree within tolerance.
- Q3: YES — Green--Kubo reconstructs the exact MSD within tolerance.
- Q4: YES — every connected bipartite test retains nu=-1; the dimer explicitly displays raw parity oscillation, removed by adjacent-time averaging.
- Q5: YES — the Abel-regularized static correlation sum approaches zero, cancelling C(0)=1.

ALL EXACT VALIDATION TESTS PASSED
