# L1：固定输入分布下学习能力下降的前提诊断

2026-10-25。文献和设计建议；未运行计算、未测试 CBP、未修改其他文件。

**建议执行一个有界前提诊断。**它只问：在本项目模型、训练协议和成本内，旧任务训练是否使同容量网络在独立新任务上学得比 fresh 更差，且差异是否超出优化器状态影响？这补的是 POST_J1 指出的观测前提，不是新算法、长期退化的保证或对 CBP 的检验。

## 来源与可操作含义

- [Dohare 等，Nature 2024 原文](https://www.nature.com/articles/s41586-024-07711-7)：实际检查出版商索引展开的 Fig. 2 描述、Discussion、Online Permuted MNIST 和 Slowly-Changing Regression Methods。Fig. 2 用增量训练模型相对从头重训模型的表现区分正迁移与塑性损失；论文明确区别旧知识遗忘与学习新东西的能力下降，并指出短序列可能完全不出现退化。原小回归是固定目标网络、输入位慢变，不是本次固定输入分布的独立目标流。
- 作者实现：[SCR README](https://raw.githubusercontent.com/shibhansh/loss-of-plasticity/main/lop/slowly_changing_regression/README.md)、[prob.json](https://raw.githubusercontent.com/shibhansh/loss-of-plasticity/main/lop/slowly_changing_regression/cfg/prob.json)、[expr.py](https://raw.githubusercontent.com/shibhansh/loss-of-plasticity/main/lop/slowly_changing_regression/expr.py)，均实际读取。配置是 20 输入、100 个目标特征、5 个学习单元、1e7 样本；循环逐样本更新。README 称单次约 15 CPU 分钟，故不能直接搬进 300 秒。代码记录 tanh 激活绝对值大于 0.9 的比例，但这只是相关诊断，不是塑性定义。
- 作者 [CIFAR retrained 配置](https://raw.githubusercontent.com/shibhansh/loss-of-plasticity/main/lop/incremental_cifar/cfg/retrained_network.json) 和 [README](https://raw.githubusercontent.com/shibhansh/loss-of-plasticity/main/lop/incremental_cifar/README.md)：实际读取。配置明确每任务重置网络，同时启用 early stopping；README 把 retrained_network 作为相对性能基准。L1 改用固定新任务更新预算，是独立诊断设计，不能称其严格复现。
- [Ash、Adams，NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/file/288cd2567953f06e460a33951f55daaf-Paper.pdf) §§2.1–2.2（此前已读）：warm-start 可以出现训练表现相近而泛化较差；其增量实验每轮已重置 Adam 状态。故“新任务评估差”未必是拟合能力丢失，且不能预设 optimizer reset 会解释全部差异。

## 最小可识别设计建议

主协调应在计算前冻结具体数值。以下规模是建议，不是保证在其中出现退化。

1. **同一分布、同等难度来源。**沿用小型单隐层 tanh：例如输入 4 维、学习宽度 8。输入始终标准 Gaussian；各旧任务和 probe 教师独立来自同一固定生成分布，不改变权重尺度、深度或教师复杂度。每任务训练集 512、minibatch 32。主诊断不加标签噪声，以免噪声记忆和不可约误差遮盖或制造信号；这会限定结论，不回答含噪环境。所有归一化只使用预先固定生成规则或共享训练统计。
2. **一次历史流，三个年龄。**每任务例如 200 更新，共 64 个独立旧目标；保存 age=0、1、64 的模型与完整 Adam 状态。对同一块中的两个全新 probe 目标，在各年龄快照副本上训练相同 K=400 更新。probe 的训练样本、batch 顺序和独立评估样本在所有比较中一致；probe 更新绝不写回历史流。age=1 使“一次预训练负迁移”和随训练历史加深的劣势能够区分。fresh 结果可缓存，在各年龄共用，不重复计为独立样本。
3. **三主臂。**`aged-state` 保留权重、Adam moments 和 step；`aged-reset` 权重相同但 moments、step 和年龄计数全部重置；`fresh` 使用该块保存的原始初始化及新 Adam。三臂容量、学习率、K、新标签和 batch 相同。age=0 的 reset 与 fresh 应完全一致，作为实现负控。学习率从已有合理配置或独立开发块冻结；不在看到晚期结果后改学习率制造差异。
4. **一个廉价解释控制。**同一 aged 快照另做“将读出权重/偏置恢复为该块初始值，同时 reset Adam”的 probe；它与 fresh 使用相同初始读出。若这就消除了 aged-reset 的劣势，结果优先解释为旧输出头造成的负迁移，不能据此要求隐藏神经元重置。这个控制也只在副本执行。
5. **重复与成本。**建议两个开发块、四个全新评价块；块内两个 probe 与多个年龄都是相关测量，先块内汇总，不能按 probe 数宣称独立重复。smoke ≤30 秒只查复制隔离、共同 batch、reset 与计时，不按效果挑设置；总计算、诊断和开发累计硬限 300 秒。历史训练也真实计费，但 fresh 与 aged 的主要比较是**相同新增数据/更新预算的学习能力**，不是同生命周期成本的算法效率。预算不足即报告未完成，不缩短劣势臂或补跑有利块。

## 主终点、混淆和去留

对每个固定 probe 记录更新 0、50、200、400 后的训练 MSE 与独立新样本条件均值 MSE。**主终点是 K 后 aged-reset 减 fresh 的归一化评估 MSE**，不是初始误差或激活饱和比例。辅助报告 aged-state 的差、age=64 相对 age=1 的差、训练误差和完整学习曲线。无噪声主诊断中评估标签就是真实条件均值；若未来加入噪声，噪声实现必须成对共享，并另报均值风险，不能直接用噪声底占优的总 MSE 比例掩盖效果。

本设计识别的是**给定有限预算学习协议下，训练历史产生的后续学习劣势**，而不是永久不可学习、模型表达能力变小或某个神经元机制。尤其：

- 只在 age=1 与 fresh 间出现差异、以后不扩大：一次 warm-start 负迁移，不足以称长期退化。
- aged-state 差、aged-reset 不差：主要由本轮优化器状态解释，缺少继续 CBP 的前提。
- 训练拟合相近、仅评估差：warm-start 泛化问题，不能直接称新标签拟合能力下降。
- 新 probe 同时使 fresh 也学不好：该预算/任务的测量能力不足；不能把所有模型欠拟合当 aged 特有退化。应预先要求 fresh 有实质学习进展，例如 K 后风险较其初值下降至少 20%，作为诊断有效性检查。
- 当前目标难度变化：通过同一 probe 跨年龄与同块 fresh 配对控制，而不是用历史任务末尾损失的上升替代比较。

继续门槛须事先冻结。例如：晚期 aged-reset 比 fresh 的归一化 MSE 至少高 0.01 且相对高 10%，至少 3/4 块同向，并相对 age=1 有一致恶化；共同读出重置不能完全解释该差异。该门槛只是实用 pilot 决策，不是显著性或置信保证。

若无退化、仅 optimizer 状态解释、仅一次负迁移、fresh 本身学不好，或预算内未完成，则按对应范围关闭 L1；不追加任务数、饱和程度、网络深度或种子救结果。只有测到可信的操作性前提，才另行决定是否比较塑性维护方法；即便 L1 阳性，也不能自动证明 CBP 必要或旧任务得到保留。
