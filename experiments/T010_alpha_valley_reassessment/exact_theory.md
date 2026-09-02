# Exact kinematics and the conditional alpha-valley theorem

This note separates exact properties of the stationary joint walker--bond
process from the extra hypothesis needed to call the observed alpha valley a
common memory law.

## Joint Markov process and projected memory

Let X_n = (R_n, B_n) contain the walker position and the full bond state after
update n.  With independent bond switching and the stated walker rule, X_n is
a time-homogeneous Markov chain with transition operator P.  In a stationary
ensemble with invariant measure pi, let V_n = R_(n+1) - R_n and define

    C(k) = expectation_pi[V_0 dot V_k].

The position process alone need not be Markovian: eliminating B_n leaves a
history-dependent projected propagator.  A standard projection onto resolved
walker variables gives a discrete Mori--Zwanzig form: instantaneous projected
evolution plus a convolution over earlier resolved states with a memory
kernel.  This is an exact representation of the eliminated bond variables; it
does not identify that kernel with a particular renewal function.

## Exact discrete Green--Kubo identities

Stationarity alone gives the exact identities

    M(n) = n C(0) + 2 sum_{k=1}^{n-1} (n-k) C(k),
    K(n) = M(n+1) - M(n) = C(0) + 2 sum_{k=1}^{n} C(k).

No independence assumption is used.  If a diffusive limit exists in two
dimensions, K(infinity) = 4 D-infinity.  The validated static finite-cluster
baseline instead has vanishing long-time slope.  These facts are kinematic,
not a causal account of how renewal changes transport.

The square lattice has an even/odd return oscillation.  T010 therefore reports
the documented two-step convention at midpoint time t = 2m + 1:

    K_2(t) = [M(2m+2) - M(2m)] / 2,
    M_2(t) = [M(2m+2) + M(2m)] / 2,
    alpha_2(t) = t K_2(t) / M_2(t).

For a linear MSD this is exact; otherwise it is the explicitly defined
parity-regularized finite-difference estimator.  It does not alter the source
data or remove correlations from the Green--Kubo sum.

## Conditional valley theorem

**Theorem.** Suppose M(t) is the integral from 0 to t of K(s), where
K(t) = K-infinity + h(t), K-infinity is positive, and h is nonnegative,
nonconstant, nonincreasing, and tends to zero.  Then

    alpha(t) = t K(t) / M(t) <= 1,

with strict inequality wherever h has decreased on [0,t], and alpha(t) tends
to one at late times.  If K is continuous, this nontrivial depression followed
by the unit limiting value has a finite-time global minimum: an alpha valley.

**Proof.** Monotonicity gives integral_0^t h(s) ds >= t h(t), which proves the
inequality.  Since h tends to zero, its Cesaro mean tends to zero, proving the
late-time limit.  Continuity, a strict value below one, and unit values at the
two ends establish the existence of the minimum.

The theorem is deliberately conditional.  It says what follows if a positive
slope relaxes to a nonzero plateau; it does not establish that bond renewal
produces that shape or that one Phi applies to different conditions.

## Candidate law and parameter-free reconstruction

The sole empirical candidate is

    K(t) = K-infinity + [K(0)-K-infinity] Phi(t/tm).

Once Phi, tm, and K-infinity = 4 D-infinity are independently fixed, alpha is
parameter-free.  In continuum notation,

    alpha(t) = t [K-infinity + DeltaK Phi(t/tm)] /
               [K-infinity t + DeltaK tm integral_0^(t/tm) Phi(u) du].

T010 applies the same relation by documented two-step discrete quadrature.
T002 has no validated asymptotic D-infinity, so its 193--255 tail is a
diagnostic normalization only and cannot supply the physical plateau input.
