# F23：E16 实际启动失败与 F22 审查勘误

本次只验收原槽 `FAIR01/main/20114300/screened/attempt01` 已消费一次、在训练前启动失败。实际退出码为 1，错误是 `runtime_contract.py:6` 导入 `codec_bounds` 时发生 `ModuleNotFoundError`。没有 learner、训练 epoch、返回检查点或数值结果；这些零计数表示未到达执行阶段，不是一次有效训练或质量为零的观测。

F22 对可执行性的批准过宽，这是本次审查需要明确纠正的错误。`independent_executable_pass=true` 和 `exact_runtime_environment_pass=true` 所依据的源码增量、受校验字节执行、环境键及隔离标志检查，没有证明真实隔离启动下所有项目传递导入都可发现。`codec_bounds.py` 本身存在且哈希匹配，完整 88 项源码绑定也未改变。遗漏发生在集成审查，不应归因于事后源码漂移。已核验的八项环境配置和 -I -S -B 启动标志本身并未被否定；错误是由这些事实推导出传递模块可发现。

实际栈为 `outer.py:329 → 157 → 127 → bootstrap_verified.py:124 → 68 → runtime_contract.py:6`。`bootstrap_verified.py:119–124` 先加载 bounded_events、verified_imports、startup_env，再加载 runtime_contract。`verified_imports.py:58–60` 先让 PathFinder 寻找模块，找不到便返回；第70–85行仅注册 meta_path finder，没有提供项目搜索路径或按绑定文件定位模块。因此，校验文件内容不等于完成模块发现。此说明来自实际 argv、冻结源码和 stderr；没有历史完整 sys.path/cache/path-hook 快照，本次也没有重演启动。

后续 Stage2 `admission_check.py:4` 先把 BASE 插入 sys.path，第5行才导入 runtime_contract。该预检改变了故障涉及的导入条件，不能证明真实 outer/bootstrap 链可用，也不能倒写成 F22 已执行的测试。F22 的最终 30 个 fixture 仅支持其已声明的 guard 范围，历史 57 次执行中的 55 次通过、2 次失败仍保留；它们不覆盖实际启动拓扑。HB03 的 465 项证据、schema、源码绑定与回执检查也未提供这一覆盖。

原 F22 批准（SHA `9f342eb79de37e2eb8e8e0e91402db18b789005720901172bbd6bda969571939`）、报告（`d1cfdce7411f7ac0a8d19772113337b00f41e3469cb2450ce218a9554f6543e5`）、ENTRY（`2a042a91bb1e3d1e8d28a7114caf635e089f2aaa565809c7da34cd96d8a2fa48`）和 HB03 批准（`403892433771b8962c64e7b58da38a59f977c4e20c6b988bdb89ae84a1e082d9`）均保留原字节。本文件是追加勘误，不修改批准历史，也不产生修复源码或下一次目标执行准入。启动错误本身不推翻 F22 资源边界的算术，但使其可执行集成结论失去支持。

异常在 `outer.py:165` 的 try 主体前抛出，因此第191行的项目 fork 及后续 coordinator/observer/learner/audit 没有到达。外层 command_lease 已经 Popen 创建 PID 73047 并回收直接子进程，不能说全流程没有 spawn。该前缀判断依赖固定解释器、stdlib/native 与合作性执行边界，不是 OS 级证明。缺失的 outer RECEIPT、`session_clearance=false` 和 `target_failed_unknown` 原样保留。

E17 保存的一次已知 PID 检查中，ps 被拒，随后两个独立 signal0 查询均为 ESRCH；这不能补回历史进程出生时间、会话或后代清理回执。stdlib 导入可到达 tempfile/random，模块 Random 初始化与 after-fork 回调注册可能发生；注册回调不等于 fork。可说科学/模型 RNG 未到达，不可说所有 RNG 初始化为零。原生及未观察到的历史开销仍未知。

成本以权威关闭回执为准：E16 的17条快照回执34秒，加最终回执2秒，共18条36秒；加 Stage1 367秒为403秒，余量1397秒封存。E17 的7条快照14秒加最终回执2秒，共16秒，余量104秒封存。实际目标租约墙钟0.108852958秒包含启动和监督，不是训练耗时或算法成本优势。所有失败继续计入成本。

规范与论文27个文件哈希保持一致：242 = 38 + 1 + 4 + 199；完整语义108组、154路径、24695行，partial为0，论文167页；两个全局门槛仍为 not_met。F23 没有增加证明、语义或实验信用。详细证据和回执见本目录 FAILURE_INTAKE.json、COST_RECONCILIATION.json 与 review/failure_chain/。
