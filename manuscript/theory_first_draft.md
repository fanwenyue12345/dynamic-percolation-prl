# Confinement, Structural Renewal, and First Escape on Dynamically Disordered Networks

*A theoretical framework connecting finite-cluster exploration to transport*

**Anonymous internal theory draft — 3 December 2026**

> Status: working theoretical framework, not a validated final manuscript. Exact identities are distinguished from closures and approximations. No figures are included in this text version.

---






































Confinement, Structural Renewal, and First Escape on
Dynamically Disordered Networks

A theoretical framework connecting finite-cluster exploration to transport

Anonymous

December 2026

Abstract

A particle moving on a disordered network can be localized by the finite connected
component containing its initial position. If the bonds renew in time, this confinement is no
longer permanent: network changes can create new accessible routes, but a bond update does
not necessarily produce a successful particle escape. We formulate a theoretical framework
that separates four levels of dynamics: microscopic bond renewal, exploration of a frozen
finite cluster, reorganization of the region accessible to the walker, and first passage out of
the initial cluster. The microscopic process is Markovian in the joint walker–bond state,
while the position-only dynamics is generally non-Markovian after the bond variables are
eliminated. For a frozen finite cluster, we derive the degree-weighted spectral representation
of the mean-squared displacement and identify the protocol-dependent localization plateau.
For the renewing network, we define fixed-anchor and Lagrangian measures of accessible-
cluster persistence and an exact killed-kernel representation of the first-escape distribution.
A boundary-gating calculation gives a controlled slow-renewal reference scale, while making
explicit why the first opening of a boundary bond is only a necessary opportunity, not a
sufficient escape event. Finally, we connect first escape to displacement through an exact
pre-/post-escape decomposition and state the assumptions under which a renewal-reward
estimate of long-time diffusion is valid. The framework identifies the relevant competing
clocks and yields testable relations without assuming that the microscopic bond-renewal
time is itself a cluster lifetime or an escape time. It also delineates which closures require
independent validation, particularly the conversion of structural reorganization into successful
escape and the transfer of escape statistics into macroscopic transport.

1 Introduction

Transport in a disordered medium is often described by separating the geometry of the medium
from the motion of a tracer. In a static porous material or a bond-percolation network, this
separation is natural: the geometry determines which sites communicate, and the walker explores
the connected component containing its initial position. Below the percolation threshold, this
component is finite with probability one in the infinite system, so a walker cannot travel arbitrarily
far. Its mean-squared displacement (MSD) approaches a finite, protocol-dependent localization
scale. Near criticality, the broad distribution of cluster sizes and the fractal geometry of large
clusters generate broad exploration times and anomalous transport over intermediate scales
[1, 2, 3].

The situation changes when the network itself evolves. A closed bond can open and connect
the walker to sites that were not initially accessible; an open bond can close and remove a
route or split the region currently accessible to the particle. The instantaneous bond occupation
probability may remain unchanged while the temporal persistence of the network varies. Thus
equal-time connectivity alone does not determine the motion. The particle explores a structure

1



that can reorganize during the exploration itself. Dynamic bond-percolation models provide a
minimal setting for this problem and have been studied in connection with diffusion, mixing,
and hitting times [4, 5, 6].

A central conceptual distinction is required. A microscopic bond update is not necessarily a
transport-relevant event. Updating a bond far from the walker may leave its accessible region
unchanged. Updating a redundant bond inside a loop may change the microscopic configuration
without changing connectivity. Conversely, a single bridge opening at the boundary of a finite
component may connect the walker to a large external region. Even then, the particle must be at
the appropriate endpoint and choose the newly available edge before the opportunity disappears.
We therefore distinguish (i) an update attempt, (ii) an actual change of bond state, (iii) a change
in the connected region accessible from the walker, and (iv) a successful first exit of the particle.
These events are related, but they are not interchangeable.

The purpose of this work is to construct a theory around this hierarchy. The starting point is
a random walk on a square lattice with independently renewing bonds. We first establish the
static reference problem: how a finite cluster confines a walker, what its localization scale is, and
which spectral modes determine the time needed to explore it. We then formulate the exact
joint walker–bond dynamics and explain why eliminating the bond variables produces memory
in the position process. At the mesoscopic level, we define the accessible cluster at the walker’s
location and quantify its reorganization through set changes and persistence. At the first-passage
level, we define escape from the fixed set of sites belonging to the initial cluster. This definition
isolates the release of the initial geometric constraint without confusing it with a bond opening
or with every later return and re-escape.

The resulting picture is not based on a single time scale. The microscopic bond clock, the
internal exploration spectrum of a finite cluster, the persistence time of the accessible topology,
and the first-escape time have different meanings. A useful theory must explain how they are
related rather than identify them by assumption. We also show how the first-escape event can
be connected to displacement through an exact decomposition into motion accumulated before
and after escape. This final connection is important because leaving the initial cluster does not,
by itself, imply that the particle has entered ordinary diffusion: post-escape motion can remain
correlated with the pre-escape displacement and with the evolving environment.

The framework is deliberately separated into exact statements and closures. The joint Markov
description, the frozen-cluster spectral representation, the killed-kernel formula for first escape,
and the displacement decomposition are exact for the stated model. The reduction of structural
changes to an effective renewal clock, the use of a boundary-opening rate as an escape estimate,
and the conversion of escape events into a long-time diffusion coefficient require additional
assumptions. This distinction is essential: it makes the theory falsifiable and prevents an
empirical scaling relation from being mistaken for a microscopic derivation.

2 Microscopic model

2.1 Lattice and bond ensemble

We consider a square lattice of linear size M with periodic boundary conditions and lattice
spacing set to unity. The set of sites is

V = {(x, y) : x, y = 0, 1, . . . ,M − 1}, (2.1)

and the number of undirected nearest-neighbour bonds is Nb = 2M2. Each bond e = ⟨ij⟩ carries
an occupation variable be ∈ {0, 1}, where be = 1 denotes an open bond. At every fixed time, the

2



bond configuration is sampled from the product Bernoulli measure

πp(b) =
Nb∏
e=1

pbe(1 − p)1−be . (2.2)

For the infinite square lattice, the static bond-percolation threshold is pc = 1/2. The parameter
p controls the equal-time geometry; it does not specify how long a particular bond retains its
state.

2.2 Local heat-bath renewal

One walker step consists of a bond-renewal stage followed by a walker move. During the renewal
stage, the number of update attempts is Poisson distributed,

Kt ∼ Poisson
(
Nb

τbond

)
. (2.3)

At each attempt, one of the Nb bonds is selected uniformly with replacement, and its state is
redrawn independently from a Bernoulli distribution with open probability p. Thus a selected
bond is not forced to flip: it may be redrawn in its previous state. For a specified bond, the
number of selections during one walker step is Poisson with mean 1/τbond. Consequently, its
one-step transition probabilities are

P (0 → 1) = p
(
1 − e−1/τbond

)
, (2.4)

P (1 → 0) = (1 − p)
(
1 − e−1/τbond

)
. (2.5)

The stationary open probability remains p. The conditional expectation obeys

E[be(t+ 1) − p | be(t)] = e−1/τbond [be(t) − p], (2.6)

so the stationary single-bond correlation is

E[(be(t) − p)(be(0) − p)] = p(1 − p)e−t/τbond . (2.7)

Equation (2.7) gives the microscopic bond persistence time. It is not the lifetime of the cluster
accessible to a walker and is not a first-escape time.

The distinction between an update attempt and an actual state change is explicit in this
construction. In a stationary configuration, the probability that a selected redraw changes the
state is 2p(1 − p), so the mean number of state-changing redraws per walker step is 2p(1 −
p)Nb/τbond. This count still does not determine how often the walker-accessible component
changes: most bond updates need not affect that component.

2.3 Degree-normalized random walk

Let Xt be the walker position immediately before the renewal stage at step t, and let b+
t denote

the bond configuration after renewal. The open degree of site i is

ki(t) =
∑
j∼i

b+
ij,t. (2.8)

The walker chooses uniformly among open nearest-neighbour bonds. Its conditional transition
kernel is

Pb+
t

(i, j) =


1/ki(t), b+

ij,t = 1, ki(t) > 0,
1, j = i, ki(t) = 0,
0, otherwise.

(2.9)

3



If the current site is isolated after renewal, the walker remains there for that step. The bond
update precedes the move; this order is part of the model definition. Displacements are computed
from unwrapped coordinates Yt, so a periodic-boundary crossing contributes a nearest-neighbour
step rather than an artificial jump across the simulation box.

2.4 Joint Markov process

The position alone is generally not a Markov state because its future transition probabilities
depend on the unobserved bond configuration. The pair (Xt,bt) is Markovian. Let Rτbond(b′ | b)
be the renewal kernel generated by Eq. (2.3) and the heat-bath redraws. The joint one-step
transition kernel is

K[(i,b), (j,b′)] = Rτbond(b′ | b)Pb′(i, j). (2.10)

The stationary bond marginal is Eq. (2.2); the joint stationary distribution of walker and bonds
need not factorize because the walker samples environments through its trajectory.

3 Frozen finite clusters: confinement and exploration

3.1 Stationary measure of the frozen walk

Fix a bond configuration and consider a finite connected component C containing at least one
edge. Let AC be its adjacency matrix and DC = diag(ki) its degree matrix. The transition
matrix of the frozen walker is

PC = D−1
C AC . (3.1)

Because the graph is undirected, the walk is reversible with stationary distribution

πi = ki∑
j∈C kj

. (3.2)

This is degree weighted, not uniform over sites. The symmetric representative is

SC = D
1/2
C PCD

−1/2
C = D

−1/2
C ACD

−1/2
C . (3.3)

Its eigenvalues are real and lie in [−1, 1]. Write them as 1 = ν0, ν1, . . . , νs−1, with the stationary
mode corresponding to ν0 = 1.

3.2 Spectral representation of the MSD

For a stationary time origin, define the degree-weighted centre

r̄π =
∑
i∈C

πiri (3.4)

and the stationary coordinate covariance

CC(n) = Eπ [(rXn − r̄π) · (rX0 − r̄π)] . (3.5)

The spectral decomposition of the reversible propagator gives

CC(n) =
∑
m≥1

am(C)νn
m, am(C) ≥ 0, (3.6)

4



where the coefficients are squared projections of the coordinate observables onto the non-stationary
eigenmodes. Therefore

mC(n) ≡ Eπ|Yn − Y0|2 = 2
∑
m≥1

am(C) (1 − νn
m) . (3.7)

Equation (3.7) is an exact finite-cluster representation. It shows that a finite cluster has a finite
spatial exploration scale and a spectrum of relaxation times, rather than a single universal filling
time.

For a non-bipartite finite cluster, all non-stationary eigenvalues satisfy |νm| < 1 and the
stationary-origin MSD converges to

ξ2
π→π,C = 2

∑
m≥1

am(C) = 2R2
π,C , (3.8)

where R2
π,C = ∑

i πi|ri − r̄π|2. A connected bipartite graph has an eigenvalue −1, so the raw
discrete-time MSD can retain an even–odd oscillation. In that case, the plateau is understood as
a Cesàro or adjacent-time average, or the periodic mode is treated explicitly. It must not be
silently discarded.

The plateau also depends on the initial-site protocol. If the initial site is uniform on C but
the endpoint is sampled from the stationary distribution after relaxation, the long-time averaged
MSD is

ξ2
u→π,C = R2

g,C +R2
π,C + |rcm,C − r̄π,C |2, (3.9)

where R2
g,C = s−1 ∑

i∈C |ri − rcm,C|2. Equations (3.8) and (3.9) are not interchangeable. A
geometric estimate based only on 2R2

g is a useful reference, but the benchmark used in a
simulation must match its initial-site and time-origin protocol.

3.3 Exploration times and critical geometry

The slowest non-stationary relaxation mode defines a spectral relaxation scale. If ν1 is the largest
nontrivial eigenvalue below unity, one may define

τ spec
C = 1

1 − ν1
. (3.10)

For a bipartite chain, this scale describes the slow mode near +1 but does not remove the
period-two mode at −1; a true mixing-time statement requires a lazy-chain or parity-aware
convention. We therefore use τ spec

C as a spectral relaxation scale, not automatically as the exact
first-passage time to a boundary or as a universal mixing time.

In the critical scaling regime of two-dimensional percolation, the mass–radius relation and
random-walk exploration time have the forms

RC ∼ s1/df , τ explore
C ∼ Rdw

C ∼ sdw/df , (3.11)

where df is the fractal dimension and dw the walk dimension. On an incipient infinite cluster, the
corresponding displacement scale obeys ⟨r2(t)⟩ ∼ t2/dw . These are critical-regime benchmarks.
Away from criticality, the finite-cluster cutoff and the distribution of shapes and bottlenecks
matter; Eq. (3.11) should not be imposed as a universal law for all subcritical clusters.

The ensemble of initial clusters is also sampled with a size bias. If ns denotes the number
density of clusters of mass s, a uniformly selected lattice site belongs to a size-s cluster with
probability proportional to sns:

Ws = sns∑
r≥1 rnr

. (3.12)

Thus the cluster-number distribution and the distribution experienced by a randomly placed
walker are different. This distinction is essential when averaging cluster-resolved escape statistics.

5



4 Structural renewal as seen by the walker

4.1 Accessible-cluster changes

A bond flip matters for confinement only if it changes the connected set available from the
walker’s current position. Let C(i,b) denote the open-bond component containing site i. At a
renewal stage, compare the components before and after renewal from the same anchor position
Xt:

C−
t = C(Xt,b−

t ), C+
t = C(Xt,b+

t ). (4.1)

The same anchor removes the trivial difference due solely to walker displacement. The change in
component size is

∆st = |C+
t | − |C−

t |, (4.2)

but size alone does not detect a replacement of accessible sites at nearly constant mass. We
therefore define the Jaccard distance

dJ,t = 1 − |C−
t ∩ C+

t |
|C−

t ∪ C+
t |
, 0 ≤ dJ,t ≤ 1. (4.3)

We also separate newly accessible and newly inaccessible sites,

G+
t = |C+

t \ C−
t |, G−

t = |C−
t \ C+

t |. (4.4)

A positive G+
t identifies newly accessible sites relative to the pre-renewal component; G−

t records
sites removed from that component. Neither quantity alone proves that the walker will visit the
new sites.

For a pre-renewal component of size s, define the probability of a component-changing renewal
and its conditional impact,

Pchg(s) = P(dJ,t > 0 | |C−
t | = s), (4.5)

IJ(s) = E[dJ,t | dJ,t > 0, |C−
t | = s]. (4.6)

Their product is the mean Jaccard change conditional on the pre-renewal size:

SJ(s) = E[dJ,t | |C−
t | = s] = Pchg(s)IJ(s). (4.7)

This factorization separates the frequency of structural change from its typical magnitude. It
does not yet measure successful particle escape.

4.2 Fixed-anchor and Lagrangian persistence

Two persistence functions distinguish environmental renewal from the topology sampled along
the trajectory. The fixed-anchor overlap is

Jtopo(∆) = Et

[
|C(Xt,b+

t ) ∩ C(Xt,b+
t+∆)|

|C(Xt,b+
t ) ∪ C(Xt,b+

t+∆)|

]
. (4.8)

The Lagrangian overlap follows the walker:

JLag(∆) = Et

[
|C(Xt,b+

t ) ∩ C(Xt+∆,b+
t+∆)|

|C(Xt,b+
t ) ∪ C(Xt+∆,b+

t+∆)|

]
. (4.9)

6



The first probes topology at a fixed spatial anchor; the second combines environmental renewal
with the motion of the tracer. Because independent components can have nonzero overlap in a
finite periodic box, define a baseline-subtracted persistence

Qa(∆) = Ja(∆) − Ja(∞)
1 − Ja(∞) , a ∈ {topo,Lag}. (4.10)

When the integral converges, an effective Lagrangian renewal time is

τren =
∑
∆≥0

QLag(∆) ∆t. (4.11)

This is an operational time of the accessible environment sampled by the walker. It is not identical
by definition to τbond. Near criticality or in a finite system with wrapping components, the overlap
baseline and the definition of the accessible set require particular care; finite non-wrapping and
wrapping components should not be mixed without an explicit convention.

A renewal stage can be counted as a component-changing event with probability Pchg. If
successive stages were independent, the mean waiting time between such events would be

τchg = [− ln(1 − Pchg)]−1 ≃ P−1
chg (Pchg ≪ 1). (4.12)

In general, τchg and τren need not agree: many small changes may occur without erasing the
accessible region, while a single bridge event may reorganize it strongly. Comparing τbond, τchg,
and τren tests how the microscopic bond clock is transformed by local topology.

5 First escape from the initial cluster

5.1 Definition and exact killed-kernel representation

At time zero, let C0 = C(X0,b0) be the connected component of the initial site in the initial
bond configuration. The set of sites in C0 is thereafter held fixed as a reference, while the physical
bond configuration continues to renew. The first-escape time is

Tesc = inf{t ≥ 1 : Xt /∈ C0}. (5.1)

Opening a boundary bond does not itself count as escape; the walker must actually occupy a
site outside the initial set. A particle that exits and later returns remains classified as having
experienced its first escape. Thus Tesc is a first-passage time relative to a fixed initial region, not
a repeated-exit waiting time and not a label for whether the particle is currently mobile.

The first-passage problem can be written exactly as a killed Markov chain in the joint state
space. Let Ω0 = {(i,b) : i ∈ C0} and let K0 be the restriction of the joint kernel (2.10) to
transitions that remain inside C0. This restricted kernel is substochastic because probability is
lost when the walker moves outside C0. For an initial joint distribution µ0 supported on Ω0, the
survival probability is

Φ(t) = P(Tesc > t) = µ0K
t
01. (5.2)

The first-escape probability mass function and discrete hazard are

ψ(t) = P(Tesc = t) = Φ(t− 1) − Φ(t), (5.3)

h(t) = P(Tesc = t | Tesc ≥ t) = ψ(t)
Φ(t− 1) . (5.4)

Equations (5.2)–(5.4) are exact but generally not computationally tractable in the full joint state
space. They define the target quantities that reduced descriptions must approximate.

7



5.2 Cluster-size conditioning and ensemble mixing

Let S0 = |C0| denote the initial cluster size. The size-conditioned survival and first-escape
distribution are

Φs(t) = P(Tesc > t | S0 = s), ψs(t) = Φs(t− 1) − Φs(t). (5.5)

The mean first-escape time, when finite, is

µs = E[Tesc | S0 = s] =
∞∑

t=0
Φs(t). (5.6)

If Ws = P(S0 = s) is the initial particle-weighted cluster-size distribution, the ensemble survival
and mean waiting time are

Φall(t) =
∑

s

WsΦs(t), (5.7)

µall =
∑

s

Wsµs. (5.8)

For a uniform initial site on the lattice, Ws is proportional to sns, not to ns itself. The
cluster-number distribution and the particle-weighted distribution therefore answer different
questions.

The composition of the particles that have not yet escaped is

P (S0 = s | Tesc > t) = WsΦs(t)∑
r WrΦr(t) . (5.9)

This is a selection effect in the surviving ensemble. It does not imply that particles possess fixed
fast or slow identities: all particles obey the same microscopic rules, while their initial geometries
and stochastic histories differ.

In a continuous-time interpolation, define the conditional escape rate (hazard)

hs(t) = − d
dt ln Φs(t). (5.10)

The evolution of the surviving size composition then obeys
d
dt lnP (S0 = s | Tesc > t) = hall(t) − hs(t), (5.11)

where hall(t) = − d ln Φall/ dt is the ensemble hazard. Thus a size class becomes enriched among
survivors precisely when its instantaneous escape rate is below the ensemble rate. Equation (5.11)
is a useful interpretation of late-survivor composition; it does not by itself identify the microscopic
cause of a changing hazard.

5.3 Boundary opening as a necessary opportunity

For a finite initial cluster C0, let nb(C0) be the number of lattice bonds with exactly one endpoint
in C0. Since C0 is the initial connected component, all these boundary bonds are closed at time
zero. Under the heat-bath rule, the probability that a specified initially closed boundary bond is
open after one renewal stage is

q+ = p
(
1 − e−1/τbond

)
. (5.12)

The boundary bonds evolve independently. Therefore, the probability that at least one boundary
bond is open after the first renewal stage is

q∂C = 1 − (1 − q+)nb(C0). (5.13)

8



If Tgate is the first sampled step at which at least one boundary bond is open, then its mean is
geometric:

E[Tgate | C0] = 1
1 − [1 − p(1 − e−1/τbond)]nb(C0) . (5.14)

In the slow-renewal limit, 1 − e−1/τbond ≃ 1/τbond and, when pnb/τbond ≪ 1,

E[Tgate | C0] ≃ τbond
pnb(C0) . (5.15)

This is a boundary-opening clock, not an exact particle-escape time. In the stated update-then-
move protocol, an open boundary bond is only an available route at the walker-move stage.
The particle must occupy its internal endpoint and choose that bond; the bond may also close
before the particle reaches it. Consequently, Tesc is generally no shorter than the first sampled
boundary-opening time under this definition, but the ratio between the two depends on the
internal walk and on the persistence of the opened route.

A useful dimensionless comparison is between an internal exploration scale and the boundary-
opening scale. For a particular cluster, one may use a spectral relaxation time or a more targeted
first-passage time to the set of boundary endpoints. These are not identical. The smallest
spectral gap describes the slowest non-stationary relaxation mode, whereas a boundary-hitting
time depends on the location and accessibility of the target set. The relevant comparison must
therefore be specified rather than inferred from cluster mass alone.

5.4 A gated-escape closure and its limitations

The simplest gated approximation assumes that boundary openings occur as rare opportunities
and that each opportunity is used with an effective probability ηC before it disappears. In a
dilute-event approximation, this gives

λesc(C) ≃ λgate(C) ηC , λgate(C) ≃ pnb(C)
τbond

. (5.16)

Here ηC is not a free synonym for an effective number of boundary bonds. It summarizes
the probability that a newly available boundary route is actually reached and traversed under
the evolving internal dynamics. It can depend on the walker position, the internal bond
configuration, the duration of the open window, and correlations between successive opportunities.
Equation (5.16) is a closure, not an identity. It is expected to be most useful when boundary-
opening events are well separated and a single opportunity can be treated approximately
independently. When internal bonds renew on comparable time scales, or when a particle requires
several reorganizations before exiting, a single constant ηC may be insufficient.

6 From first escape to displacement and transport

6.1 Exact pre- and post-escape displacement decomposition

Let Yt be the unwrapped particle position with Y0 = 0. For a trajectory that has escaped by
time t, define

B = YTesc , Rt = Yt − YTesc . (6.1)

Then Yt = B +Rt and, exactly,

|Yt|2 = |B|2 + |Rt|2 + 2B ·Rt. (6.2)

9



The ensemble MSD can therefore be decomposed as

M(t) =E[|Yt|2 1{Tesc>t}]
+ E[|B|2 1{Tesc≤t}] + E[|Rt|2 1{Tesc≤t}]
+ 2E[B ·Rt 1{Tesc≤t}]. (6.3)

This is a bookkeeping identity. It makes clear that the displacement accumulated before first
escape, the displacement accumulated after first escape, and their signed cross correlation all
contribute to the final displacement. A negative cross term indicates cancellation of the pre-escape
displacement by subsequent motion; it is not, by itself, a probability of returning to the initial
cluster.

Conditioning on initial size s and escape time u gives the exact representation

M(t) =
∑

s

Ws

[
Φs(t)mun,s(t) +

t∑
u=1

ψs(u)Ks(t, u)
]
, (6.4)

where mun,s(t) = E[|Yt|2 | S0 = s, Tesc > t] and

Ks(t, u) = E[|Yt|2 | S0 = s, Tesc = u]. (6.5)

Writing a = t− u and using Eq. (6.2),

Ks(t, u) = bs(u) + ks(a | u) + 2χs(u, a), (6.6)

with

bs(u) = E[|B|2 | S0 = s, Tesc = u], (6.7)
ks(a | u) = E[|Ru+a|2 | S0 = s, Tesc = u], (6.8)
χs(u, a) = E[B ·Ru+a | S0 = s, Tesc = u]. (6.9)

The dependence on the escape time u is retained in the exact definitions. Replacing ks(a | u) by
an age-only function ks(a), neglecting χs, or replacing bs(u) by an unconditional frozen-cluster
MSD are additional approximations that require independent tests. In particular, first escape does
not imply immediate normal diffusion and does not erase the particle’s pre-escape displacement
history.

6.2 Velocity correlations and the long-time diffusion coefficient

Let vt = Yt+1 − Yt be the one-step displacement. The MSD has the exact discrete-time identity

M(n) =
n−1∑
t=0

E[|vt|2] + 2
∑

0≤t<u<n

E[vt · vu]. (6.10)

If the increments become stationary at long times and the velocity correlation C(k) = E[vk · v0]
is summable, then

M(n) ∼ κ∞n, κ∞ = C(0) + 2
∞∑

k=1
C(k). (6.11)

In two dimensions, the conventional diffusion coefficient is D∞ = κ∞/4. Equation (6.11) shows
why local motion alone does not determine long-time diffusion: correlations between successive
steps can enhance or cancel the accumulated displacement. If the correlation sum is not absolutely
convergent, an appropriate finite-time or Abel-regularized limit must be specified; a finite-horizon
reconstruction is not automatically an asymptotic diffusion coefficient.

10



6.3 Renewal-reward estimate: a controlled coarse-grained limit

A common coarse-graining divides a trajectory into exploration windows of durations W1,W2, . . .,
each ending when the accessible environment has renewed sufficiently to start a new statistically
equivalent stage. If the windows form an independent renewal process, have finite mean duration,
and the net displacements ∆Yi of different windows are independent with zero mean, then the
renewal-reward theorem gives

D = E[|∆Y|2]
4E[W ] (d = 2). (6.12)

If a window of duration w produces the frozen-cluster confined MSD mconf(w), a further
approximation is

κ∞ ≃ E[mconf(W )]
E[W ] . (6.13)

For an exponential window distribution with mean τR, this becomes

κ∞ ≃ 1
τ2

R

∫ ∞

0
e−w/τRmconf(w) dw. (6.14)

These equations are not exact consequences of the microscopic bond model. They require renewal-
like windows and negligible inter-window displacement correlations. If successive windows are
correlated, cross-window terms must be retained, and the renewal-reward estimate can fail. In
the slow-renewal limit, if a typical window is long enough to approach a localization plateau ξ2

eff ,
Eq. (6.13) gives the parametric estimate κ∞ ∼ ξ2

eff/τR.

7 The hierarchy of clocks and the confinement–release crossover

The model contains several distinct times:

• τbond: the microscopic refresh time of a specified bond;

• τ spec
C or a target-specific first-passage time: an internal exploration scale of a frozen cluster;

• τren: the persistence time of the accessible topology sampled along the walker trajectory;

• τgate: the time until a boundary route first becomes available;

• τesc: the first time the particle actually leaves the initial cluster.

No equality among these quantities follows from their definitions. A natural dimensionless
comparison for the development of a confinement plateau is

Λ = texplore
τren

. (7.1)

When Λ ≪ 1, the accessible topology persists long enough for the walker to explore much of
its current component, so a pronounced finite-cluster localization regime can develop before
renewal. When Λ ≳ 1, structural renewal competes with or interrupts the exploration process.
This comparison concerns the persistence of the region experienced by the walker; replacing τren
by τbond is an additional approximation that must be justified.

The release problem has a second comparison. The boundary-opening time depends on nb(C0),
whereas the probability of using an opening depends on the internal dynamics and the duration
of the open state. A schematic two-clock description is therefore

τesc(C0) ∼ F(τgate(C0), thit(C0), τinternal renewal; GC0) , (7.2)

11



where thit denotes a target-specific time to reach a boundary endpoint and GC0 represents geometric
information beyond mass alone. Equation (7.2) is a statement of the required dependencies,
not a closed formula. Its purpose is to prevent a common over-simplification: the number of
boundary bonds and the cluster size do not, by themselves, determine whether a walker can
exploit an opening.

The theory therefore predicts a hierarchy rather than a single universal clock. Static geometry
sets the available exploration scales; renewal controls how long the environment remains relevant;
boundary openings provide opportunities; the walker converts only some opportunities into
successful first exits; and the displacement correlations determine how these exits accumulate
into macroscopic transport.

8 Discussion and scope

The framework clarifies which parts of the confinement–release problem can be derived exactly
and which require a closure. The static finite-cluster walk is a reversible Markov chain and
admits an exact spectral MSD. The dynamic walker–bond process is also Markovian when the full
bond configuration is retained. The position-only process, however, is not generally Markovian,
because the eliminated bonds carry information about which routes have recently opened, closed,
or remained accessible. A theory that replaces the environment by a single scalar renewal time is
therefore a coarse-graining, not an exact reduction.

The first-escape definition provides a precise bridge between static geometry and dynamic
release. It asks when a particle first leaves the set of sites that was connected to its initial
position. It does not count a boundary bond opening as an escape, and it does not classify the
particle as permanently free after the event. This distinction is especially important for identical
particles: early and late escape are histories conditioned on different initial geometries and
stochastic environments, not permanent species labels. The size-resolved survival functions and
their mixture determine the mean waiting time and the composition of the surviving population.
A late-survivor enrichment is therefore a dynamical selection effect, not evidence for intrinsically
slow particles.

The boundary-opening estimate supplies a transparent slow-renewal reference. Its asymptotic
form, τbond/(pnb), explains why boundary multiplicity can influence the scale of the first available
exit opportunity. It does not predict the actual first-escape time unless an opening is used
with high probability. The difference between opportunity and successful escape is where
internal exploration, boundary-endpoint occupancy, open-window duration, and internal bond
rearrangement enter. A geometry-only prediction must therefore combine boundary information
with a measure of internal accessibility; the spectral gap is one candidate scale, but a target-specific
first-passage statistic can be more directly relevant.

The displacement decomposition then separates release from transport. Even with an exact
first-escape distribution, the MSD is not determined unless the displacement at escape and the
subsequent signed displacement correlations are known or modeled. This is why equal escaped
fractions need not imply equal transport states. The B/R identity is exact, but the age-only
post-escape kernel and the neglect of cross correlations are not. A successful theory must either
derive these kernels from the joint process or identify a controlled regime in which they simplify.

Several limits remain outside the present closed description. Wrapping clusters near or above
criticality require separate treatment because their frozen motion is not bounded in the same way
as finite non-wrapping clusters. The critical random-walk exponent dw provides a reference for
exploration on an incipient infinite cluster, but finite subcritical clusters have a broad distribution
of shapes, bottlenecks, and spectral modes. Likewise, the boundary-gating approximation is most
transparent for rare, well-separated opening opportunities; rapid renewal and strong internal

12



rearrangement require the full joint dynamics or a more detailed reduced model. Finally, the
renewal-reward estimate of D∞ is valid only when the coarse-grained windows are sufficiently
renewal-like and inter-window correlations are controlled.

The central theoretical message is therefore not that one time scale controls all transport.
Rather, confinement and release emerge from a sequence of filters: the static cluster determines
what can be explored; temporal renewal changes what is accessible; only some structural changes
become successful first exits; and only the signed accumulation of subsequent displacements
determines the long-time diffusion coefficient.

9 Conclusions

We have formulated a theory framework for a random walker on a dynamically renewing
bond-percolation network. The construction separates microscopic bond renewal, frozen-cluster
exploration, walker-accessible structural reorganization, first escape from the initial cluster,
and the accumulation of displacement into macroscopic transport. The frozen finite-cluster
problem is described exactly by a reversible spectral representation, while the full dynamic
process is Markovian only in the joint walker–bond state. First escape has an exact killed-kernel
representation, and its size-resolved survival functions determine the ensemble waiting-time
