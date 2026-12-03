# E11：完整 120 epoch 合成拟合与拒绝路径

唯一任务为 `R04-E11-FULLFIT-REFUSAL-SMOKE01`，唯一目标槽为 `R04-E11-FIT01`。已完成一次实际 candidate 拟合，运行退出码为 0；槽位已消耗，不重试。独立实际验收已通过，范围仅为工程完整拟合拒绝路径，见 `review/FIT_EVIDENCE_REVIEW.json`。

| 项目 | 预先冻结 | 实际证据 |
|---|---:|---:|
| 训练 epoch / 每 epoch batch | 120 / 1 | 120 / 1 |
| Journal 调用 / 快照 | 274 / 548 | 274 / 548 |
| gate 检查点 | 0,5,…,120，共 25 个 | 25 个 |
| 参数更新项数 | 120×78 = 9,360 | 9,360 |
| 独立前向审计 | 25 gate + 1 development | 26 |
| 冻结计算 proxy | 1,619,013 | 1,619,013 |
| 结构机会 / 实际结构编辑 | 6 / 0 | 6 / 0 |

fixture 明确为合成数据：d=2、c=6、4 个训练行、2 个 gate 行、2 个 development 行；fixture seed=91，model seed=17。实际 fixture digest 为 `5c203cf6b42e76b75f34cf262d565558f199f5e715a401346a811c80a985be55`，与未改动生成器的冻结值一致。所有科学 CONFIG、120 epoch、损失与优化器公式保持不变。

实际 gate CE 的唯一最小值位于 epoch 110（1.5528641889576253）。训练终态 step=120，返回选中状态 step=110；全部 p/m/v/age、ids/born、step/next_id 与该检查点精确一致。严格小于规则和最早最小值选择已核对，但本次没有自然并列最小值，因此不计实际 tie-case 覆盖。development 原始损失为 `[0.9567631623536893, 1.8090474337796565]`，均值 1.382905298066673，正确标记 `[false,false]`；这些微型合成数值不构成算法效果结论。

六次机会全部依法拒绝：epoch 20/60/100 的 k=4 增长超过 min(d,c)=2，几何条件不合法；epoch 40/80/120 的删除几何条件合法，但 synthetic `test_extra_cap=0` 无法覆盖额外工作。宽度始终为 8。新目录仅修复 engine 的 tiny fixture 类型入口，以及 engine/Bridge 一致的增长几何合法性检查；未新增 fixed arm，未绕过 scratch 的 candidate 前置依赖，未降低 CONFIG。

目标进程中的独立方程检查覆盖 120 次梯度/裁剪/Adam 更新和 26 次前向计算，不调用训练器数值内核。外部只读审查从已存 typed objects 用 Python 标量方程重算 28,080 个 p/m/v 关系和 26 次前向计算；最大绝对差为 4.440892098500626e-16，容差为 atol=1e-14、rtol=1e-13。外部没有再次执行 learner，也没有导入 NumPy 或项目模块。审计算术计入墙钟预算，但不混入冻结的操作 proxy。

完整外部观测为 57.562440458 秒，内部为 57.357010417 秒，外部开销为 0.205430041 秒；限额分别为 300/285/15 秒。实际 worker 文件 6,209,065 字节，内部观察文件 4,540 字节，外层含工具记录 2,526 字节，均低于冻结的 32 MiB / 1 MiB / 64 KiB 上限。Journal 为 5,762,915 字节、1,107 文件，低于 12 MiB。退出和全部所属进程回收由原始外部记录支持。没有额外 metadata、fake、模型或恢复尝试。

实际 Bridge.fit 读取完整拟合；完整 cohort 重建拒绝单个 candidate 阶段，tiny shape 草稿入口也拒绝。公共 scientific validator 未被调用，未声称获得其运行时 verdict；其原有 kind、shape、seed、十二次拟合、八个 utility 和外部授权边界按未修改源码审查保留。测试覆盖不等于 float64 形式化证明或科学验收。

E10 的删除及 18 轮恢复证据按原 MANIFEST 哈希 `c6a7f01655c5486580cf7eadd5d238962fc11370d4f95ca686d92eeb8d76f51b` 复用，本批不重复执行。E09 的失败和 413 秒费用、E10 的 806 秒费用及全部历史槽位保持。`PRIOR_STATUS.json` 保存与 E10 closure 绑定字节完全一致的旧共享状态。

剩余范围：admitted dynamic candidate、screened、scratch 及完整 cohort 路径仍未获得实际执行覆盖；真实数据、heldout、完整 benchmark、科学根和全局研究/形式化门槛均未通过。本批只补上一个 tiny candidate 无编辑拒绝路径的完整训练、选模、全状态恢复和输出证据。下步由协调方独立验收本冻结包，再决定另一个明确有界任务；本包不赋予任何新执行槽位。

本批保守命令计费为 **735 / 1,800 秒**，包含唯一目标 300 秒、独立审查 63 秒及收尾 120 秒的全额保留计费；历史成本不合并或重置。最终文件大小与共享交接绑定见 `CLOSURE.json`。
