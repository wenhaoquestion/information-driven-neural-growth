# 论文与统计证据入口：事实核对草案

2026-10-07。本页整理已冻结交付，供本轮最终入口组装使用；**pilot统计结论待本轮独立最终复核**。本页不代替数学或统计复核，也不表示人工作者已经批准。

| 入口与类别 | 已完成且应保留的范围 | 当前阅读方式 |
|---|---|---|
| [Phase10英文论文](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/phase10/research_20261007/output/pdf/phase10_last_two_capacities.pdf)；最新理论工作稿，16页 | 任意源数最后两个容量 `(N−2,N−1)` 的四点支配；`N≥4` 时确定性/随机次数包络 `Θ(r²/log²r)`，常数和大次数阈值对N一致 | 不是所有主题的总论文；[中文简报](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/phase10/research_20261007/output/pdf/phase10_result_zh.pdf)配套阅读 |
| [Phase9英文论文](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/phase9/research_20261007/output/pdf/phase9_weighted_quartet.pdf)；独立专题工作稿，23页 | 任意正权重四点容量2/3尖锐阶；同源曲率坐标比较方法障碍；受限indicator-ReLU总体oracle桥接与非转移反例 | 方法障碍实例的实际层级价格为1；桥接不是普通网络训练/泛化定理 |
| [Phase8 v2英文论文](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/phase8/research_20261007_v2/output/pdf/phase8_curvature_hierarchy_v2.pdf)；保留基础与更广范围，37页 | 四等质量`Θ(r/log r)`、固定生成元正则性、任意有限源全容量`O(r²log r)`及端点下界 | 任意权重四点的旧“尚有差距”已由Phase9推进；[尺度勘误](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/audit_20261007_phase8_10/output/pdf/phase8_scale_erratum_zh.pdf)必须伴随旧中文报告 |
| [跨阶段审查](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/audit_20261007_phase8_10/output/pdf/cross_stage_audit_zh.pdf)；审查报告 | 有限范围内未发现需撤回三阶段主要定理的实质错误；处理尺度措辞及Phase9辅助来源问题 | 审查中的十候选“下一问题”后来已有pilot，不能仍标全部未执行；代理裁定不是用户批准 |
| [固定振幅pilot](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/additive_pilot_20261007/output/pdf/additive_pilot_result_zh.pdf)；最新研究报告及统计补充来源 | 既有记录：三内点加性代价超过0.001、七端点上界低于0.001；仅预选`n=2048`一次百万标签确认，区间约`[0.0024967633,0.0040424177]`，拒绝冻结`Δ≤0.0005` | **待本轮独立最终复核**；5%是全后验零假设类误报控制，80%是所选真值的解析点态功效，单次确认不是功效估计 |

本轮只读检查中，14个既有交付文件的源项目副本与工作区副本一致，9个PDF亦与所属源码包内成员一致；三篇英文稿的`manuscript`副本与交付PDF相同。41个既存构建清单条目（含源码、图件与PDF）的哈希相符；5个ZIP的CRC检查通过。本轮未重新编译、运行旧科学脚本或重抽标签。

所有14项均能从本地HANDOFF及成功回执交叉核对Library ID、file ID和version `0`。**这只证明已记录的身份，不证明远端现况或远端PDF与本地SHA-256相同**；各Library PDF记录大小均不同，既有收据提及可能的C2PA附加元数据。完整绝对路径、标题、范围、SHA-256、身份、源码包和核对状态在[机器入口JSON](/Users/question/Documents/Codex/2026-10-06/task/final_statistical_closure_work/review/entry/EXISTING_DELIVERABLE_ENTRIES.json)及[CSV](/Users/question/Documents/Codex/2026-10-06/task/final_statistical_closure_work/review/entry/EXISTING_DELIVERABLE_ENTRIES.csv)；[字节核验记录](/Users/question/Documents/Codex/2026-10-06/task/final_statistical_closure_work/review/entry/LOCAL_BYTE_VERIFICATION.json)保留构建来源比较。

入口有三项须明确：审查和pilot的HANDOFF只在工作区，源归档中缺失；pilot无`FILE_INDEX.md`，应读`qa/RELEASE_MANIFEST.json`；八项统计证据和Phase8中文v2.1单句更正版没有单独Library身份，JSON已标`null`并指向所在证据ZIP。v2.1不是重编论文，也没有更新历史进度。

建议的最终交付动作是：以本轮独立复核后的统计结论、明确范围的论文入口和可核验源码证据结束本轮。所查五套交付中没有一份覆盖三篇理论与pilot的统一最终投稿稿，不能用“Phase10已覆盖全部”替代组装说明。未知质量、一般容量锐阶、常用损失、普通网络训练/泛化均是未执行或未解决范围；不需为交付闭环自动启动它们。仍保留内部工作稿身份，无外部同行评审、优先权认证或人工作者认可。
