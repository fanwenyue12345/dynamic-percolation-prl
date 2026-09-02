# Discrete-time renewal-tempered static spectrum

## Projected frozen dynamics

Let \(P_0\) be the reversible one-step transition operator of a frozen connected cluster, and let the stationary velocity observable have mode expansion \(v=\sum_jv_j\). For the velocity correlation, its conserved \(\lambda=1\) component has zero weight. Writing the nonconserved spectral measure as \((\lambda_j,w_j)\),
\[
C_{\rm frozen}(n)=\langle v,P_0^nv\rangle_\pi=\sum_jw_j\lambda_j^n,
\qquad \omega_j=1-\lambda_j>0.
\]
This includes negative \(\lambda_j\), so the discrete bipartite parity contribution is retained rather than smoothed away.

## Renewal tempering in simulation time

T009 posits that, conditional on a projected mode, network renewal erases its frozen memory with rate
\[
\gamma_j(a,\tau)=a\tau^{-1}\omega_j^{-d_{\rm piv}/d_w}.
\]
The rate is converted to an exact one-step survival probability rather than treated as a continuous-time substitution:
\[
s_j=\Pr(\text{mode memory survives one simulation step})=e^{-\gamma_j}.
\]
Thus the one-step projected eigenvalue is \(q_j=\lambda_js_j\), and the frozen prediction is
\[
C_{\rm pred}(n)=\sum_jw_jq_j^n.
\]
Where \(C_{\rm frozen}(n)\ne0\), this can be written in the requested product form
\[
C_{\rm pred}(n)=C_{\rm frozen}(n)\Phi(n),\qquad
\Phi(n)=\frac{\sum_jw_j\lambda_j^ne^{-n\gamma_j}}
                 {\sum_jw_j\lambda_j^n}.
\]
The ratio is a derived lag-dependent quantity, not a separately fitted filter. Because positive and negative modes can cancel, the spectral sum is the primary definition at a lag where the denominator vanishes.

For the frozen two-dimensional critical inputs, T009 fixes \(d_{\rm piv}=3/4\) (red-bond dimension) and \(d_w=2.878\), hence \(d_{\rm piv}/d_w=0.260597637247\). This exponent is not fitted.

## Exact discrete Green--Kubo reconstruction

For any stationary correlation sequence \(C(n)\), the displacement over \(n\) simulation steps gives
\[
M(n)=nC(0)+2\sum_{k=1}^{n-1}(n-k)C(k),
\]
and the one-step MSD slope is
\[
K(n)=M(n+1)-M(n)=C(0)+2\sum_{k=1}^{n}C(k).
\]
The local discrete exponent is \(\alpha(n)=nK(n)/M(n)\), and the exact finite-time two-dimensional Green--Kubo estimator is \(D_F(n)=M(n)/(4n)\). For a finite stable mode list the infinite-time result is analytic:
\[
D_\infty=\frac14\sum_jw_j\frac{1+q_j}{1-q_j}.
\]
No additive long-time diffusion term is introduced; every contribution to \(M\), \(\alpha\), and \(D_\infty\) comes from the same tempered spectrum.

## Null comparison

The null preserves the frozen correlation but applies an indiscriminate survival factor, \(C_{\rm null}(n)=C_{\rm frozen}(n)e^{-an/\tau}\). It uses the same sole calibrated amplitude \(a\). Consequently, any holdout advantage of the primary model is attributable to the prescribed \(\omega^{-d_{\rm piv}/d_w}\) mode selectivity, not to a second fitted rate or an additive tail.
