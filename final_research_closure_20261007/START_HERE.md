# 从这里阅读：最新论文与统计证据

2026-10-07。本轮结束于独立审查和交付；没有自动启动下一阶段。最新理论稿、统计说明和审计各有不同范围，以下并列保存，不相互覆盖。

1. **先读本轮最终状态**：[中文说明](FINAL_STATUS_ZH.md) · [PDF](output/pdf/final_research_status_zh.pdf)。解释统计量、覆盖与功效、已完成里程碑及未执行建议。两份新独立统计审查见本页下方。
2. **最新英文理论稿，Phase10，16页**：[Quartet Reduction and Sharp Degree Bounds at the Last Two Capacities](https://chatgpt.com/api/library/files/libfile_48f4b9f72bcc8191a300a0963ef7b319/download)。范围是最后两个容量；[完整源码、结果与审查](https://chatgpt.com/api/library/files/libfile_5c1c14c6a45c8191a7917543dd54fbcb/download)。离线副本在 `inputs/phase10_last_two_capacities.pdf`。
3. **Phase9专题稿，23页**：[Sharp Weighted Four-State Hierarchy Prices for Polynomial Curvature](https://chatgpt.com/api/library/files/libfile_c127df0d54b881919429f0c9a5ec05c4/download)。另含方法障碍和受限网络桥接；[完整源码、结果与审查](https://chatgpt.com/api/library/files/libfile_137424b25b448191b73c7679920704c5/download)。离线副本在 `inputs/phase9_weighted_quartet.pdf`。
4. **Phase8 v2基础稿，37页**：[Polynomial Curvature and Weight Dependence in Optimal Cardinality Hierarchies](https://chatgpt.com/api/library/files/libfile_324e2822cbe48191955cb57808a339af/download)。保留等质量、固定生成元和全容量范围；[完整源码、结果与审查](https://chatgpt.com/api/library/files/libfile_291c5d79a50c819189487583f7dc41dd/download)。其中历史四点权重差距已由Phase9推进；[尺度措辞勘误](https://chatgpt.com/api/library/files/libfile_9b9d61d9c6088191ae35c3982a6fefe9/download)伴随阅读。离线副本在 `inputs/phase8_curvature_hierarchy_v2.pdf`。
5. **最新统计研究说明，5页**：[固定损失振幅的加性风险先导](https://chatgpt.com/api/library/files/libfile_b5d4f5daf6c08191b96d1d8b4a9a7712/download) · [完整代码、协议、证明、计数与证书](https://chatgpt.com/api/library/files/libfile_9db94e4f25a081919d285bb12a585191/download)。它目前是独立研究说明，未合并为新的统一英文投稿稿。离线PDF和ZIP均在 `inputs/`。
6. **理论背景的跨阶段审查，8页**：[Phase8–10对抗审查](https://chatgpt.com/api/library/files/libfile_078537af11cc8191b9e00ed9cdd47650/download) · [完整审查及一手文献证据包](https://chatgpt.com/api/library/files/libfile_d11e5be096f48191aa4f99176e3d84e9/download)。其中提出的十候选问题后来已完成限定先导，不再是全部未执行；其他研究路线仍是建议。

## 本轮新增独立审查

- [独立统计数学审查](review/theory/INDEPENDENT_STATISTICAL_CLOSURE_ZH.md)：直接读取完整定义、源码及数据；另写不导入旧代码的确定性核验。
- [独立统计代码审查](review/code/INDEPENDENT_STATISTICAL_CODE_REVIEW_ZH.md)：纯函数重算固定计数及功效证书，核对区间、枚举与来源。
- [完整已有交付入口JSON](review/entry/EXISTING_DELIVERABLE_ENTRIES.json) · [CSV](review/entry/EXISTING_DELIVERABLE_ENTRIES.csv)：绝对本地路径、原项目路径、Library身份、版本和本地哈希。此表先于最终统计裁定生成，表中“待复核”应结合本轮最终说明阅读。
- [本地版本核验](review/entry/LOCAL_BYTE_VERIFICATION.json)、[输入副本清单](qa/INPUTS_MANIFEST.json)、[本轮发布清单](qa/RELEASE_MANIFEST.json)。

源项目根目录的旧 `output/pdf/irreversible_representation_growth.pdf` 是早期稿；不要因目录较浅把它视为最新总论文。本轮新根入口为 `LATEST_RESEARCH_20261007.md`，旧README及阶段文件不覆盖。

所有论文仍是内部工作稿：代理审查不是人工作者批准、外部同行评审或新颖性认证。数学模型的层级代价不等于普通神经网络训练收益。未知质量等扩展没有执行。

## 复核与文件身份说明

本包保留三篇论文的PDF及各自原源码ZIP、完整先导PDF/ZIP、跨阶段审查说明及本轮独立审查。对旧源代码的任何未来科学复跑应在新副本中进行；原脚本可能写回自身目录。不要删除先导的一次性锁或重新抽样。

本轮没有生成标签。数学审查以独立新代码重建固定证书；代码审查只调用旧源码的纯函数，从既有计数确定性重算，未调用旧main或RNG。审查中有限断言数量不等于随机重复试验次数。

旧Library成功回执及身份已核对；额外原生读取核对了统计报告全部5页及三篇论文、跨阶段审查的首页。PDF远端字节数与本地不同，字节下载返回403，因此未声称远端PDF与本地同SHA-256。本地、原项目及源码ZIP内PDF一致，完整证据见 `qa/REMOTE_READ_CHECK.json`。本轮没有因该交付层限制修改科学数据或重复上传旧文件。

确定性核验的离线入口：在一个全新目录解压本轮ZIP，再把其中 `inputs/additive_pilot_sources_and_evidence.zip` 解压到 `final_statistical_closure_work` 的同级目录，得到 `additive_pilot_work`。随后可在新副本运行 `python3 -B final_statistical_closure_work/review/theory/independent_verify.py` 或 `python3 -B final_statistical_closure_work/review/code/independent_code_check.py`。两者只读取已存计数/证书、写自身审查输出，不生成标签；会重写新副本中的检查输出，故不要在冻结原件上执行。本轮已完成两项核验，交付打包时未再次执行。
