# M73 唯一非作者正式复核报告

**PASS_full_frozen_M73。** 对全部声明 \(d\ge4,\ q>2d\) 的冻结源，有一条真实合并链 \(\mathcal Q_q\to\cdots\to\mathcal Q_d\)，全部整数 \(d\le k\le q\) 同时满足
\[
\mathcal R(\mathcal Q_k)\le512\min\left\{
 I^{(k-d+1)/(q-d+1)}R^{(q-k)/(q-d+1)},\
 \sqrt{IR[1+\ln(q/k)]}\right\}.
\]
每一步恰合并两个当前非空胞，共 \(q-d\) 步。所有容量都使用原 \(q,d,I,R\)。零熵、等熵、纯输入、阈值并列、重复输入与缺失标签均已包含。

这是同一次独立复核的闭合报告。复核者未参与 M73 作者推导。首次原报告保存了完整数学核查、原发现、31 个送审版本和 9 个轮外来源的摘要。[首次原报告](independent_review_original.md)

| 正式复核计数 | 数量 |
|---|---:|
| 非作者正式独立复核 | 1 |
| 科学阻断 | 0 |
| 科学修正 | 0 |
| 形式修正 | 0 |
| 措辞修正 | 1 |
| 排版修正 | 0 |
| 待修事项 | 0 |

唯一措辞修正在结果页的补位条件。设 \(\beta\) 为父分布最大标签外的总质量。主证明在 \(u=\beta/I>1\) 时使用 MAP 分组。如果每个声明标签都至少被一行选作 MAP，则只有 \(q-d\) 个普通位置，须再付一个位置，达到原幂分母 \(N=q-d+1\)。在 \(u\le1\) 分支，全源单投影路径删去阈值切口后仍有至少 \(q-2\ge N\) 个位置。修后摘要给出 \(u>1\) 的定义及全部声明标签取作 MAP 的条件，与主稿 §3 一致。[修后结果](RESULT_ZH.md) [精确差异](RESULT_ZH_formal_clarification.diff)

对每个原源，一份固定相位选出 \(\lfloor N/2\rfloor\) 个位置。按费用排序后，每个前缀都受原幂界控制。添加末位置时，可能重合的普通边先执行，随后的实际二胞合并至多形成连续三元单位。跨标签备选只作用于两个完整单人 MAP 父。支付这些真实费用后，同一中层分区风险至多 \(100\sqrt{IR}\)。

从该中层起，后段按完整单位构造。每组原二元阈值至多穿过一个连续单位，所有单列例外共同由同一中层完整风险支付。原尾内部熵与尾编号混合费在当前胞中恢复。主稿的 \(6d\) 粗细窗口分别使用共同粗父和固定二元骨架。后段的对数界与同一状态的父帽 \(R\) 一起给出原幂界。相位边际、排序前缀、连续三元的真实第二步、M63 全边费用乘积、两个附录变体及各整数端点的核算见首次原报告。[原报告数学核查](independent_review_original.md) [主证明](THEORY.md)

## 修订记录与最终版本

逐字核对修前摘要与实际送审副本。以保存的原件重新生成了作者预正式差异、正式结果页差异和基线元数据差异，三份均与记录相符。当前 15 个主件中仅结果摘要的一句话发生变化。原基线的 15 项摘要仍与实际原件匹配。当前基线记录一个同次修订事件。原报告的全部 40 条摘要也已按送审版本重新核验。

作者预正式修正计数为科学 0、范围措辞 3、排版 0，另有三份实际首稿、一份实际改前主稿及其精确差异。行政编辑重试、运行故障、科学失败增量均为 0。本轮纯解析，科学数值、实例运行、枚举、抽样、扫描、模拟、训练及外检均为 0。操作、评价、精度、存储和物理路由成本仍按成本记录分别计入。

下表绑定 **36 个本地实际文件**，依次是 15 个当前主件、15 个原件、当前基线及其指定的 5 份修订档案。原件内的相对链接按其原轮目录读取。

| 本地文件 | SHA-256 |
|---|---|
| `QUESTION.md` | `554db1ceab4b59552a219fca17eab71550b74bcc0aa581e6f42dfbdaed4b706e` |
| `DISPATCH.json` | `a99e7c854d6513df6b157d4c924325bd53b8d62f6ae84e3ffe1221782c603876` |
| `DISPATCH_MESSAGE.md` | `420cf07dcdbbddc39ec2d73e8b4350bd3f530c527414d7836456027280b0a9ee` |
| `THEORY.md` | `d21b36eb1266ed3ff37a654815f50a766fadd96708912598395c39cce8584a73` |
| `kernel_note.md` | `af07a3d5a396f1636ba518be8326b3654a39fbb763d390ef069604851646ecb2` |
| `obstruction_note.md` | `f1f908ec6d99a5327fbe6ca65c4527c9555f7a67890a490153cc29d66771b456` |
| `RESULT_ZH.md` | `f7f02e5cbb188118e10dbcfd053c54142660f136dd278ae8e3e196b984f61045` |
| `FAILED.md` | `890ad01fffa0ca9b543cb38b2ecfdf34bee0a8c161bd8f8ad989130f7869fb78` |
| `COSTS.md` | `564790272a3a7f0536802f0576f41c7d4e796801b1cf5ef3ec2dcfb9585c54e3` |
| `SOURCE_BINDINGS.json` | `aa8fa0ccfbdd5e9dc5b0086a8283990eaf44a08870eaa55dff96d68013cdab95` |
| `THEORY_first_draft.md` | `bdc33100e854ff23a7ac95511bf742363cad5f540cec118c2f5538c5ac8b69a1` |
| `kernel_first_draft.md` | `17b17edd9fda8ba074350c70a23e32f6d59378ee35e693a0499f2dfa8898beff` |
| `obstruction_first_draft.md` | `7d1473a8cfbbfbf438a38870a875019f960a32f79403fe4e6d0a3067f76c16c7` |
| `THEORY_before_scope_clarification.md` | `80c48c27e6f0637a5d5a6a4b4a60f558781d49bf83661427c28cfc0ef5f442f6` |
| `THEORY_scope_clarification.diff` | `5049854cc40b48b5c1c0b0dd3e7781c60979687d4229d0849d69dd993add6663` |
| `original_baseline/QUESTION.md` | `554db1ceab4b59552a219fca17eab71550b74bcc0aa581e6f42dfbdaed4b706e` |
| `original_baseline/DISPATCH.json` | `a99e7c854d6513df6b157d4c924325bd53b8d62f6ae84e3ffe1221782c603876` |
| `original_baseline/DISPATCH_MESSAGE.md` | `420cf07dcdbbddc39ec2d73e8b4350bd3f530c527414d7836456027280b0a9ee` |
| `original_baseline/THEORY.md` | `d21b36eb1266ed3ff37a654815f50a766fadd96708912598395c39cce8584a73` |
| `original_baseline/kernel_note.md` | `af07a3d5a396f1636ba518be8326b3654a39fbb763d390ef069604851646ecb2` |
| `original_baseline/obstruction_note.md` | `f1f908ec6d99a5327fbe6ca65c4527c9555f7a67890a490153cc29d66771b456` |
| `original_baseline/RESULT_ZH.md` | `433d325c094463d3984aeee17f5375e5f0c49011b2d0c35a08cde29a4f1e75a4` |
| `original_baseline/FAILED.md` | `890ad01fffa0ca9b543cb38b2ecfdf34bee0a8c161bd8f8ad989130f7869fb78` |
| `original_baseline/COSTS.md` | `564790272a3a7f0536802f0576f41c7d4e796801b1cf5ef3ec2dcfb9585c54e3` |
| `original_baseline/SOURCE_BINDINGS.json` | `aa8fa0ccfbdd5e9dc5b0086a8283990eaf44a08870eaa55dff96d68013cdab95` |
| `original_baseline/THEORY_first_draft.md` | `bdc33100e854ff23a7ac95511bf742363cad5f540cec118c2f5538c5ac8b69a1` |
| `original_baseline/kernel_first_draft.md` | `17b17edd9fda8ba074350c70a23e32f6d59378ee35e693a0499f2dfa8898beff` |
| `original_baseline/obstruction_first_draft.md` | `7d1473a8cfbbfbf438a38870a875019f960a32f79403fe4e6d0a3067f76c16c7` |
| `original_baseline/THEORY_before_scope_clarification.md` | `80c48c27e6f0637a5d5a6a4b4a60f558781d49bf83661427c28cfc0ef5f442f6` |
| `original_baseline/THEORY_scope_clarification.diff` | `5049854cc40b48b5c1c0b0dd3e7781c60979687d4229d0849d69dd993add6663` |
| `review_baseline.json` | `6aba8254767ff727443aadf3b3975801e60c8ecffcb84d18dbb0f71f6a19ac04` |
| `review_baseline_original.json` | `3d317cf9a7c72459f0755b9d3aad7fad3b2e58a62aca1bb4fce3d8d2afb583e7` |
| `independent_review_original.md` | `d36326fd222321268fbf7705cd32b0f4490d2f2ce5a9199c7f1395a9a38166bf` |
| `RESULT_ZH_before_formal_clarification.md` | `433d325c094463d3984aeee17f5375e5f0c49011b2d0c35a08cde29a4f1e75a4` |
| `RESULT_ZH_formal_clarification.diff` | `c0892a7f6a163acb157dd7c8822a86373688202923aa5e7f08f7622b38a18aac` |
| `review_baseline_revision.diff` | `b0a0739e6107516904a37852ccc43ad83e7bb01c18b028a53b3f1a2f2ee4e5d4` |

## 来源版本

十二个来源中的三份本轮冻结输入已列在第一张表。九个轮外文件均按实际字节核验如下。复核前和交付前均确认 live STOP 缺席，RESUME14 及迁移记录有效。

| 轮外来源文件 | SHA-256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../round63_label_uniform_chain/COORDINATOR_ACCEPTANCE.json` | `33805879695eb46476008fa5e161fbe015d588c17f53c7322e983fbdfede6d56` |
| `../round63_label_uniform_chain/THEORY.md` | `a5b8ff0d5fd3937f4f9413c23841dfc4a7d6080464e11161bf7688721745308b` |
| `../round71_general_posterior_terminal/THEORY.md` | `a1cf200273abf8343fd9d9e2476ba327e963cc57bbfd9ed77f396c0ea8b95bea` |
| `../round72_same_chain_log_ratio_curve/COORDINATOR_ACCEPTANCE.json` | `71f55fb5a9dfd31eec4177226fb97f96f7de80883e675490c4128bda97de6375` |
| `../round72_same_chain_log_ratio_curve/THEORY.md` | `7d917c888dbaa91487c3ad5da233eb17a950d7cba199135f86d2550e6eb9d25f` |
| `../round53_true_merge_guard/RESULT_ZH.md` | `6583863559dcd7eb7d60d38ff6acd52a4087ce8e42f46b215a7ba6206feab448` |
| `../round64_terminal_square_root/RESULT_ZH.md` | `ea3a6afd52b17c8316588f6bf6dc30152c358d420a8a271126e4bfeb2b9d984f` |

本轮唯一正式复核已闭合，交由主作者读回及协调有界接收。
