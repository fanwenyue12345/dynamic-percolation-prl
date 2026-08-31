# Codex 任务：固定有限团簇谱理论与 MSD / Green–Kubo 的严格数值验证

## 0. 任务目标

本任务不是拟合已有动态 MSD，也不是继续做 KWW、Jaccard、escape 或 renewal 分析。

当前只验证理论链条中最基础的一块：

\[
\boxed{
\text{固定有限静态团簇}
\rightarrow
P_C
\rightarrow
\text{谱分解}
\rightarrow
m_C(t)
\rightarrow
C_C(\ell)
\rightarrow
\text{Green--Kubo 重建}
}
\]

要求把下面所有恒等式在**小型可精确求解团簇**和**随机有限渗流团簇**上验证到数值精度。

只有这一阶段全部通过，才允许进入动态晶格的记忆截断理论。

---

# 1. 模型必须严格保持一致

研究对象：二维正方格 bond-percolation 上的 degree-normalized random walk。

在一个固定、连通、有限、non-wrapping 团簇 \(C=(V_C,E_C)\) 上，

\[
(P_C)_{ij}=\frac{(A_C)_{ij}}{k_i},
\qquad
k_i=\sum_j(A_C)_{ij}.
\]

walker 从当前格点所有 open neighbours 中均匀选一个：

\[
P(i\to j)=\frac1{k_i}.
\]

本任务使用的 Laplacian 必须是 normalized Laplacian：

\[
L_C=I-D_C^{-1/2}A_CD_C^{-1/2}.
\]

### 禁止做的事情

- 不要把 walker 改成 lazy walk；
- 不要人为加 self-loop；
- 不要改成 blind-ant rule；
- 不要使用 combinatorial Laplacian；
- 不要用 KWW 拟合；
- 不要加入任何动态 bond renewal；
- 不要把 \(\nu=-1\) 模式删掉；
- 不要直接用 PBC 盒内坐标计算跨边界团簇的几何量。

---

# 2. 建议代码目录

```text
static_cluster_validation/
├── README.md
├── src/
│   ├── cluster_graph.py
│   ├── unwrap_cluster.py
│   ├── transition_matrix.py
│   ├── spectral_analysis.py
│   ├── exact_msd.py
│   ├── correlation.py
│   └── monte_carlo.py
├── tests/
│   ├── test_canonical_clusters.py
│   ├── test_unwrap.py
│   ├── test_random_clusters.py
│   └── test_green_kubo.py
├── scripts/
│   └── run_full_validation.py
└── outputs/
    ├── figures/
    ├── tables/
    └── validation_report.md
```

如果仓库已有 cluster / PBC / random-walk 函数，可以复用；但参考计算尽量独立，避免同一个 bug 同时出现在被验证代码和参考代码中。

---

# 3. PBC 团簇坐标展开

## 3.1 为什么必须 unwrap

例如盒长 \(M\) 下，

\[
(M-1,y)\leftrightarrow(0,y)
\]

是相邻格点，真实一步距离为 1。若直接使用盒内坐标，会错误得到 \(M-1\)。

所以对 non-wrapping cluster 必须建立一致的：

\[
\mathbf r_i^{\rm unwrap}\in\mathbb Z^2.
\]

## 3.2 BFS/DFS 算法

任选 root：

\[
\mathbf r_{\rm root}^{\rm unwrap}=(0,0).
\]

沿 open bond 遍历。盒内邻接方向对应：

- \(+x\)：\((1,0)\)
- \(-x\)：\((-1,0)\)
- \(+y\)：\((0,1)\)
- \(-y\)：\((0,-1)\)

即使发生 PBC crossing，也只能加一个 lattice unit。

如果同一节点经不同路径得到两个不一致的 unwrapped 坐标，且差值为

\[
\Delta\mathbf r=(n_xM,n_yM),
\qquad
(n_x,n_y)\neq(0,0),
\]

则该 cluster 为 wrapping cluster。

实现：

```python
unwrap_cluster(cluster, M)
```

返回至少：

```text
coords_unwrapped
is_wrapping
winding_info
```

本任务平台验证只接受：

```python
is_wrapping == False
```

wrapping cluster 必须单独标记并跳过，不能静默混入。

---

# 4. 构造转移矩阵和平稳分布

对 \(s=|V_C|\ge2\) 的有限连通团簇：

\[
A_C=A_C^T,
\]

\[
D_C=\operatorname{diag}(k_i),
\]

\[
P_C=D_C^{-1}A_C.
\]

平稳概率：

\[
\boxed{
\pi_i=\frac{k_i}{Z_C},
\qquad
Z_C=\sum_i k_i=2|E_C|.
}
\]

详细平衡：

\[
\boxed{
\pi_i(P_C)_{ij}
=
\pi_j(P_C)_{ji}.
}
\]

每个团簇输出：

```text
max_row_sum_error
max_detailed_balance_error
min_degree
max_degree
cluster_size
num_edges
```

默认要求：

\[
\max_i\left|\sum_jP_{ij}-1\right|<10^{-12},
\]

\[
\max_{ij}|\pi_iP_{ij}-\pi_jP_{ji}|<10^{-12}.
\]

### singleton

\(s=1\) 时 \(D^{-1}\) 不存在。

主验证直接跳过 singleton，并在报告中计数。不要将其伪装成普通连通谱问题后混入统计。

---

# 5. 对称化和谱分解

定义：

\[
S_C=D_C^{-1/2}A_CD_C^{-1/2}.
\]

它与 \(P_C\) 相似：

\[
S_C=D_C^{1/2}P_CD_C^{-1/2}.
\]

因此：

\[
P_C\phi_n=\nu_n\phi_n.
\]

normalized Laplacian：

\[
L_C=I-S_C,
\qquad
\lambda_n=1-\nu_n.
\]

要求使用对称矩阵 eigensolver：

```python
numpy.linalg.eigh
```

或：

```python
scipy.linalg.eigh
```

不要把一般非对称 eigensolver 作为主实现。

## 5.1 本征函数归一化

若：

\[
S_Cu_n=\nu_nu_n,
\qquad
u_n^Tu_m=\delta_{nm},
\]

则：

\[
\boxed{
\phi_n(i)=\frac{u_n(i)}{\sqrt{\pi_i}}
=\sqrt{\frac{Z_C}{k_i}}u_n(i).
}
\]

验证：

\[
\boxed{
\sum_i\pi_i\phi_n(i)\phi_m(i)=\delta_{nm}.
}
\]

## 5.2 必须保留负本征值

square-lattice finite cluster 是 bipartite graph，通常存在：

\[
\nu=-1.
\]

这不是数值错误。

要求：

\[
-1-\epsilon\le\nu_n\le1+\epsilon.
\]

并记录：

```text
nu_min
nu_second_largest
number_of_negative_modes
has_minus_one_mode
```

---

# 6. 几何量和谱权重

只使用 unwrapped coordinates。

degree-weighted centre：

\[
\boxed{
\bar{\mathbf r}_\pi=\sum_i\pi_i\mathbf r_i.
}
\]

中心化坐标：

\[
f_x(i)=x_i-\bar x_\pi,
\qquad
f_y(i)=y_i-\bar y_\pi.
\]

degree-weighted spatial variance：

\[
\boxed{
R_{\pi,C}^{2}
=
\sum_i
\pi_i
|\mathbf r_i-\bar{\mathbf r}_\pi|^2.
}
\]

对每一个非平凡模式 \(n\ge1\)：

\[
a_{xn}=\sum_i\pi_i f_x(i)\phi_n(i),
\]

\[
a_{yn}=\sum_i\pi_i f_y(i)\phi_n(i),
\]

定义：

\[
\boxed{
B_n=a_{xn}^{2}+a_{yn}^{2}\ge0.
}
\]

核心 Parseval 检验：

\[
\boxed{
\sum_{n\ge1}B_n=R_{\pi,C}^{2}.
}
\]

默认误差：

\[
\left|
\sum_{n\ge1}B_n-R_{\pi,C}^{2}
\right|<10^{-10}.
\]

如果出现明显负 \(B_n\)，必须报告。浮点级负数可以在报告后 clip，但不能先悄悄处理。

---

# 7. 直接矩阵法计算 stationary-origin MSD

取：

\[
X_0\sim\pi.
\]

定义：

\[
\boxed{
m_C^{\rm direct}(t)
=
\sum_{i,j}
\pi_i(P_C^t)_{ij}
|\mathbf r_j-\mathbf r_i|^2.
}
\]

至少计算：

```text
t = 0,1,2,...,50
```

或：

```text
0,...,100
```

小团簇用 exact matrix multiplication。

Monte Carlo 不能替代这里的 exact reference。

---

# 8. 谱公式计算 MSD

理论预测：

\[
\boxed{
m_C^{\rm spec}(t)
=
2\sum_{n=1}^{s-1}
B_n
\left[
1-\nu_n^t
\right].
}
\]

这是离散时间精确公式。

主验证中不要用：

\[
\nu_n^t\simeq e^{-\lambda_nt}.
\]

指数形式只属于之后的 slow-mode approximation。

最重要验收：

\[
\boxed{
m_C^{\rm direct}(t)=m_C^{\rm spec}(t).
}
\]

要求例如：

```text
max_abs_error < 1e-10
max_rel_error < 1e-9
```

接近 0 时以 absolute tolerance 为准。

保存：

```text
cluster_id
size
max_abs_msd_error
max_rel_msd_error
```

---

# 9. bipartite parity oscillation

不要错误要求单个固定团簇 raw MSD：

\[
m_C(t)\to\text{constant}
\]

逐点收敛。

若有：

\[
\nu=-1,
\]

会出现 even/odd oscillation。

定义：

\[
\boxed{
\bar m_C(t)
=
\frac12[m_C(t)+m_C(t+1)].
}
\]

谱表达式：

\[
\boxed{
\bar m_C(t)
=
2\sum_{n\ge1}
B_n
\left[
1-\frac{1+\nu_n}{2}\nu_n^t
\right].
}
\]

此时 \(\nu=-1\) 模式被消除。

理论平台：

\[
\boxed{
\bar m_C(\infty)=2R_{\pi,C}^{2}.
}
\]

验证：

1. direct MSD 算 \(\bar m_C(t)\)
2. spectral formula 独立计算
3. 二者机器精度一致
4. 长时趋向 \(2R_{\pi,C}^{2}\)

不要固定写死 `t=1000`。如果慢模式极接近 1，应根据：

\[
\rho=
\max_{\nu_n\neq1,-1}|\nu_n|
\]

自适应选择时间，或直接验证解析极限。

---

# 10. 步长相关函数

定义一步位移：

\[
\mathbf v_t
=
\mathbf r(X_{t+1})-\mathbf r(X_t).
\]

stationary correlation：

\[
C_C(\ell)
=
\langle
\mathbf v_0\cdot\mathbf v_\ell
\rangle_\pi.
\]

## 10.1 从 MSD 二阶差分

对 \(\ell\ge1\)：

\[
\boxed{
C_C^{\rm MSD}(\ell)
=
\frac12[
m_C(\ell+1)
-2m_C(\ell)
+m_C(\ell-1)
].
}
\]

零时刻：

\[
\boxed{
C_C(0)=m_C(1).
}
\]

对于 \(s\ge2\) 的连通固定团簇，每一步沿单位开边移动，因此：

\[
\boxed{
C_C(0)=1.
}
\]

## 10.2 谱公式

独立计算：

\[
\boxed{
C_C^{\rm spec}(\ell)
=
-\sum_{n\ge1}
B_n(1-\nu_n)^2\nu_n^{\ell-1},
\qquad \ell\ge1.
}
\]

以及：

\[
\boxed{
C_C(0)
=
2\sum_{n\ge1}
B_n(1-\nu_n).
}
\]

必须验证：

\[
C_C^{\rm MSD}(\ell)=C_C^{\rm spec}(\ell),
\]

以及：

\[
\boxed{
2\sum_{n\ge1}B_n(1-\nu_n)=1.
}
\]

推荐 tolerance：

```text
1e-10
```

---

# 11. Green–Kubo 精确重建 MSD

离散 Green–Kubo：

\[
\boxed{
m_C(n)
=
nC_C(0)
+
2\sum_{\ell=1}^{n-1}
(n-\ell)C_C(\ell).
}
\]

用已经得到的 \(C_C(\ell)\) 独立计算：

```python
m_gk[n]
```

然后比较：

```text
m_direct[n]
m_spec[n]
m_gk[n]
```

必须三者重合：

\[
\boxed{
m_{\rm direct}
=
m_{\rm spec}
=
m_{\rm GK}.
}
\]

这是本阶段最重要的验收之一。

---

# 12. 静态局域化的 Abel 求和检验

普通形式：

\[
C(0)+2\sum_{\ell=1}^{\infty}C(\ell)=0
\]

在 bipartite chain 中可能因为 \(\nu=-1\) 而普通交替不收敛。

必须使用 Abel regularization：

\[
\boxed{
S(z)
=
C(0)
+
2\sum_{\ell=1}^{\infty}
z^\ell C(\ell),
\qquad 0<z<1.
}
\]

谱闭式：

\[
\boxed{
S(z)
=
C(0)
-
2\sum_{n\ge1}
B_n
(1-\nu_n)^2
\frac{z}{1-z\nu_n}.
}
\]

理论：

\[
\boxed{
\lim_{z\uparrow1}S(z)=0.
}
\]

数值可用：

```python
z_values = [0.9, 0.95, 0.98, 0.99, 0.995, 0.999]
```

画：

\[
S(z)\quad\text{vs}\quad 1-z.
\]

应趋向 0。

同时报告：

\[
\boxed{
\sum_{\ell\ge1}^{\rm Abel}C_C(\ell)
=
-\frac12,
}
\]

因为 \(C_C(0)=1\)。

禁止直接用很大的 finite ordinary sum，然后把 parity oscillation 当成理论失败。

---

# 13. 验证“MSD 斜率 = 尚未抵消的相关”

精确离散关系：

\[
\boxed{
m_C(n+1)-m_C(n)
=
C_C(0)
+
2\sum_{\ell=1}^{n}C_C(\ell).
}
\]

谱形式：

\[
\boxed{
m_C(n+1)-m_C(n)
=
2\sum_n
B_n(1-\nu_n)\nu_n^n.
}
\]

比较三种计算：

1. `m[n+1] - m[n]`
2. cumulative correlation
3. spectral slope

三者必须重合。

这张图以后可以直接用于解释：

\[
\text{静态局域化}
=
\text{回返相关逐渐抵消净位移增长}.
\]

---

# 14. canonical cluster 单元测试

至少人工构造以下团簇。

## Case A：2-site dimer

```text
o--o
```

精确：

\[
P=
\begin{pmatrix}
0&1\\
1&0
\end{pmatrix},
\]

\[
\pi=(1/2,1/2),
\]

\[
\nu=\{1,-1\}.
\]

若坐标 \(0,1\)：

\[
m(t)
=
\begin{cases}
0,&t\ {\rm even},\\
1,&t\ {\rm odd}.
\end{cases}
\]

而：

\[
\bar m(t)=1/2.
\]

并且：

\[
R_\pi^2=1/4,
\qquad
2R_\pi^2=1/2.
\]

必须通过。这个测试专门防止错误删除 \(-1\) 模式。

## Case B：3-site line

```text
o--o--o
```

检查：

- 非均匀 degree stationary distribution
- \(\pi=(1/4,1/2,1/4)\)
- parity
- spectral weights
- direct MSD

## Case C：4-site square cycle

```text
o--o
|  |
o--o
```

检查：

- degeneracy
- symmetric eigensolver
- \(\nu=-1\)
- 多重简并模式

不要假定所有本征值都非简并。

## Case D：T-shaped cluster

```text
  o
  |
o-o-o
```

检查：

- degree-weighted centre
- uniform centre 与 degree-weighted centre 的差别
- \(R_g^2\neq R_\pi^2\)
- 不规则谱权重

## Case E：PBC crossing but non-wrapping

人工构造跨 \(x=0/M-1\) 边界，但无 nonzero winding 的有限团簇。

必须确认：

- raw coordinates 的几何量错误；
- unwrap 后所有 bond edge length = 1；
- exact MSD 与 spectrum 正确。

## Case F：deliberately wrapping cluster

构造绕 PBC 一圈的 open path。

必须返回：

```text
is_wrapping == True
```

并从 finite-cluster plateau validation 中排除。

---

# 15. 随机渗流团簇批量测试

PBC square bond percolation。

第一版建议：

```text
M = 16, 24, 32
p = 0.30, 0.38, 0.44
```

每个参数生成若干 independent configurations。

提取：

```text
2 <= s <= 200
```

的 finite non-wrapping clusters。

目标至少：

```text
100 个随机团簇
```

如果开销允许，做到 500–1000。

每个团簇执行：

1. row stochastic
2. detailed balance
3. \(S=S^T\)
4. eigenvalue range
5. \(\pi\)-orthonormality
6. Parseval
7. direct MSD = spectral MSD
8. MSD second difference correlation = spectral correlation
9. \(C(0)=1\)
10. Green–Kubo reconstruction
11. adjacent-time averaged plateau
12. Abel-regularized zero-diffusion sum rule

输出：

```text
outputs/tables/random_cluster_validation.csv
```

列至少包括：

```text
cluster_id
M
p
size
num_edges
Rpi2
nu_min
nu_slow
has_minus_one
row_error
db_error
orth_error
parseval_error
msd_error
corr_error
gk_error
c0_error
abel_residual_z0999
PASS
```

---

# 16. Monte Carlo 只作为第三种独立验证

exact matrix / spectral 全部通过后再做 Monte Carlo。

对 canonical clusters 和 5–10 个随机 cluster：

1. stationary start：
   \[
   X_0\sim\pi
   \]
2. 大量独立 trajectories
3. 测量：
   \[
   m_{\rm MC}(t)
   \]
4. 与 exact result 比较

输出：

```text
MC_mean
MC_SE
exact_value
z_score
```

验收可用：

```text
|MC_mean - exact| <= 4 * MC_SE
```

大多数点应明显好于这个标准。

---

# 17. uniform-in-cluster 初始协议：第二阶段

完成 stationary theory 后，再验证更接近生产模拟初始化的：

\[
\rho_i=\frac1s.
\]

直接：

\[
\boxed{
m_{\rho,C}(t)
=
\sum_{i,j}
\rho_i(P^t)_{ij}
|\mathbf r_j-\mathbf r_i|^2.
}
\]

uniform geometric centre：

\[
\mathbf r_{\rm cm}
=
\frac1s\sum_i\mathbf r_i,
\]

\[
R_g^2
=
\frac1s
\sum_i|\mathbf r_i-\mathbf r_{\rm cm}|^2.
\]

degree-weighted：

\[
\bar{\mathbf r}_\pi,
\qquad
R_\pi^2.
\]

使用 Cesàro / adjacent-time averaging 理解 bipartite long-time endpoint。

验证：

\[
\boxed{
\xi_{u\to\pi,C}^{2}
=
R_g^2
+
R_\pi^2
+
|\mathbf r_{\rm cm}-\bar{\mathbf r}_\pi|^2.
}
\]

不要与 stationary-origin：

\[
2R_\pi^2
\]

混淆。

---

# 18. 必须生成的 figures

## Fig. V1 — canonical parity check

2-site dimer：

- direct MSD
- spectral MSD
- adjacent-time averaged MSD
- \(2R_\pi^2\)

明确显示 raw MSD parity oscillation。

## Fig. V2 — representative irregular cluster

左图：

```text
m_direct(t)
m_spec(t)
m_GK(t)
```

右图：

```text
absolute residual
```

## Fig. V3 — step correlation

代表随机 cluster：

- MSD second difference
- spectral formula

## Fig. V4 — correlation cancellation

画：

\[
C(0)+2\sum_{\ell=1}^{n}C(\ell)
\]

以及：

\[
m(n+1)-m(n).
\]

## Fig. V5 — Abel test

若干代表 cluster：

\[
S(z)
\]

vs

\[
1-z.
\]

显示趋向 0。

## Fig. V6 — batch validation errors

100+ random clusters：

```text
max MSD spectral error vs cluster size
max GK reconstruction error vs cluster size
```

---

# 19. 自动生成 validation_report.md

最终必须生成：

```text
outputs/validation_report.md
```

内容至少包括：

## A. Environment

```text
Python version
numpy version
scipy version
git commit
random seed
```

## B. Canonical tests

```text
case | size | expected property | result | PASS/FAIL
```

## C. Random-cluster tests

```text
number generated
number singleton skipped
number wrapping skipped
number finite clusters tested
number passed
number failed
```

## D. Maximum errors

```text
max row-sum error
max detailed-balance error
max pi-orthogonality error
max Parseval error
max direct-vs-spectrum MSD error
max correlation error
max Green-Kubo reconstruction error
max C0 sum-rule error
```

## E. Failure handling

任何测试失败：

- 列出 cluster id
- 保存 adjacency
- 保存 coordinates
- 保存 eigenvalues
- 保存对应 residual
- 不得隐藏

---

# 20. PASS / FAIL 总验收

只有以下全部通过，Phase 1 才算结束。

\[
P\mathbf1=\mathbf1
\]

PASS。

\[
\pi_iP_{ij}=\pi_jP_{ji}
\]

PASS。

\[
\sum_{n\ge1}B_n=R_\pi^2
\]

PASS。

\[
m_{\rm direct}(t)=m_{\rm spec}(t)
\]

PASS。

\[
C_{\rm MSD}(\ell)=C_{\rm spec}(\ell)
\]

PASS。

\[
2\sum_nB_n(1-\nu_n)=1
\]

PASS。

\[
m_{\rm direct}(n)=m_{\rm GK}(n)
\]

PASS。

\[
\bar m(\infty)=2R_\pi^2
\]

PASS。

\[
\lim_{z\uparrow1}
\left[
C(0)+2\sum_{\ell\ge1}z^\ell C(\ell)
\right]=0
\]

PASS。

---

# 21. 当前阶段不要做

暂时全部禁止进入：

```text
dynamic lattice
tau_bond dependence
Jaccard
Q_Lag
Q_topo
tau_ren
escape
renewal equation
KWW fitting
D_infinity
critical collapse
PRL figure polishing
```

原因：先把

\[
\text{谱}
\rightarrow
\text{MSD}
\rightarrow
\text{负回返相关}
\]

这条数学链完全钉死。

---

# 22. Phase 1 结束时必须回答五个问题

`validation_report.md` 最后必须回答：

### Q1

是否数值证明：

\[
m_C(t)
=
2\sum_{n\ge1}B_n(1-\nu_n^t)
\]

是固定有限团簇 stationary-origin MSD 的精确公式？

### Q2

是否证明：

\[
C_C(\ell)
=
-\sum_{n\ge1}
B_n(1-\nu_n)^2\nu_n^{\ell-1}
\]

精确重建步长相关？

### Q3

是否证明：

\[
m_C(n)
=
nC(0)
+
2\sum_{\ell=1}^{n-1}(n-\ell)C(\ell)
\]

精确重建 MSD？

### Q4

是否确认 square-lattice cluster 的 \(\nu=-1\) 会造成 parity oscillation，因此 raw MSD 不一定逐点趋于平台，需要 adjacent-time / Cesàro / Abel 处理？

### Q5

是否确认静态局域化可写成：

\[
\boxed{
C(0)+2\sum_{\ell\ge1}^{\rm Abel}C(\ell)=0
}
\]

即长期回返相关完全抵消瞬时一步运动带来的扩散斜率？

只有五个问题全部回答 YES，才进入动态理论。

---

# 23. 下一阶段接口预留

请保留：

```python
compute_static_modes(cluster)
compute_mode_weights(cluster)
compute_static_msd_spectrum(cluster, times)
compute_step_correlation_spectrum(cluster, lags)
reconstruct_msd_from_correlation(C, times)
```

后续动态理论将测试：

\[
C_{\rm dyn}(\ell)
\stackrel{?}{\simeq}
Q_{\rm tr}(\ell)C_{\rm fr}(\ell).
\]

因此要方便输出：

```text
nu_n
lambda_n
B_n
C_static(lag)
MSD_static(t)
```

---

# 24. Codex 执行原则

1. 先写 tests，再扩展功能。
2. canonical clusters 全部通过后才运行 random clusters。
3. random clusters 全部通过后才做 Monte Carlo。
4. 不要通过放宽 tolerance 掩盖错误。
5. 不要为了让理论成立而改变 walker rule。
6. 如果发现公式与 exact computation 不一致，保留反例并报告，不要擅自修改数据。
7. 所有随机结果固定 seed。
8. 所有 figures / CSV / report 由一个总脚本自动生成：

```bash
python scripts/run_full_validation.py
```

最终输出必须是：

```text
ALL EXACT VALIDATION TESTS PASSED
```

或者明确列出 FAIL 项。

---

# 最终任务定义

这一阶段要把：

\[
\boxed{
P_C
\rightarrow
\{\nu_n,\phi_n\}
\rightarrow
B_n
\rightarrow
m_C(t)
\rightarrow
C_C(\ell)
\rightarrow
\text{Green--Kubo}
\rightarrow
\text{static localization}
}
\]

变成逐项可复现、可自动验收的数值事实。

如果这里存在任何错误，先修正理论或实现，不进入动态记忆理论。
