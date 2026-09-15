# 原始摘要、图证据与可用性说明

## 来源

本目录保存用户2026-09-15上传的 `RESULTS_BRIEF.md` 原文，来自其本地PBC分析。来源路径由用户报告为 `research_comparison_2026-09-15/RESULTS_BRIEF.md`。本次只归档，不独立复跑生成这些数字。

原始上传文件3745字节，SHA256：`1695c887316e81d0a5ca797dba486655b3aa823d0962bb96ebc8972495c4554a`。原文中的 `figures/`、`tables/`、`METHODS.md` 和 `reproduce.sh` 是原本地分析包的相对链接；本次GitHub文本归档没有自动上传整套依赖，不能因链接存在就声称表或脚本已在本仓库。最后“全部图表入口”原本指本地报告入口，不是本说明的来源。

## 当前已核对到的层次

- 数据条件、t50、alpha端点、贡献份额及统计口径：原文已完整保存。
- 用户上传了十张对应PNG，模型可见图面；其中关键图名和校验摘要列于下方。这些PNG的字节不随本文本文件自动进入GitHub。
- 完整 `Escape_*.txt`、`EscapeMSD_*.txt`、原EMSD、逐run csv和分析脚本没有在这次上传中完整提供。不能从图或摘要反造它们。
- 精确MSD分组缺口原样保留；没有推分数据。
- 文档中的机制解释由讨论档案分层，不能当成本摘要的原始结论。

## 图表索引：下次找图时不要认错

| 用户上传图名 | 图在回答什么 | 可以保留的观察/限制 |
|---|---|---|
| alpha_time_and_escape_full.png | 全时间alpha与首次逃逸比例，三tau | 全时程参照；近似alpha=1不能替代独立D_infty稳定性证据 |
| alpha_time_and_escape.png | 主要受限—恢复区间 | 三tau有各自谷底/恢复点，不能用历史点代替 |
| alpha_vs_escape_state.png | 相同已逃比例是否对应相同alpha | 50%处0.566/0.502/0.421，单个逃逸比例不是充分描述；不能指定唯一原因 |
| escape_survival_t50_full.png | 同一大小跨tau按t50缩放全时程 | 不是固定tau跨大小scaling；过长平台不用于声称完美collapse |
| escape_survival_t50.png | 同一大小跨tau按t50缩放下降区间 | 很多组近似形状，5–8、9–16等仍有偏离 |
| escape_survival_tau_full.png | 同一大小跨tau按tau缩放全时程 | 保存整体范围 |
| escape_survival_tau.png | 同一大小跨tau按tau缩放下降区间 | 二节点较接近，较大组明显错开 |
| escape_t50.png | t50(s,tau)及t50/tau | 当前类别组的经验快慢，不是已建立连续大小幂律 |
| msd_increment_vs_population.png | 初始人口份额与恢复新增位移份额 | 实际粗组，不能映射精确逃逸组 |
| msd_weighted_vs_per_particle.png | 加权贡献与组内人均MSD | 分清人数与人均运动；图中的粗组边界必须保留 |

## 在本次挂载中核对的部分PNG指纹

这些指纹用于将来核对用户原图是否同一版本，不表示PNG已经上传到本目录。

| 文件 | 字节 | SHA256 |
|---|---:|---|
| escape_t50.png | 132011 | 98ff5843d437dd7737eb85b3a40bc779e897c6233504710fb4cee6854a6bb8a2 |
| alpha_vs_escape_state.png | 337226 | b033451693e094211e6c4ad4f78cc64a1ad6477601d57d6315d1daf586789267 |
| escape_survival_t50.png | 318993 | ab23a876f5340c23279dd53d492fb4623bcc70105a071c9b326e6a7ad9dea014 |
| escape_survival_tau.png | 342948 | 00bdf348f968771f6410fd5dbbdc6cfa2e6b771eb9ed6cfce904aa18feeb4107 |
| msd_increment_vs_population.png | 98866 | 6647d45db76937c8dd9aec999a4b88673e82d04f47475deb671533bcf8575ff2 |
| msd_weighted_vs_per_particle.png | 757307 | 4649b88a4d61089bf80494b7c509449460233d4ed029adb7a3c35c1fc9520e45 |

## 补入完整数据时的原则

只使用用户实际提供/授权访问的包，不要求重新计算来满足归档。逐run文件保留，不把本地短run与相同种子的长run当独立样本重复计入。若以后需要上传图/表/代码，以实际源文件为准补入；不靠手工读图重构CSV。新数据或新分析变更另存版本，并更新讨论入口，而不覆盖本摘要。
