# 动态渗流输运：冲击 PRL 的理论与数值研究路线图

**工作文件类型：** Codex 执行用研究 TODO / 理论推导提纲 / 验收标准  
**适用项目：** 第二篇文章 *From Static Cluster Geometry to Dynamic Escape in Renewing Percolation Networks*  
**版本：** 2026-09-07（保留 2026-08-31 历史路线）
**状态：** 历史路线与当前研究边界并存。本文列出的“发现”均先作为待检验假设，只有通过数值、误差分析和模型对照后才能写成论文结论。

## 当前授权边界（2026-09-07；优先于下文的历史性广泛 TODO）

- 新的生产研究限定为 \(0.30\leq p\leq0.50\)。本阶段不得在
  \(p>0.50\) 新开生产任务，也不得进行穷举参数扫描；区间外已有参考结果
  必须保留。小型解析 benchmark 与单元测试不受此生产范围限制。
- 当前目标是：在有明确物理前提、适用域与失效边界的子区域内，建立
  `network renewal → structural-memory change → signed return-correlation
  change → dynamic MSD` 的独立预测。它不要求同一公式同时覆盖所有
  \(p\)、\(\tau_{\rm bond}\)、系统大小与时间尺度。
- 不得只挑选成功点；但一个在其预先说明的物理子域内有效的结果，不能仅因在
  子域外失效而被否定。若方法或子域由已检查数据选择，后续确认必须使用未参与
  选择的新数据。
- \(p=0.50\) 仅保留为未来临界端点测试；若研究有限 PBC 临界体系，必须分别
  报告 non-wrapping clusters、wrapping clusters 与 full ensemble，不能把有限
  团簇 plateau 公式强加到不适用的 ensemble。
- \(Q_{\rm tr}\) 是候选描述工具，不是必须靠附加参数、振幅或截距“救活”的公式。
  大范围参数覆盖、普适标度、规则变体、完整 \(D_\infty\) 证明等，下文历史 TODO
  中出现时均为条件性的 strengthening / future objectives，而非当前同时必需条件。

当前唯一的后续研究提案见 `BOUNDED_NEXT_STUDY_PROPOSAL.md`：在独立的
\(p=0.45\) packet 中检验一个“回返窗口内是否已有 changed-mask event”的
history bit 是否预测 signed return budget residual，并与同一 run/mask 内的
time-shuffled history control 比较。该提案只是预注册草案；尚未授权采集、模拟或
物理模型选择。

---

## 0. 总目标与 PRL 判据

当前文章已经有：

1. 精确的联合 walker–bond 主方程；
2. 静态有限团簇的几何尺度与谱尺度；
3. 动态 MSD、有效指数与长时扩散；
4. walker-centred cluster、Jaccard、renewal time 和 escape time 的定义；
5. 一个经验性的“受限探索项 + 线性扩散项”MSD 表达式。

当前缺少的关键不是再增加一种拟合函数，而是得到一个能够被独立验证的定量机制：

> **动态网络恢复扩散，并不是从初始时刻额外加入一条独立的线性扩散通道，而是网络更新逐步抹去了静态团簇中导致局域化的长期回返记忆。**

面向 PRL，最低目标应当是：

$$
\boxed{
\text{静态输运相关或静态谱}
+
\text{独立测得的结构记忆}
\Longrightarrow
\text{完整动态 MSD、}\alpha_{\rm eff}(t)\text{ 和 }D_\infty
}
$$

这里的“独立”非常重要：结构记忆函数不能由动态 MSD 反演后再用于重建同一条 MSD。

### PRL Go / No-Go 总判据

下列项目保留为较强 PRL 主线的长期检验清单，而非当前同时必须满足的门槛：

- [ ] 不使用自由的长时线性项，也能预测整条动态 MSD；
- [ ] 预测的 $D_{\rm pred}$ 与直接长时斜率 $D_\infty$ 在误差内一致；
- [ ] 同一个理论适用于多个 $p$、$\tau_{\rm bond}$ 和 $M$；
- [ ] 得到统一的记忆 collapse 或新的临界标度；
- [ ] 至少对一种更新规则或 walker 规则的变体仍然成立；
- [ ] 明确超越已有的 dynamical percolation crossover / red-bond 标度工作，而不是重复“更新恢复扩散”。

若只完成团簇事件、Jaccard、逃逸效率和 $D_{\rm esc}\simeq D_\infty$，但没有完整输运预测，文章仍应按当时证据重新评估；这不是在当前阶段自动降低 PRL 目标的决定。

---

# 第一部分：理论主线

## 1. 精确的键更新核

### 1.1 当前微观规则

二维 PBC 方格有

$$
N_b=2M^2
$$

条无向键。每个 walker step 开始时，更新尝试数满足

$$
K_t\sim \mathrm{Poisson}\!\left(\frac{N_b}{\tau_{\rm bond}}\right).
$$

每次尝试均匀选择一条键，并将它按 Bernoulli$(p)$ 完全重画。

### 1.2 用 Poisson splitting 化简

每一条指定键在一个 walker step 内被选中的次数相互独立，并满足

$$
N_e\sim\mathrm{Poisson}\!\left(\frac{1}{\tau_{\rm bond}}\right).
$$

定义

$$
q\equiv P(N_e=0)=e^{-1/\tau_{\rm bond}},
$$

以及单键平衡分布

$$
\mu_p(b)=p^b(1-p)^{1-b},\qquad b\in\{0,1\}.
$$

单键一步更新核为

$$
\boxed{
r_\tau(b|b')
=q\,\delta_{b,b'}+(1-q)\mu_p(b)
}
$$

整个键配置的精确更新核为

$$
\boxed{
R_\tau(\mathbf b|\mathbf b')
=
\prod_{e\in E}
\left[
q\,\delta_{b_e,b'_e}+(1-q)\mu_p(b_e)
\right].
}
$$

### 1.3 键更新算符的精确本征结构

定义中心化单键变量

$$
\chi_e(\mathbf b)=\frac{b_e-p}{\sqrt{p(1-p)}}
$$

及多键基函数

$$
\Phi_S(\mathbf b)=\prod_{e\in S}\chi_e(\mathbf b).
$$

则

$$
R_\tau\Phi_S=q^{|S|}\Phi_S.
$$

因此：

$$
\langle \delta b_e(t)\delta b_e(0)\rangle
=p(1-p)e^{-t/\tau_{\rm bond}},
$$

而 $m$ 键关联模式以 $e^{-mt/\tau_{\rm bond}}$ 衰减。

### Codex 任务 1

- [ ] 在理论笔记中完整推导 Poisson splitting；
- [ ] 写出单键核与全网络乘积核；
- [ ] 数值验证单键相关函数；
- [ ] 验证更新后等时刻键分布始终为独立 Bernoulli$(p)$；
- [ ] 比较“更新尝试数”“实际 flip 数”和“输运相关变化数”。

### 验收标准

- 对任意 $p$、$\tau_{\rm bond}$，模拟的
  $C_b(t)/[p(1-p)]$ 与 $e^{-t/\tau_{\rm bond}}$ 在统计误差内一致；
- 每条键的稳态开键概率为 $p$；
- 不把 $\tau_{\rm bond}$ 直接解释为团簇更新时间或逃逸时间。

---

## 2. 联合主方程：保留，但不把高维投影作为主解法

联合状态为

$$
(X_t,\mathbf b_t).
$$

一步联合转移算符定义为

$$
\mathcal T_{(j,\mathbf b),(i,\mathbf b')}
=
W_{ji}[\mathbf b]R_\tau(\mathbf b|\mathbf b').
$$

联合主方程为

$$
\Pi_{t+1}=\mathcal T\Pi_t,
$$

形式精确解为

$$
\boxed{
\Pi_t=\mathcal T^t\Pi_0
}
$$

以及生成函数

$$
\boxed{
\widehat\Pi(z)=(I-z\mathcal T)^{-1}\Pi_0.
}
$$

这说明问题在数学上是一个精确的联合谱问题。但状态空间大小为

$$
M^2 2^{2M^2},
$$

直接构造 $\mathcal T$ 不现实。

### 决策

- 主方程作为微观严格起点；
- 投影方程只用于说明“消去环境后产生记忆”；
- 不把一个无法计算的抽象 memory kernel 当作文章核心结果；
- 主理论转向 **environment seen from the walker + Green–Kubo + 静态回返记忆截断**。

---

## 3. Environment seen from the walker

定义相对于 walker 平移后的环境

$$
\eta_t=\theta_{X_t}\mathbf b_t.
$$

必须明确 $\eta_t$ 采用 pre-renewal 还是 post-renewal 配置，并与程序的一步顺序保持一致。建议采用：

$$
\eta_t=\theta_{X_t}\mathbf b_t^{-},
$$

随后先更新到 $\mathbf b_t^{+}$，再移动到 $X_{t+1}$。

虽然单独的 $X_t$ 一般不是 Markov 过程，但 $\eta_t$ 是 Markov 过程，而总位移是它的加性泛函：

$$
X_n-X_0=\sum_{t=0}^{n-1}\mathbf v_t,
\qquad
\mathbf v_t=X_{t+1}-X_t.
$$

定义带波矢的 tilted operator：

$$
(\mathcal K_{\mathbf k}f)(\eta)
=
\sum_{\eta^+}R_\tau(\eta^+|\eta)
\sum_{\mathbf z}w_{\mathbf z}(\eta^+)
 e^{i\mathbf k\cdot\mathbf z}
 f(\theta_{\mathbf z}\eta^+).
$$

若其主本征值为 $\Lambda(\mathbf k)$，则长时扩散系数形式上满足

$$
\boxed{
D_\infty
=-\frac{1}{2d}
\nabla_{\mathbf k}^2\ln\Lambda(\mathbf k)
\bigg|_{\mathbf k=0},
\qquad d=2.
}
$$

### 重要说明

有限 $\tau_{\rm bond}$ 下，walker 所见环境的稳态分布一般不等于简单的 product Bernoulli 分布，因为 degree-normalized hopping 会造成 walker–environment 偏置。理论与数值相关函数必须在实际稳态下测量，而不是默认环境与位置独立。

### Codex 任务 2

- [ ] 写出与程序更新顺序完全一致的 $\eta_t$ 转移算符；
- [ ] 在很小的格子（例如 $M=2,3$）枚举全状态并构造 $\mathcal K_{\mathbf k}$；
- [ ] 通过主本征值计算小系统精确 $D_\infty$；
- [ ] 与直接 Monte Carlo 和 Green–Kubo 结果比较；
- [ ] 将小系统 exact enumeration 作为整个理论链条的单元测试，而不是用于大系统生产计算。

---

## 4. 精确 Green–Kubo 关系：新的核心计算对象

### 4.1 非平稳轨迹的恒等式

对于任意初始条件，定义

$$
\mathbf v_t=X_{t+1}-X_t.
$$

则

$$
\boxed{
M(n)
=\left\langle |X_n-X_0|^2\right\rangle
=
\sum_{t=0}^{n-1}\langle |\mathbf v_t|^2\rangle
+
2\sum_{0\le s<t\le n-1}
\langle\mathbf v_s\cdot\mathbf v_t\rangle.
}
$$

这个公式可直接用于检查 $t_0=0$ 数据，不要求平稳性。

### 4.2 平稳 Green–Kubo 公式

完成 burn-in 后，定义

$$
C(m)=\langle \mathbf v_0\cdot\mathbf v_m\rangle_{\rm st}.
$$

平稳条件下

$$
\boxed{
M_{\rm st}(n)
=nC(0)+2\sum_{m=1}^{n-1}(n-m)C(m).
}
$$

长时扩散系数为

$$
\boxed{
4D_\infty
=C(0)+2\sum_{m=1}^{\infty}C(m).
}
$$

还可以从平稳 MSD 的二阶差分反推出

$$
\boxed{
C(m)=\frac12
\left[M_{\rm st}(m+1)-2M_{\rm st}(m)+M_{\rm st}(m-1)\right],
\quad m\ge1.
}
$$

并有

$$
C(0)=M_{\rm st}(1).
$$

### 核心物理解释

静态有限团簇中的 walker 每一步仍可移动，因此 $C(0)>0$。但长时间不能扩散，必须满足

$$
\boxed{
C_{\rm fr}(0)+2\sum_{m=1}^{\infty}C_{\rm fr}(m)=0.
}
$$

也就是说：

> 静态局域化不是因为 walker 后来完全停止，而是因为正的瞬时步长方差被后续的负回返相关精确抵消。

动态更新若抹去一部分长期负相关，Green–Kubo 积分便不再为零，从而出现 $D_\infty>0$。

### Codex 任务 3

实现：

```text
analysis/velocity_correlation.py
analysis/green_kubo.py
analysis/stationary_msd.py
```

具体任务：

- [ ] 从 unwrapped trajectory 生成 $v_x(t),v_y(t)$；
- [ ] 计算非平稳两时协方差并重建 $t_0=0$ MSD；
- [ ] 选择 burn-in 后的多个 time origins 计算平稳 $C(m)$；
- [ ] 用 FFT 实现长序列相关函数；
- [ ] 用 Green–Kubo 累积和重建 $M_{\rm st}(n)$；
- [ ] 计算 running diffusion coefficient
  $$
  D_{\rm GK}(n)=\frac14\left[C(0)+2\sum_{m=1}^{n}C(m)\right];
  $$
- [ ] 比较 $D_{\rm GK}(n)$ 与 MSD 长时斜率；
- [ ] 单独输出 $C_x(m)$、$C_y(m)$ 和径向点积相关，检查各向同性。

### 验收标准

- Green–Kubo 重建的平稳 MSD 与直接多起点 MSD 在误差内重合；
- 静态有限非 wrapping 团簇的 running $D_{\rm GK}$ 收敛到 0；
- 动态 PBC 的 running $D_{\rm GK}$ 收敛到直接测得的 $D_\infty$；
- 所有二维径向扩散系数统一使用
  $$
  \langle\Delta r^2\rangle\simeq4D_\infty t,
  $$
  不再混用 $2D_\infty t$。

---

## 5. 从静态团簇谱精确得到负回返相关

当前静态单团簇 MSD 可写为

$$
M_C(n)=2\sum_{a\ge1}A_a(C)\left(1-\nu_a^n\right),
$$

其中 $\nu_a$ 是 degree-normalized transition matrix 的非平凡本征值。

对每一个模式，定义

$$
M_a(n)=2A_a(1-\nu_a^n).
$$

由二阶差分得到精确的离散时间速度相关：

$$
\boxed{
C_a(0)=2A_a(1-\nu_a),
}
$$

以及

$$
\boxed{
C_a(m)
=-A_a(1-\nu_a)^2\nu_a^{m-1},
\qquad m\ge1.
}
$$

对于 $0<\nu_a<1$ 的慢模式，$m\ge1$ 的相关为负，正是平台形成所需的回返记忆。

### 必须处理的问题

1. 二分图可能出现负本征值，导致奇偶振荡；
2. 孤立点、二节点链和很小团簇应单独验证；
3. 初始均匀站点分布与 degree-weighted stationary distribution 对应不同的模式权重 $A_a$；
4. $p=p_c$ 下 wrapping cluster 不应强行使用有限平台公式；
5. 静态 ensemble average 必须区分：
   - finite non-wrapping clusters；
   - wrapping clusters；
   - 全部初始站点混合。

### Codex 任务 4

实现：

```text
analysis/frozen_spectrum.py
analysis/spectral_velocity_correlation.py
```

- [ ] 对每个有限团簇构建 $P_C=D_C^{-1}A_C$ 与对称代表；
- [ ] 计算 $\nu_a$、$A_a$；
- [ ] 由谱直接生成 $M_C(n)$ 与 $C_C(m)$；
- [ ] 与该团簇上的直接随机游走比较；
- [ ] 对 ensemble 做与实际初始化协议一致的加权；
- [ ] 验证静态局域化 sum rule；
- [ ] 输出不同模式对负相关尾和平台的贡献。

### 预期图

- 左：静态 $C_{\rm fr}(m)$ 的负尾；
- 中：Green–Kubo 累积从正值逐渐下降到 0；
- 右：低频模式对累积抵消的贡献。

这张图可能成为 PRL 的第一张核心机制图。

---

## 6. 核心假设：动态更新是对静态回返记忆的滤波

### 6.1 标量记忆模型

提出待检验关系

$$
\boxed{
C_{\rm dyn}(m)
\simeq
Q_{\rm tr}(m)C_{\rm fr}(m),
\qquad m\ge1.
}
$$

其中 $Q_{\rm tr}(m)$ 是输运记忆保留函数，必须由结构或环境变量独立测量。

$C_{\rm dyn}(0)$ 应从动态轨迹直接测量，不应未经验证地设为静态值，因为 walker 所见环境可能有偏置。

于是得到无自由线性尾的完整预测：

$$
\boxed{
M_{\rm pred}(n)
=nC_{\rm dyn}(0)
+2\sum_{m=1}^{n-1}(n-m)
Q_{\rm tr}(m)C_{\rm fr}(m).
}
$$

并且

$$
\boxed{
D_{\rm pred}
=\frac14
\left[
C_{\rm dyn}(0)
+2\sum_{m=1}^{\infty}
Q_{\rm tr}(m)C_{\rm fr}(m)
\right].
}
$$

这个表达式中没有从 $t=0$ 开始人为加入的独立线性项。长时扩散是由于负回返相关没有完全建立而自然产生的。

### 6.2 不能做循环验证

禁止使用以下流程：

```text
动态 MSD → 二阶差分得到 C_dyn → C_dyn/C_fr 定义 Q_tr
→ 再用同一个 Q_tr 重建动态 MSD → 宣称理论成功
```

这个流程只能作为诊断，不能作为独立预测。

正确流程应为：

```text
静态轨迹/静态谱 → C_fr
动态结构数据 → Q_struct
独立测量 → C_dyn(0)
三者预测 M_pred、alpha_pred、D_pred
最后与动态轨迹比较
```

### Codex 任务 5

实现：

```text
analysis/memory_filter_prediction.py
analysis/model_comparison.py
```

- [ ] 接受 $C_{\rm fr}$、候选 $Q_{\rm struct}$ 和 $C_{\rm dyn}(0)$；
- [ ] 输出 $M_{\rm pred}$、$\alpha_{\rm pred}$、$D_{\rm pred}$；
- [ ] 与旧 KWW + linear 拟合比较，但主要比较 predictive error 而非只比较 $R^2$；
- [ ] 使用未参与参数确定的 $p$、$\tau$ 做 out-of-sample 测试；
- [ ] 输出绝对误差、相对误差、log-space error 和 $D$ 的置信区间。

---

## 7. 指数记忆下的可解离散模式公式

若某个静态模式的输运记忆保留概率近似为

$$
Q_a(m)=r_a^m,
\qquad 0\le r_a\le1,
$$

则

$$
C_a^{\rm dyn}(m)
=-A_a(1-\nu_a)^2r_a(\nu_ar_a)^{m-1},
\qquad m\ge1.
$$

若一步方差保留为

$$
C_a^{\rm dyn}(0)=2A_a(1-\nu_a),
$$

则离散时间 MSD 可精确求和为

$$
\boxed{
M_a(n)
=
\kappa_a n
+
\frac{2A_a(1-\nu_a)^2r_a}{(1-\nu_ar_a)^2}
\left[1-(\nu_ar_a)^n\right],
}
$$

其中

$$
\boxed{
\kappa_a
=
\frac{2A_a(1-\nu_a)(1-r_a)}{1-\nu_ar_a}.
}
$$

因此

$$
\boxed{
4D_\infty=\sum_a\kappa_a.
}
$$

### 极限检查

静态极限 $r_a\to1$：

$$
\kappa_a\to0,
\qquad
M_a(n)\to2A_a(1-\nu_a^n).
$$

完全失忆极限 $r_a\to0$：

$$
M_a(n)\to2A_a(1-\nu_a)n.
$$

这两个极限自动正确。

### 更一般的公式

如果动态的一步方差 $C_{\rm dyn}(0)$ 不等于静态值，则直接使用

$$
\boxed{
M(n)=nC_{\rm dyn}(0)
-2\sum_a A_a(1-\nu_a)^2r_a
\frac{(n-1)-n\nu_ar_a+(\nu_ar_a)^n}
{(1-\nu_ar_a)^2}.
}
$$

相应长时斜率为

$$
\boxed{
4D_\infty
=C_{\rm dyn}(0)
-2\sum_a
\frac{A_a(1-\nu_a)^2r_a}{1-\nu_ar_a}.
}
$$

### 连续时间近似

令

$$
\nu_a=e^{-\omega_a},
\qquad
r_a=e^{-\gamma_a},
$$

慢模式下可写为

$$
\boxed{
M_a(t)
=2A_a
\left[
\frac{\omega_a^2}{(\omega_a+\gamma_a)^2}
\left(1-e^{-(\omega_a+\gamma_a)t}\right)
+
\frac{\gamma_a\omega_a}{\omega_a+\gamma_a}t
\right].
}
$$

以及

$$
\boxed{
4D_\infty
=2\sum_aA_a
\frac{\gamma_a\omega_a}{\gamma_a+\omega_a}.
}
$$

正文优先使用离散公式，因为模拟本身是离散 walker steps；连续公式可用于解释。

### Codex 任务 6

- [ ] 用符号计算或直接代数验证上述求和公式；
- [ ] 写单元测试检查 $r=1$、$r=0$、$n=0,1$；
- [ ] 对小团簇 exact enumeration 逐模式验证；
- [ ] 比较共同 $r$、cluster-dependent $r_C$ 和 mode-dependent $r_a$ 三层模型；
- [ ] 采用最简单模型优先，只有出现系统残差时才升级。

---

## 8. 快速更新极限：必须给出精确基准

当

$$
\tau_{\rm bond}\to0,
$$

每一步的键环境近似为独立的 Bernoulli$(p)$ 配置。

当前位置四条键全部关闭的概率为

$$
P(k=0)=(1-p)^4.
$$

发生一步移动的概率为

$$
P_{\rm move}=1-(1-p)^4.
$$

由四向对称性，每个方向的无条件跃迁概率为

$$
P(\pm\mathbf e_x)=P(\pm\mathbf e_y)
=\frac{1-(1-p)^4}{4}.
$$

因此

$$
\boxed{
M(n)=\left[1-(1-p)^4\right]n
}
$$

和

$$
\boxed{
D_{\rm ann}(p)=\frac{1-(1-p)^4}{4}.
}
$$

### Codex 任务 7

- [ ] 增加非常小的 $\tau_{\rm bond}$ 测试；
- [ ] 检查 $D_\infty/D_{\rm ann}\to1$；
- [ ] 检查速度相关 $C(m>0)\to0$；
- [ ] 检查不同 $M$ 的结果重合；
- [ ] 用此极限排查更新顺序、概率归一化和二维因子错误。

---

## 9. 临界标度预测

不要预先固定中间指数是 $2/d_w$ 还是 $d_f/d_w$。应先按照实际采样协议从静态数据测量

$$
M_{\rm fr}(t)\sim t^\beta.
$$

若 $0<\beta<1$，则对 $t>0$ 有

$$
C_{\rm fr}(t)
\sim
\frac12\frac{d^2M_{\rm fr}}{dt^2}
\sim
- t^{\beta-2}.
$$

若动态输运记忆在 $\tau_{\rm tr}$ 附近被截断，则缺失的负尾给出

$$
D_\infty
\sim
\int_{\tau_{\rm tr}}^\infty
|C_{\rm fr}(t)|dt
\sim
\tau_{\rm tr}^{\beta-1}.
$$

所以

$$
\boxed{
D_\infty\sim\tau_{\rm tr}^{\beta-1}.
}
$$

若进一步测得

$$
\tau_{\rm tr}\sim\tau_{\rm bond}^{\zeta},
$$

则

$$
\boxed{
D_\infty
\sim
\tau_{\rm bond}^{-\zeta(1-\beta)}.
}
$$

### 这条标度的价值

它把：

1. 静态异常指数 $\beta$；
2. 动态结构记忆指数 $\zeta$；
3. 长时扩散系数指数；

连接成一个可检验关系。

### Codex 任务 8

- [ ] 对每种初始化/条件 ensemble 测量静态 $\beta$；
- [ ] 测量 $\tau_{\rm tr}$ 对 $\tau_{\rm bond}$ 的标度；
- [ ] 独立拟合 $D_\infty$ 的指数；
- [ ] 检验指数关系是否闭合；
- [ ] 做 local-slope、拟合窗口和有限尺寸稳定性分析；
- [ ] 与已有 red-bond crossover 标度正面对比，明确相同点和新增内容。

---

## 10. Regeneration / escape 作为独立长时验证

定义一组尽可能接近独立的 transport renewal 时刻

$$
T_0<T_1<T_2<\cdots
$$

并定义

$$
\Delta X_k=X_{T_{k+1}}-X_{T_k},
\qquad
\Delta T_k=T_{k+1}-T_k.
$$

若不同区间足够独立且无漂移，则

$$
\boxed{
D_{\rm reg}
=\frac{\langle|\Delta X|^2\rangle}
{4\langle\Delta T\rangle}.
}
$$

如果区间之间仍存在相关，则必须加入协方差修正，而不能直接使用 renewal-reward 公式。

### 候选定义

1. 从 pre-renewal cluster 的 first exit；
2. 从最近一个“输运记忆已完全刷新”的时刻开始；
3. 所有曾经影响 walker 决策的键都至少重新刷新一次；
4. 低频模式 overlap 下降到阈值以下的时刻。

### 定位

Regeneration/escape 不是主完整 MSD 理论，而是对 $D_\infty$ 的独立验证：

$$
D_{\rm pred}^{\rm memory}
\simeq
D_{\rm reg}
\simeq
D_\infty^{\rm MSD}.
$$

---

# 第二部分：需要检验的原创发现

## H1. 静态局域化是负回返相关的精确抵消

**假设/解释：** 静态有限团簇中的平台由

$$
C_{\rm fr}(0)+2\sum_{m\ge1}C_{\rm fr}(m)=0
$$

形成，而不是由“粒子停止运动”形成。

**验证：** 静态 Green–Kubo 累积和、谱分解、小团簇 exact enumeration。

---

## H2. 动态更新恢复扩散的本质是抹去负回返记忆

**核心假设：**

$$
C_{\rm dyn}(m)\simeq Q_{\rm tr}(m)C_{\rm fr}(m).
$$

网络更新使静态负尾提前终止，因而 Green–Kubo 积分由 0 变为正值。

**若成立，这是文章最可能的 PRL 核心发现。**

---

## H3. 存在一个真正的 transport-memory time

可能存在

$$
\tau_{\rm bond}
\neq
\tau_{\rm Jaccard}
\neq
\tau_{\rm tr}
\neq
\tau_{\rm esc}.
$$

其中 $\tau_{\rm tr}$ 应由最能预测 $C_{\rm dyn}$、MSD 和 $D_\infty$ 的独立结构相关函数定义。

---

## H4. 静态相关 + 独立结构记忆可无拟合预测完整动态输运

目标不是只预测长时斜率，而是同时预测：

- 整条 MSD；
- valley 的位置和深度；
- $\alpha_{\rm eff}(t)$；
- $D_\infty$。

如果只需一个独立测得的 $\tau_{\rm tr}$ 就能在宽参数区间完成上述预测，结果很强。

---

## H5. Jaccard 可能不是最基本的输运记忆量

即使

$$
C_t^-=C_t^+,
\qquad d_J=0,
$$

内部键的打开或关闭仍可能：

- 改变局部 degree；
- 改变 transition probability；
- 打开内部捷径；
- 删除回路；
- 重组低频弛豫模式；
- 改变回返概率。

因此可能出现：

> accessible site set 没有变化，但输运记忆已经显著改变。

这可能成为区别于现有 cluster-change 分析的原创发现。

---

## H6. 低频输运模式具有不同的更新敏感性

更精确地，可能需要

$$
C_{\rm dyn}(m)
=\sum_aQ_a(m)C_a^{\rm fr}(m),
$$

而不是所有模式共享一个 $Q_{\rm tr}$。

桥键、瓶颈和内部捷径可能优先破坏最低频、最大尺度的回返模式。

---

## H7. 临界长时扩散满足记忆截断标度

$$
D_\infty\sim\tau_{\rm tr}^{\beta-1}.
$$

若该关系跨 $p$、$M$ 和更新规则成立，可构成普适结论。

---

## H8. 快更新与慢更新由同一理论连续连接

- 快更新：
  $$
  D_\infty\to D_{\rm ann}(p)
  =\frac{1-(1-p)^4}{4};
  $$
- 慢更新：由静态负尾的微弱截断决定；
- 中间区：由 $\omega_a$ 与 $\gamma_a$ 的竞争决定。

目标是得到一张由两端精确极限约束的完整 crossover 图，而不是经验 phase map。

---

# 第三部分：独立结构记忆量的设计

## 11. 候选 1：已有 accessible-cluster Jaccard persistence

已有量：

$$
Q_{\rm Lag}(\Delta t).
$$

它反映 walker 实际经历的可达集合 overlap。

### 任务

- [ ] 计算 $Q_{\rm Lag}$ 与 $Q_{\rm topo}$；
- [ ] 去除有限尺寸大 lag baseline；
- [ ] 计算积分时间和 $1/e$ 时间；
- [ ] 比较
  $$
  C_{\rm dyn}(m)/C_{\rm fr}(m)
  $$
  的诊断形状，但不把比值用于预测；
- [ ] 用独立 $Q_{\rm Lag}$ 预测 MSD。

### 风险

Jaccard 对内部 rewiring 不敏感；near $p_c$ 时 wrapping cluster 可能主导 overlap。

---

## 12. 候选 2：局部转移核记忆

当前位置的局部一步分布定义为

$$
w_t(\mathbf z)
=P(X_{t+1}-X_t=\mathbf z\mid X_t,\mathbf b_t^+),
$$

其中

$$
\mathbf z\in\{0,\pm\mathbf e_x,\pm\mathbf e_y\}.
$$

定义瞬时变化距离

$$
\boxed{
d_{\rm loc}(t)
=\frac12\sum_{\mathbf z}
|w_t^+(\mathbf z)-w_t^-(\mathbf z)|.
}
$$

定义相关函数，例如

$$
Q_{\rm loc}(\Delta t)
=
\frac{\langle \delta\mathbf w_t\cdot
\delta\mathbf w_{t+\Delta t}\rangle}
{\langle|\delta\mathbf w_t|^2\rangle}.
$$

### 优点

- 直接对应 walker 下一步所见动力学；
- 检测 local degree change；
- 比单纯 bond flip 更 transport-centred。

### 局限

无法检测远处但会改变未来回返的瓶颈和低频模式。

---

## 13. 候选 3：低频模式 overlap

对更新前后的 accessible cluster 构造 degree-normalized transition operator。由于团簇大小可能变化，先将本征向量零填充到

$$
U=C_t^-\cup C_t^+
$$

上并重新归一化。

为避免本征值交叉，不建议只追踪单个本征向量。优先比较最低 $q$ 个非平凡模式形成的谱投影：

$$
\mathcal P_q^-,\qquad \mathcal P_q^+.
$$

定义

$$
\boxed{
S_{\rm mode}^{(q)}
=\frac1q\operatorname{Tr}
\left(\mathcal P_q^-\mathcal P_q^+\right),
}
$$

以及

$$
d_{\rm mode}^{(q)}=1-S_{\rm mode}^{(q)}.
$$

### 目标

检验哪一种量对未来 first exit、负相关衰减和 $D_\infty$ 最有预测力：

$$
d_J,
\quad d_{\rm loc},
\quad d_{\rm mode},
\quad g^+,
\quad \text{bridge/shortcut indicator}.
$$

---

## 14. 候选 4：walker 已读取键集合的刷新记忆

walker 的一步决策会读取当前位置周围的 local star。维护一个“仍携带过去信息的已读取键集合” $\mathcal H_t$：

- walker 访问新站点时，将该站点 local star 加入 $\mathcal H_t$；
- 某条键被 heat-bath 刷新后，从“未刷新历史”中移除；
- 当所有影响过当前输运历史的键都至少刷新一次时，定义一次近似 regeneration。

输出：

$$
Q_{\rm read}(t),
\qquad
\tau_{\rm read},
\qquad
T_k^{\rm reg}.
$$

这比“全网络更新”更局部，也比单个 cluster Jaccard 更接近真正的信息遗忘。

---

# 第四部分：事件分类与机制识别

## 15. 每次实际 flip 的分类

至少区分：

1. **远离 walker、当前无影响的 flip**；
2. **边界闭键打开，增加可达空间**；
3. **bridge/open bottleneck 关闭，造成 fragmentation**；
4. **内部非桥键打开，形成 shortcut**；
5. **内部非桥键关闭，删除 loop**；
6. **局部 degree 改变但可达集合不变**；
7. **导致 immediate escape route 的事件**；
8. **需要多个事件累积后才逃逸的弱变化**。

### 需要记录的事件特征

```text
run_id
walker_id
time
edge_id
old_state
new_state
edge_distance_from_walker
s_minus
s_plus
g_plus
g_minus
d_jaccard
is_bridge_before
is_bridge_after
local_kernel_distance
low_mode_overlap
first_exit_time
escape_indicator
escape_displacement
```

### Codex 任务 9

实现：

```text
analysis/event_classifier.py
analysis/bridge_shortcut_analysis.py
analysis/escape_prediction.py
```

- [ ] Tarjan bridge algorithm 或动态 bridge 近似；
- [ ] 对 opening event 判断是否连接两个原本不同 components；
- [ ] 对 internal opening 计算最短路径缩短量；
- [ ] 对 closing event 判断是否 bridge；
- [ ] 建立 escape probability 的条件统计；
- [ ] 采用 train/test split 比较不同结构特征预测 escape 的能力；
- [ ] 不只画相关性，还报告 calibration、AUC 或互信息等指标。

### 潜在强结论

若发现 $d_J=0$ 的 internal shortcut 事件显著破坏负回返记忆，说明“transport renewal”比“accessible-set renewal”更一般。这一结果可能显著提高文章新颖性。

---

# 第五部分：数值实现计划

## 16. 数据审计：先确认现有数据是否足够

### 必须存在的轨迹字段

```text
run_id
walker_id
time
x_unwrapped
y_unwrapped
```

### 结构分析至少还需要

```text
pre-renewal bond configuration or compact update log
post-renewal bond configuration or compact update log
selected bond IDs
actual flip flags
walker position before renewal
```

### 如果没有保存全配置

不要直接为每个时间步写出 $2M^2$ 条键。采用：

1. 初始 bond bitset；
2. 每一步 compact update event log；
3. 定期 checkpoint；
4. 按需重放事件恢复局部或全局配置。

### Codex Phase 0 任务

- [ ] 自动扫描仓库与数据目录；
- [ ] 输出 `DATA_SCHEMA_REPORT.md`；
- [ ] 列出已有字段、缺失字段和数据量；
- [ ] 在未确认数据结构前，不重写主模拟器；
- [ ] 先对一小段真实数据实现速度相关与 exact reconstruction。

---

## 17. 推荐代码结构

```text
project/
├── analysis/
│   ├── io_schema.py
│   ├── stationary_windows.py
│   ├── velocity_correlation.py
│   ├── green_kubo.py
│   ├── frozen_spectrum.py
│   ├── spectral_velocity_correlation.py
│   ├── structural_memory.py
│   ├── memory_filter_prediction.py
│   ├── event_classifier.py
│   ├── bridge_shortcut_analysis.py
│   ├── mode_overlap.py
│   ├── regeneration.py
│   ├── uncertainty.py
│   └── plotting_prl.py
├── tests/
│   ├── test_green_kubo_identity.py
│   ├── test_static_sum_rule.py
│   ├── test_discrete_mode_formula.py
│   ├── test_fast_renewal_limit.py
│   ├── test_small_system_exact.py
│   └── test_factor_four_2d.py
├── configs/
│   ├── pilot_p038.yaml
│   ├── critical_scan.yaml
│   └── robustness_variant.yaml
└── reports/
    ├── DATA_SCHEMA_REPORT.md
    ├── PHASE1_VALIDATION.md
    ├── MEMORY_MODEL_COMPARISON.md
    └── PRL_GO_NO_GO.md
```

---

## 18. 参数扫描顺序

### Pilot：先证明理论链条是否可行

固定：

$$
p=0.38,\qquad M=200.
$$

建议：

$$
\tau_{\rm bond}
\in\{10^3,10^4,10^5,10^6\}
$$

并加：

- static；
- 一个足够快、接近 annealed limit 的 $\tau$。

Pilot 必须完成：

- $C_{\rm fr}$；
- $C_{\rm dyn}$；
- Green–Kubo reconstruction；
- $Q_{\rm Lag}$ 与 $Q_{\rm loc}$；
- 无线性自由参数的 $M_{\rm pred}$；
- $D_{\rm pred}$ 与 $D_\infty$；
- 至少一类 event-to-escape 统计。

### 第二阶段：subcritical scaling

建议

$$
p\in\{0.30,0.35,0.38,0.40,0.42,0.44,0.47,0.49\}.
$$

$M$ 至少选择：

$$
M\in\{200,500,800\}
$$

中的代表子集。

### 第三阶段：critical point

对于

$$
p=0.5
$$

必须分开：

- wrapping initial cluster；
- finite non-wrapping initial cluster；
- 全 ensemble。

禁止对全部 $p=0.5$ 数据强行赋予有限 plateau $\xi^2$ 和有限 $t_\xi$。

### 第四阶段：鲁棒性

至少完成一种变体：

1. degree-normalized myopic walker 与 blind-ant walker；或
2. heat-bath redraw 与 deterministic flip / telegraph update；或
3. square lattice 与另一种局域配位数晶格。

优先选择代码代价最低且物理对照清楚的一种。

---

# 第六部分：统计误差与防止伪结果

## 19. 独立样本单位

同一 run 中多个 walkers 共享：

- 初始晶格；
- 动态更新历史。

所以不能把所有 walker 当作独立样本估计误差。

### 规定

- bootstrap / jackknife 的一级单位必须是 independent run；
- walker 和 time origins 只能作为 run 内平均；
- 长时相关函数使用 block bootstrap；
- 对所有拟合指数报告窗口敏感性。

---

## 20. 比值不稳定问题

直接画

$$
Q_{\rm diagnostic}(m)=rac{C_{\rm dyn}(m)}{C_{\rm fr}(m)}
$$

在 $C_{\rm fr}$ 接近 0 或变号处会发散。

### 处理方案

- 只在 $|C_{\rm fr}|$ 高于噪声阈值的区域显示比值；
- 主要检验应在 $C$ 本身或 Green–Kubo 积分上完成；
- 使用加权残差
  $$
  C_{\rm dyn}(m)-Q_{\rm struct}(m)C_{\rm fr}(m);
  $$
- 模式空间预测优于直接逐点求比值。

---

## 21. 平稳与非平稳数据必须分开

现有从 $t_0=0$ 出发的 MSD 包含：

- 初始站点条件 $k_i>0$；
- walker 与初始团簇的相关；
- initial-slip / aging-like transient。

Green–Kubo 简化式要求平稳 increments。

### 必须同时输出

1. `MSD_initial(t0=0)`；
2. `MSD_stationary(multiple origins after burn-in)`；
3. 非平稳两时协方差对 `MSD_initial` 的精确重建；
4. 平稳 Green–Kubo 对 `MSD_stationary` 的精确重建。

论文正文可以聚焦一个协议，但必须说明两者关系。

---

# 第七部分：PRL 级核心图设计

## Figure 1：局域化的相关函数机制

建议四个 panel：

1. 静态与动态 MSD / $\alpha_{\rm eff}$ 的代表曲线；
2. 对应 $C_{\rm fr}(m)$ 与 $C_{\rm dyn}(m)$；
3. Green–Kubo 累积
   $$
   C(0)+2\sum_{j=1}^{m}C(j);
   $$
4. 静态谱模式如何产生负尾与零扩散 sum rule。

**图的核心信息：** 静态局域化来自负回返相关抵消；动态更新截断这种抵消。

---

## Figure 2：无自由线性尾预测完整 MSD

代表多个 $\tau_{\rm bond}$：

- simulation $M(t)$；
- prediction from $C_{\rm fr}+Q_{\rm struct}$；
- 对应 $\alpha_{\rm eff}(t)$；
- $D_{\rm pred}$ 对 $D_\infty$ parity plot。

必须标明：

- $Q_{\rm struct}$ 来自独立结构数据；
- $D_\infty$ 未作为拟合参数。

---

## Figure 3：统一记忆标度

候选内容：

1. $Q_{\rm struct}(t)$ 对 $t/\tau_{\rm tr}$ collapse；
2. $C_{\rm dyn}/C_{\rm fr}$ 的诊断 collapse；
3. $D_\infty$ 对 $\tau_{\rm tr}$；
4. 检验
   $$
   D_\infty\sim\tau_{\rm tr}^{\beta-1}.
   $$

---

## Figure 4：什么结构变化真正抹去输运记忆

比较：

- Jaccard set change；
- local transition-kernel change；
- bridge/shortcut event；
- low-mode overlap；
- first-exit probability。

再加入一种 walker 或 renewal-rule 变体，展示同一记忆框架仍成立。

---

## End Matter / Supplement

放入：

- 联合主方程；
- 精确 bond kernel；
- environment-seen-from-walker 算符；
- 离散 Green–Kubo 推导；
- 离散模式求和；
- 小系统 exact enumeration；
- 全参数误差与有限尺寸；
- 事件定义与算法细节。

---

# 第八部分：分阶段 TODO 与停止条件

## Phase 0：数据和代码审计

- [ ] 定位 simulation entry point；
- [ ] 定位 trajectory 和 bond event 文件；
- [ ] 写 `DATA_SCHEMA_REPORT.md`；
- [ ] 确认 unwrapped coordinates；
- [ ] 确认一步顺序是 bond update 后 walker move；
- [ ] 确认二维 MSD 的 $4D$ 因子；
- [ ] 选择一个小数据集做端到端测试。

**停止条件：** 若缺少恢复 bond history 所需数据，先修改输出格式并生成 pilot 数据，不继续做 cluster/mode 统计。

---

## Phase 1：精确相关恒等式

- [ ] 实现 velocity correlation；
- [ ] 重建 stationary MSD；
- [ ] 重建 initial MSD 的非平稳版本；
- [ ] 验证 static sum rule；
- [ ] 验证动态 $D_{\rm GK}=D_{\rm MSD}$；
- [ ] 验证 fast-renewal exact limit。

**交付：** `PHASE1_VALIDATION.md` 与基础图。

**停止条件：** 若 Green–Kubo 无法重建 MSD，优先排查时间索引、unwrapped coordinate、共享 history 和平稳性，不能继续拟合记忆模型。

---

## Phase 2：标量结构记忆预测

- [ ] 计算 $Q_{\rm Lag}$；
- [ ] 计算 $Q_{\rm loc}$；
- [ ] 用二者分别预测 $M(t)$、$\alpha(t)$、$D$；
- [ ] 与旧拟合和简单 exponential cutoff 比较；
- [ ] 做 out-of-sample $\tau$ 测试。

**PRL Gate A：** 至少一个独立结构记忆函数能在多个 $\tau$ 下定量预测整条 MSD，而不仅是定性趋势。

若 Gate A 失败，转入 Phase 3；若所有独立结构量都失败，则“简单记忆滤波”不成立，需要回到更完整的联合动力学或 renewal-event 模型。

---

## Phase 3：模式依赖与内部 rewiring

- [ ] 计算低频谱 projector overlap；
- [ ] 将事件分为 bridge、shortcut、loop deletion、set-preserving change；
- [ ] 建立 $Q_a$ 或 cluster-dependent $Q_C$；
- [ ] 检验是否显著改善完整 MSD 预测；
- [ ] 检验 $d_J=0$ 事件是否仍显著破坏低频记忆。

**PRL Gate B：** 找到一个比 Jaccard 更基本、可独立测量并明显改善输运预测的 transport-memory observable。

---

## Phase 4：临界标度

- [ ] 测量 $\beta$；
- [ ] 测量 $\tau_{\rm tr}\sim\tau_{\rm bond}^{\zeta}$；
- [ ] 测量 $D_\infty$ 标度；
- [ ] 检验指数闭合；
- [ ] 检验 $p\to p_c$ 和有限尺寸；
- [ ] 对比已有 red-bond 结果。

**PRL Gate C：** 得到新标度或清楚说明旧 red-bond 标度是更一般记忆截断定律的特殊情形。

---

## Phase 5：鲁棒性

- [ ] 选择一种模型变体；
- [ ] 不重新调节理论结构，只重新测量静态 $C_{\rm fr}$ 与结构 $Q$；
- [ ] 检验同一预测公式；
- [ ] 判断哪些部分普适、哪些部分依赖 walker rule。

**PRL Gate D：** 机制不是 square-lattice heat-bath degree-normalized walker 的偶然结果。

---

## Phase 6：论文压缩与投稿决策

- [ ] 将主结论压缩成一句话；
- [ ] 将主文限制为四张核心图；
- [ ] 写 100 字左右 significance statement；
- [ ] 完成与已有 dynamical percolation 文献的 novelty matrix；
- [ ] 写 `PRL_GO_NO_GO.md`。

### 最终 Go

满足 Gate A + C + D，并至少部分满足 B。

### 最终 No-Go

若只能证明：

- $\tau_{\rm ren}\ne\tau_{\rm bond}$；
- bridge/cluster change 会促进 escape；
- $D_{\rm esc}\approx D_\infty$；

但不能预测完整 MSD 或得到普适标度，则改写为完整机制型 PRE/JCP/Communications Physics 论文，不强行压成 PRL。

---

# 第九部分：明确禁止的做法

- [ ] 不把 KWW + linear 当作主理论；
- [ ] 不从 $t=0$ 给线性扩散项独立加权而没有机制；
- [ ] 不从动态 MSD 拟合 $Q_{\rm tr}$ 后再宣称无参数预测；
- [ ] 不默认 $\tau_{\rm Jaccard}=\tau_{\rm tr}$；
- [ ] 不把 update attempt、actual flip、cluster change、escape 混为同一事件；
- [ ] 不把同一 run 中的 walkers 当作独立误差样本；
- [ ] 不混用 initial-time MSD 和 stationary Green–Kubo；
- [ ] 不在 $p=0.5$ wrapping ensemble 上强行使用有限平台理论；
- [ ] 不在没有稳定窗口和有限尺寸检验时宣称 power law；
- [ ] 不通过增加大量自由参数掩盖理论失败；
- [ ] 不只展示好看的 collapse，必须同时展示未缩放数据、误差与失败参数区间。

---

# 第十部分：文献竞争基线

正式写 PRL 前，至少完成以下 novelty audit：

1. **R. Vočka, “Transport on an annealed disordered lattice,” Phys. Rev. E 60, 3516 (1999).**  
   已研究局域键重组、非平凡 crossover time、renewal-rate scaling 以及 singly connected/red bonds 的作用。我们的新颖性不能仅是“更新时间不等于重排时间”或“桥键控制输运”。

2. **Y. Peres, A. Stauffer, J. E. Steif, “Random walks on dynamical percolation: mixing times, mean squared displacement and hitting times,” PTRF 162, 487 (2015).**  
   已有 dynamical percolation 上的 mixing、MSD 和 hitting-time 严格结果。

3. **S. Andres, N. Gantert, D. Schmid, P. Sousi, “Biased random walk on dynamical percolation,” Ann. Probab. 52 (2024).**  
   已采用 regeneration times 建立极限定理。单独引入 regeneration 不足以构成新颖性。

4. **早期 dynamic bond percolation / effective-medium 工作。**  
   需要说明为什么 degree-normalized walker、临界宽谱和 walker-centred memory 不能被简单单键有效介质完全描述。

### 我们应主张的差异

若数值成立，建议主张：

> 现有研究主要给出长时扩散、mixing 或 renewal-rate crossover；本工作识别静态局域化对应的负回返相关，并证明由独立结构记忆对这些相关进行滤波，可以同时预测完整中间时间 MSD、有效指数和长时扩散系数。

这条差异必须由数据证明，不能只写在 introduction 中。

---

# 第十一部分：建议的论文核心表述（待结果验证后使用）

## 候选标题

**Network renewal restores diffusion by erasing return memory**

或

**From percolation localization to diffusion through topological memory loss**

## 候选一句话结论

> Localization on a frozen percolation cluster results from the cancellation of instantaneous motion by long-lived negative return correlations; network renewal restores diffusion by selectively erasing these correlations, allowing the full time-dependent transport to be predicted from frozen-network dynamics and an independently measured structural-memory function.

## 候选物理图景

$$
\boxed{
\text{frozen cluster spectrum}
\rightarrow
\text{negative return correlations}
\rightarrow
\text{structural-memory filtering}
\rightarrow
\text{finite Green--Kubo integral}
\rightarrow
D_\infty>0
}
$$

---

# 第十二部分：可直接交给 Codex 的启动提示词

```text
你现在在处理一个二维动态键渗流随机游走项目。不要立即大范围修改模拟器。

第一步：扫描仓库和数据目录，找到：
1. 主模拟程序；
2. 动态键更新实现；
3. walker 轨迹输出；
4. unwrapped coordinates；
5. bond update / flip 日志；
6. 现有 MSD、alpha、cluster 和 spectral 分析代码。

先生成 reports/DATA_SCHEMA_REPORT.md，写明每个文件的路径、格式、字段、时间索引、更新顺序和缺失信息。确认模拟的一步顺序是：先更新 bond，再让 walker 在更新后的网络上移动。

第二步只实现 Phase 1：
- analysis/velocity_correlation.py
- analysis/green_kubo.py
- analysis/stationary_msd.py
- tests/test_green_kubo_identity.py
- tests/test_static_sum_rule.py
- tests/test_factor_four_2d.py

定义 v_t = X_{t+1}-X_t。对于平稳数据计算 C(m)=<v_0·v_m>，并验证：
M(n)=nC(0)+2 sum_{m=1}^{n-1}(n-m)C(m)。
对于非平稳 t0=0 数据，使用完整两时协方差恒等式重建 MSD。

误差估计必须以 independent run 为 bootstrap 单位；同一 run 中共享 lattice history 的 walkers 不是独立样本。所有二维径向 MSD 使用 <dr^2>~4Dt。

第三步：在 p=0.38、M=200 的一个 static 数据集和四个 tau 数据集上输出：
- direct MSD；
- reconstructed MSD；
- C(m)；
- cumulative Green–Kubo integral；
- D_GK 与 D_MSD；
- 误差条和数值验收报告。

不要伪造缺失数据。若现有输出不足以计算某个量，只在报告中明确说明需要增加的最小字段，不要自行假设。

Phase 1 全部测试通过后再进入结构记忆、Jaccard、local transition kernel、mode overlap 和 escape 分析。
```

---

# 最终执行优先级

## 本周必须完成

1. [ ] 数据审计；
2. [ ] 速度相关函数；
3. [ ] Green–Kubo 重建；
4. [ ] 静态零扩散 sum rule；
5. [ ] 动态 $D_{\rm GK}=D_{\rm MSD}$；
6. [ ] $p=0.38$ 下 $Q_{\rm Lag}$ 和 $Q_{\rm loc}$ 的第一版；
7. [ ] 第一条无自由线性尾的 MSD 预测。

## 下一阶段决定性问题

只需要回答一个问题：

$$
\boxed{
\text{独立测得的结构记忆，能否预测负回返相关的消失和完整动态 MSD？}
}
$$

若答案为“能”，继续冲击 PRL。若答案为“不能”，不要强行维护该理论，转向 mode-resolved memory、regeneration 或更完整的 joint-state coarse graining。
