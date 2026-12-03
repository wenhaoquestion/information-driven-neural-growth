# B 路线一手源码与理论接口核对

日期：2026-10-24（America/Los_Angeles）。本段为只读本地核对；未运行训练，也未把旧实验结果当成本轮证据。

1. **旧联合增删定理不能直接为本轮 tanh 替换背书。** 旧模型是固定有限字典、平方总体风险、结构动作后精确重拟合输出系数；隐藏特征不移动。R4 另外限制为逐单元原子动作和驻留宽度，普通隐藏权重运动或更大的同步交换均在范围外。本轮应称有限步优化器下的经验动作比较，不称该定理的验证。[理论接口第 9 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/theory_line_20261011/INTERFACE.md:9)、[第 27–31 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/theory_line_20261011/INTERFACE.md:27)；[主张表第 40 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/theory_line_20261011/CLAIMS.md:40)。

2. **旧实际 tanh 实现采用局部坐标年龄 Adam；重置必须包含年龄。** 参数为 `w,b,v,c`，一阶矩、二阶矩与 `age` 均与参数同形；每步用各坐标 `age` 做偏差校正。仅清空矩而不清空年龄，不能复现一个新生坐标的 Adam 更新。建议 optimizer-only 分支对与替换分支完全相同的坐标清零 `m,v,age`，但保持所有参数不变；其余坐标状态保留。若另外采用全网重置，必须明确标为不同对照。[初始化与训练源码第 18–24、43–49 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/code/adaptive.py:18)。

3. **最小四分支能解释“替换是否超出优化器重置”，但要固定被替换位置。** 同一检查点先选定同一删除单元，continue 无动作，optimizer-only 仅重置其状态，random 与 residual 都替换同一单元且重置同一组状态。若 random 随机选删除位置，而 residual 按效用选位置，则结果同时混入删除位置与新生方向两个因素。旧实现的删除是同时切片权重、偏置、矩、方差、年龄与 ID；旧单元排序依据即时 ablation，而非完全恢复后的删除价值。[源码第 62–67、113–119 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/code/adaptive.py:62)；[理论接口第 19–21 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/theory_line_20261011/INTERFACE.md:19)。

4. **残差定向替换需把新方向、输出初始化和瞬时损伤分别定义。** 对标量 teacher–student，可先删除指定单元，得到 `r_minus = y - f_minus(X)`，再用训练数据构造新方向。若采用 `X.T @ r_minus` 归一化，这是廉价线性残差相关启发式：它可能在非线性/偶对称残差下为零，必须预先规定零范数回退；不能称一般最优 tanh 特征。若用随机候选库按残差相关排序，应计入全部候选前向与评分。random 与 residual 均将新输出系数置零时，两个替换分支的动作后预测都等于 `f_minus`，瞬时损伤相同；这不是完整函数保持，因为旧贡献已被删除。若对新系数做解析拟合，两组都应做同样拟合并收费。本条是基于旧可执行接口的设计建议；旧出生方式实际上是零 incoming/bias、非零 outgoing，使 tanh(0)=0，旧函数与状态保持。[实验接口第 11 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/INTERFACE.md:11)；[出生源码第 52–60 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/code/adaptive.py:52)。

5. **本轮应保留瞬时、等恢复步数和最终风险，且不能把等步数写成等总成本。** 旧接口明确建议共同检查点、即时方向增益、共同 K 步恢复，以及临时宽度与全部 proposal/refit 成本；旧方向随机对照甚至计算后丢弃同一 SVD，以隔离方向信息。B 线可以先做等更新机会，另外报告真实动作/训练耗时和样本访问；只有完整时间预算对照才能支持训练效率结论。独立评估样本不应参与方向、删除位置、阈值或最佳分支的选择。[理论接口第 15、19–21 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/theory_line_20261011/INTERFACE.md:15)；[旧方向对照源码第 101–111 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/code/adaptive.py:101)；[实验接口第 9 行](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/experiment_line_20261011/INTERFACE.md:9)。

## 外部一手资料

已核对 Dohare et al., *Loss of plasticity in deep continual learning*, Nature 632, 768–774 (2024)，[期刊页面](https://www.nature.com/articles/s41586-024-07711-7)、[PMC 正文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11338828/)。直接打开 Nature 被认证跳转阻断；搜索返回了正文 Methods/Algorithm 1，另成功打开 PMC 同篇全文，定向检视摘要、Methods、Algorithm 1，并非复现其长程实验。

- Continual backpropagation (CBP) 已提出小比例、持续地重初始化低效用成熟单元；贡献效用基于激活与输出权重，且可在 mini-batch 内计算。算法会重采样输入权重、把输出权重置零、重置效用和年龄。故本轮 low-utility random replacement 是 CBP 风格的单次动作消融，不能被包装为新的替换原理，也不能称完整 CBP 复现。
- 本轮区别：平稳单任务、一个成熟检查点、单次替换，没有成熟阈值/持续替换率/跨任务长程演化；使用明确的逐坐标 Adam m/v/age 重置对照。论文 Algorithm 1 的单元年龄不应和本实现的 Adam 偏差校正年龄混为一谈。
- 本轮残差方向采用自定义的一步相关得分梯度，目的为测试残差信息的增量价值；不是论文 CBP 的组成部分，不声称新颖性已被证明。
- 论文研究的长期可塑性与遗忘不同。这里 1,000 步平稳 pilot 的负结果，只能收缩当前局部机制主张，不能否定 CBP 在论文长程非平稳任务中的结果。

归因边界：已核对主要近邻，不是完整系统综述或原创性认证。旧固定字典理论仍按上文限制使用。
