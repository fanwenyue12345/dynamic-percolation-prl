# 2026-09-09 — Escape-based MSD research direction decision

## Motivation

The project returns to the original physical question:

static finite cluster confinement → dynamic renewal → cluster escape → long-time transport.

The purpose is not to add another phenomenological correction to MSD, but to identify the coarse-grained physical process that converts static localization into dynamic transport.

## Preserved theoretical backbone

The Green–Kubo / return-correlation framework remains the mathematical backbone:

static cluster localization originates from cancellation of positive instantaneous motion by long-lived negative return correlations.

Dynamic renewal is hypothesized to reduce this cancellation by allowing the walker to escape the explored cluster before full return memory develops.

## New research emphasis

Cluster escape statistics will be investigated as the intermediate physical description between microscopic bond renewal and macroscopic MSD.

The working hypothesis is:

bond renewal
→ accessible-cluster reorganization
→ escape-time statistics
→ coarse-grained transport
→ MSD and D∞.

## First analysis before new production simulations

Reuse existing simulator and trajectory outputs. Do not redesign the simulation code.

Audit whether existing data contain sufficient information for:

- walker position history;
- accessible-cluster membership;
- cluster size s(t);
- first escape time from an initial accessible cluster;
- escape displacement;
- escape waiting-time distribution.

## Candidate observables

Measure:

1. Escape-time distribution:

ψ(T_escape)

2. Cluster-conditioned escape statistics:

P(T_escape | s)

3. Scaling relations:

τ_escape(s)

4. Coarse-grained diffusion estimate:

D_escape ≈ <ΔR_escape²> / (4<T_escape>)

with correlation corrections included if escape episodes are not independent.

## Relation to Green–Kubo

Escape statistics are not a replacement for return-correlation theory.

They provide a coarse-grained interpretation of how renewal interrupts static return memory.

The final goal remains connecting:

static cluster spectrum
+
return-memory loss
+
escape statistics
→
independent prediction of dynamic MSD.

## Immediate next gate

Before new simulations:

1. locate existing trajectory and event outputs;
2. determine whether cluster escape can be reconstructed from existing data;
3. define a precise escape event;
4. only then decide whether additional production trajectories are required.

No higher-order event model, extra fitting term, or new simulator design is authorized by this decision.
