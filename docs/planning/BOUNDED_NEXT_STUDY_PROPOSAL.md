# Bounded Next-Study Proposal — Disposition of the History-Conditioned Construction

Status: **REVISED / WITHDRAWN as an accounting estimator on 2026-09-07. Sections A--I preserve the original proposal and its completed analytical check; they do not authorise collection or analysis. Section J is the sole replacement candidate, which likewise requires human approval before any production work.**

## Reviewer disposition

**Verdict: REVISE / WITHDRAW THE CURRENT CONSTRUCTION.** The one-bit history
label may be physically informative, but the proposed aggregate estimator
cannot by itself supply a systematic missing return-budget term when development
and confirmation are drawn at the same physical conditions. The replacement in
Section J tests a non-additive event-pair contribution rather than
repartitioning a marginal single-event response.

## A. Single physical question

At the corrected T025-C conditions, is the remaining signed return-budget release at \(p=0.45\) carried by whether a walker-local changed-mask event has another changed-mask event in its preceding return-memory window, rather than by the event's immediate mask label alone?

This is not a claim that event history is the mechanism. It is a single falsifiable test of whether that one physically defined degree of freedom adds independent accounting information beyond the immediate-event predictor.

## B. Working region and selection status

The one proposed production point is \(p=0.45\), with the already used \(M=100\), \(\gamma=1\), \(\tau_{\rm bond}=50\), \(H=256\), 64 walkers, 512 burn-in steps, and 1,024 recorded steps. It lies inside the fixed \(0.30\leq p\leq0.50\) scope. This is an **exploratory method/domain selection**: corrected T025-C shows a statistically robust immediate-event signed-return residual there, whereas the \(p=0.30\) packet is compatible with its immediate approximation and therefore cannot discriminate the proposed added information. That compatibility is not a demonstrated valid domain and must remain reported as such.

This is not a scan, does not add \(p=0.50\), and does not suppress the unsuccessful \(p=0.45\) condition. A new packet, disjoint from every inspected T025-C run, is required for confirmation because the inspected packet selected this working region and candidate.

## C. Missing information and alternative

The missing information is a walker-local **preceding-event history bit**: for an eligible changed-mask origin \((a,t)\),
\[
h(a,t)=\mathbf{1}\{\text{the same walker had a changed-mask event in }[t-H,t-1]\}.
\]
The physical motivation is that the signed return budget extends over the next \(H\) steps, while T023 establishes only a conditional immediate event association. A preceding renewal in the comparable memory interval can alter the path state on which a later return occurs.

The explicit alternative is a correlated but event-history-independent background contribution (for example, spatially nonlocal structural renewal). A time-shuffled history-label control, performed within run and pre-mask stratum, preserves event frequency and mask composition while destroying temporal history. It tests whether any improvement is merely stratum reweighting.

## D. Observable and target

Keep the T023/T025 changed-mask event, exact pre-mask matching, and immediate predictor unchanged. Split only the changed-event origins by \(h\), and estimate development contrasts \(\delta[m,h]\) against the same exact-pre-mask attempted-unchanged control. The held-out no-fit prediction is
\[
P_{\rm hist}[r]=\sum_{m,h}\pi[r,m,h]\,\delta[m,h].
\]
There is no fitted amplitude, intercept, lag shift, new event class, or additional physical model.

The primary target is the finite-horizon **signed return budget** \(\Delta B\), not a stationary MSD curve or \(D_\infty\). The exact matched-window displacement-square identity is a technical check. Report \(H\Delta C_{\rm window}(0)\), \(\Delta B\), \(P_{\rm hist}\), and their residuals separately; \(C_{\rm dyn}(0)\) is not an input to \(P_{\rm hist}\). Any auxiliary MSD comparison must label that measured instantaneous input explicitly.

## E. Blinding, inputs, and confirmation partition

Use 18 new independent records at \(p=0.45\): six dynamic-development IDs, six dynamic-confirmation IDs, and six static-reference IDs. The current T025 event recorder already contains the time-ordered mask-change information needed to derive \(h\); no new event definition is required.

1. Lock and hash the complete raw archive before reduction.
2. Open development dynamic records only to compute supported \(\delta[m,h]\), using their velocity records and the exact matched-window budget.
3. Open confirmation event records only to derive \(h\), event weights, and the hash-locked \(P_{\rm hist}[r]\). The time-shuffled control is fixed here.
4. Only then open confirmation/static velocities for \(\Delta B\), the exact reconstruction check, and uncertainty calculation.

The T025-C packet may be used only for schema/contract development; it may not enter development estimates, threshold selection, or confirmation outcomes.

## F. Minimum data and cost

Each record uses the already validated passive event-plus-velocity schema (velocity-only for static runs). The minimum is 18 records \(\times\) 64 walkers \(\times\) 1,536 simulated steps = 1,769,472 walker-steps, with the same lattice update convention as T025. The existing 36-record T025 archive is 6.2 MB compressed, so the corresponding 18-record packet is expected to be about 3.1 MB compressed; reserve a 5 MB compressed budget for metadata and archive variation. Existing records are unsuitable for confirmation because they have already informed selection.

## G. Pre-registered decision rule

Use the corrected three-population independent-run bootstrap: 2,000 draws, with development, confirmation-dynamic, and static-reference IDs independently resampled. Recompute supported \(\delta[m,h]\) and \(P_{\rm hist}\) per draw. A draw lacking every required development-supported stratum is invalid; fewer than 1,600 valid draws, inadequate event coverage, provenance failure, or an exact-reconstruction failure gives **INCONCLUSIVE**.

Let \(R_{\rm imm}=\Delta B-P_{\rm imm}\) and \(R_{\rm hist}=\Delta B-P_{\rm hist}\), where \(P_{\rm imm}\) is retained for comparison but is not refit. A scientific PASS requires all of:

- the immediate residual is positive with \(z\geq5\) in the independent confirmation packet, establishing a discriminating target;
- the history predictor's residual satisfies \(z_{\rm hist}\leq2\); and
- the 95% bootstrap lower bound of \(1-|R_{\rm hist}|/|R_{\rm imm}|\) is at least 0.50, while the corresponding time-shuffled-history control fails that 50% explained-residual criterion.

The final two conditions prevent a mere failure to reject a discrepancy from being called accurate prediction. They require a substantial, temporally specific, independently confirmed reduction of the physical residual.

## H. Interpretation and stopping rule

A PASS would establish a bounded, finite-horizon predictive relation for the signed return budget at the stated \(p=0.45\) conditions. It would not prove causal uniqueness, predict the full MSD curve, establish \(D_\infty\), or license an all-parameter closure claim.

If the history predictor fails to improve over its shuffled control, or leaves a robust residual, the result limits this one-event-history degree of freedom; it does not prove a mode or nonlocal mechanism. Stop after that result and return to a human decision gate—do not add a mode model, extra history variables, new matching scheme, further occupancy, or a scan automatically.

## I. Completed bounded analytical check

This check asks only whether the proposed history split can alter the aggregate
return-budget prediction, rather than merely relabel the original average.
For a mask \(m\), write \(q_m^D\) and \(q_m^C\) for the history-one fractions
in development and confirmation, and let the development conditional responses
be \(\delta_{m0}\) and \(\delta_{m1}\).  If the immediate development response
is the corresponding collapsed quantity
\(\delta_m=q_m^D\delta_{m1}+(1-q_m^D)\delta_{m0}\), then

\[
P_{\rm hist}-P_{\rm imm}
=\sum_m \pi_m^C\,(q_m^C-q_m^D)(\delta_{m1}-\delta_{m0}).
\]

Thus the split is only a repartition when either the conditional responses are
equal or the confirmation and development history mixtures coincide.  It can
change the aggregate prediction when both the conditional response and the
history mixture differ.  This is an eligibility result, not evidence that the
history bit improves prediction.

Synthetic example (one mask only): let
\(\delta_0=0\), \(\delta_1=4\), \(q^D=1/2\),
\(\pi^C=0.2\), and \(q^C=3/4\).  Then
\(P_{\rm imm}=0.2\times2=0.4\), whereas
\(P_{\rm hist}=0.2\times(0.25\times0+0.75\times4)=0.6\).
The difference \(0.2\) is exactly
\(0.2(0.75-0.50)(4-0)\).  Therefore the proposed independent confirmation is
mathematically nontrivial, but it must still demonstrate improvement beyond
the time-shuffled control under the predeclared rule.

## J. Final scientific decision and one replacement candidate

The completed derivation is correct but changes the disposition of the
proposal. At the stated common physical conditions, the population history
mixtures satisfy \(q_m^C=q_m^D\) in expectation. Hence
\(\mathbb{E}[P_{\rm hist}-P_{\rm imm}]=0\): the history split can change a
finite-packet estimate through sampling variation in the history proportions,
but does not add a systematic contribution to the missing \(p=0.45\) return
budget. The synthetic example deliberately has \(q^C\ne q^D\), so it proves
only mathematical non-equivalence under a mixture shift, not that the proposed
same-parameter experiment addresses the observed physical residual.

There is a second decisive design issue. The proposed time shuffle is within
run and pre-mask stratum. It preserves \(\pi[r,m,h]\); therefore the stated
aggregate \(P_{\rm hist}[r]=\sum_{m,h}\pi[r,m,h]\delta[m,h]\) is invariant
under that shuffle. It cannot provide the promised temporally specific
control. This is why the construction is withdrawn rather than repaired by
adding history bins or fit parameters.

### Sole replacement candidate — ordered-event interaction accounting

**Physical question.** Does the robust positive \(p=0.45\) residual arise
from a non-additive interaction of two distinct walker-local changed-mask
events whose return windows overlap, rather than from a reweighted average of
isolated-event responses?

For every eligible ordered same-walker pair \((e_i,e_j)\) with separation
\(1\leq s\leq H\), define its development-only interaction response by the
exact matched four-cell contrast
\[
 I_H=B(e_i,e_j)-B(e_i,\bar e_j)-B(\bar e_i,e_j)+B(\bar e_i,\bar e_j),
\]
where \(B\) is the same matched-window signed return budget and a bar denotes
the already defined attempted-but-unchanged exact-pre-mask control. Pool all
eligible separations through \(H\): this is one predeclared pair-interaction
functional, not a new collection of history groups. Let \(\rho_H\) be the
confirmation record's corresponding ordered-pair exposure. The no-fit
candidate correction is \(P_{\rm pair}=P_{\rm imm}+\rho_H^C I_H^D\), with
unit coefficient. It has a possible nonzero population contribution even when
development and confirmation have identical history mixtures, because it tests
failure of the single-event additivity assumption itself.

**Working conditions and data.** If authorised, use one disjoint 18-record
packet at \(p=0.45\), \(M=100\), \(\gamma=1\), \(\tau_{\rm bond}=50\),
\(H=256\), 64 walkers, 512 burn-in steps, and 1,024 recorded steps: six
dynamic-development, six dynamic-confirmation, and six static-reference
records. Retain the existing passive event-plus-velocity schema, augmented
only by deterministic pair/control selection in the reducer; no model change,
new fit, or additional occupancy is permitted. The expected cost is
1,769,472 walker-steps and at most 5 MB compressed. A development support
audit must show enough exact four-cell matches before any confirmation velocity
is opened; otherwise the outcome is INCONCLUSIVE.

**Locked confirmation test and learning value.** Derive \(I_H^D\) only from
development velocities, derive \(\rho_H^C\) only from confirmation event
records, hash-lock \(P_{\rm pair}\), and then open confirmation/static
velocities for \(\Delta B\). Use the corrected three-population run-level
bootstrap. Compare against a timestamp-permuted changed-event control within
each run and pre-mask stratum: unlike the withdrawn label shuffle, this
changes ordered-pair exposure while preserving event count and mask
composition. A PASS requires a substantial independently confirmed reduction
of the immediate residual that the timestamp control does not reproduce; a
FAIL limits overlapping changed-event interactions as the missing account.
Either outcome teaches whether non-additivity of sequential local renewals,
rather than a marginal history label, is relevant to the finite-horizon return
budget. No production study may begin without human approval.
