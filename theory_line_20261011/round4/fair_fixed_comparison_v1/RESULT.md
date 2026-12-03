# FAIR01 固定网络公平对照：设计已通过独立审查

完整的前瞻性方案已冻结，F19 对精确版本给出 **PASS**，批准编号 **R04-F19-DESIGN-APPROVAL01**。这次交付完成的是实验设计与机器契约，没有运行模型，也没有产生新的性能、规模或成本优势证据。

- 保留四个种子、12 次主拟合和 R1 全部原始判据；增加 fixed8 constant 与历史已选 fixed16 cosine，共最多20次拟合。调度差异及历史选择成本必须披露。
- 只用现有 Landsat fit/gate/development 划分；不新增数据、种子或调参，不打开官方测试集或测试预测。
- 固定120轮与25个门控检查点，返回最早最小门控损失的完整状态；所选规模与终态规模分别报告，只评估所选状态的开发集指标。
- 完整且无失败的12次主拟合触发全部8个模型的全单元即时删除与配对两轮恢复诊断，即使 R1 可行性失败也须保留该义务。
- 两个固定对照的 CE 比较分别采用四种子配对 t3 的97.5%双侧区间，明确条件假设；所有实用优势标记均为描述性，不能挽救 R1 失败。未知完整成本保持 UNKNOWN。

正文入口：`design_v1/PROTOCOL.md`。机器入口：`MANIFEST_TEMPLATE.json`、`INPUT_BINDINGS.json`、`EXPECTED_OUTPUT_SCHEMA.json`、`CONTROL_MANIFEST_SCHEMA.json`、`METRIC_CONTRACT.json` 与 `validate_control_metadata.py`，均位于 `design_v1/`。元数据验证不等于完整语义验证；详细边界见 `IMPLEMENTATION_BOUNDARY.md`。

设计清单 SHA256：`7640379967ba244c1e4ff6a1b010df853a56ca60cac13c5b86c396e5f373af58`。F19 原始批准记录：`formal_verification_20261011/round4/fair_F19/PROTOCOL_DESIGN_REVIEW.json`，SHA256：`8edeadb4b8014fc05632c79ebfa6685518e703b73f47cd6396c4453e00ce25d9`；本包保留逐字副本。

两份内部审阅通过；36项元数据检查通过，13份源文件与快照一致。任务按完整900命令秒额度保守计费，不声称实际用了900秒。没有模型、NumPy、数据载荷或测试读取；历史预算与失败成本均保留。

**下一步边界：** E14 据此实现并完成独立执行代码、数据读取、数值观察、环境与资源准入后，才可运行种子20114300的 screened→candidate→scratch 三次拟合；每次最多300外层秒，三次合计最多900。后续种子、固定对照与诊断须由协调者另行分配。方案审批不提供运行时间、RSS、存储或实际优势保证。
