# E19 candidate 源码交接说明

状态：source_ready_for_independent_candidate_review。E19 仅完成新 candidate 包的源码准备，execution HOLD；没有真实数据读取、模型/NumPy 执行、目标训练、正式 ENTRY、grant、claim、attempt 或 ACTIVE 记录。

## 本次改动

在 real_fair_execution_v4_candidate 独立目录中保留 41 个生产 Python 文件。14 个文件相对 v3 变化：admission_policy.py、attempts.py、bootstrap_verified.py、command_lease.py、entry_gate.py、launcher.py、observer.py、outer.py、real_audit.py、real_driver.py、real_worker.py、resource_envelope.py、runtime_contract.py、verified_imports.py。

修改用于 candidate/20114300/attempt01 身份、实际隔离路径下的受验证模块发现、启动源绑定、新 candidate 协调记录提案及资源计费。E18 的 finder 修复完整采用；入口不把 BASE 加入 sys.path。科学算法、常数、120 个主训练 epoch、25 个 checkpoint、seed、选择规则均未改变。DEPENDENCY_CLOSURE 保存 41 源的 AST/导入/动态加载/进程调用位置，10 个科学和读回文件与 v3 字节相同。

原 screened 槽已消费且保持失败状态；其旧 PHASE、审批和证据未覆盖。当前 candidate 为原计划尚未执行的独立槽，无需伪造 screened 成功。共享算法中 screened 分支保留；dependency_reader 的旧 E16 guard 是将来 scratch 的待处理事项，不是当前 candidate 路径依赖。

## 验证及偏差保留

独立预审 v1 指出夹具对检查字节与执行字节分两次读取；v1 保留，v2 改为同份 raw 哈希后解析/编译。v2 独立预审通过后，实际 prefix01 在固定 Python 3.12.14、-I -S -B、精确八项环境下通过 6 项检查：实际 bootstrap/_load/finder/startup_env/runtime_contract 前缀及单独 runtime_dependencies 助手导入。

resource01 内部 5 项检查通过，但执行 argv 重复了一项相同 OPENBLAS 环境赋值。该偏差、命令和回执保留，不追认为精确命令证据。v3 只改变资源夹具版本身份和 fresh resource02 路径，经新的独立预审后，精确命令复检通过 5 项检查。三次收费共 6 秒，全部计入本批原 60 秒夹具额度。RESOURCE_ENVELOPE.json 是 resource02 输出的逐字节副本；两次资源输出相同。

这些夹具没有调用 initialize、_origins、load_admission，没有启动 outer/worker/observer/fork 或完整数值执行。它们不能证明完整环境、失败路径、原生库开销、持续 RSS 或全局会话清理。导入器及不可变解释器/stdlib/native loader 保留明确的信任边界。

## 资源与后续执行边界

candidate 静态几何上界为 322 calls、132 含分支训练 epochs、最大宽度 20；参数坐标 866，完整返回 JSON 上界 113293 字节。均为上界而非观测结果。新 lease 的 read/hash 6504454 字节、parse 212992 字节、6 次 open，及 finder 元数据增量均已经计入 total_upper；不能再加 candidate_delta。完整主表在 RESOURCE_RECONCILIATION 中直接转录，未知原生费用不是零。

checkpoint 年龄注释的 3000 仅用于四位十进制宽度；包含全部 candidate 分支为最多 3300，仍四位，返回字节上界不变。未来 ACTIVE 发布的一次 publication、2 fsync、读回和 131072 字节保留加临时峰值在运行主表外，仅为尚未授权的提案。

新 lease 在原 v2 phase.lock 与双槽下读旧 PHASE，未来仅写独立 ACTIVE_CANDIDATE_20114300.json。首次进入 target 永久消费 candidate 原槽，不能因失败复位。895 秒计时从初始验证之后开始，不保证整次调用小于 900 秒。未来发布者的精确命令、输入、权限、历史残留进程处理及完整费用仍需另行冻结审查。

RUNTIME_SPEC_TEMPLATE 的入口条件中的 true 是未来必须满足的谓词，当前并未满足。模板没有放入 admissions 目录。formal 任务 R04-F24-CANDIDATE-EXECUTABLE-REVIEW01 是源码提出的未来固定身份，E19 不派发、不分配额度；若协调方改用其他身份，相关源码必须重新冻结和审查。旧 F22 不可复用。

## 公平比较的记录口径

20 个原请求仍为 1 个已消费失败、19 个未执行。完整 R1 当前不可得；启动失败不是科学性能失败，也不能替换成一个新的 screened 尝试。未来 candidate 只能报告该 seed 的条件事实，不能据此宣称完整 R1 或一般算法优势。

性能必须来自冻结协议允许的未来实际评估；本批没有性能数值。规模报告选中 checkpoint 的实际宽度和参数数 P(h)=43h+6，并独立报告 terminal 状态，不能把上界或最后一个状态当作返回模型。返回应接受完整 p/m/v/age/ids/born 状态及其哈希、epoch 和审计链。未来等宽 scratch 必须在该完整返回状态获独立接受后，以新初始化开始；不能复用学习后的权重或优化器状态。

按冻结口径分别列 D、S、D+S，所有训练尾段、候选分支、审计、失败和历史搜索费用唯一归属。解释器/原生/OS 未观测成本保留 unknown，不当作 0，不通过只选最小 worker 时间宣称效率。E16 403/1397、E17 16/104、E18 38/562 的已收费/已退休额度原样保留；本批独立 900 秒，不复用退休额度。

## 交接文件

SOURCE_MANIFEST.json 是完整运行来源清单；RUNTIME_SPEC_TEMPLATE.json 是未激活模板；RESOURCE_ENVELOPE.json 与 RESOURCE_RECONCILIATION.json 给出推导和口径；FIXTURE_RESULTS.json 保存精确命令与全部尝试；templates/COORDINATION_PROPOSAL.json 给出未授权协调提案；最终 HANDOFF、MANIFEST、RESOURCE_LEDGER 记录本批封存状态。
