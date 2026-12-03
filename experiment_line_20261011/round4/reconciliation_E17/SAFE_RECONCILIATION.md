# E17：E16 启动失败后的限定安全核对

已确认直接 outer 子进程退出并被回收。冻结项目源码的实际失败路径未到达任何后续应用进程派生点；一次限定 PID 检查发现73037、73047均不存在。这三类证据合起来可供协调者独立评估有限非训练审查，但不构成无条件的全系统无后代证明，也不授权修改PHASE、修复执行器或重试原槽。

## 实际调用链与导入缺陷

记录中的完整命令与冻结模板及实际grant一致：`/usr/bin/env -i`加8项固定环境，指定Python3.12路径，再以`-I -S -B outer.py`启动。当前解释器文件哈希仍匹配冻结值。包装器在command_lease.py:260确实派生了outer；“未派生”只能指其后续应用进程。

outer.py:130–154先写入并fsync已消费CLAIM，157调用bootstrap。bootstrap_runtime:21–127核对grant/spec/source字节，再执行固定bootstrap_verified模块。initialize:119–124依次检查模块origin、加载bounded_events、verified_imports、安装finder、加载startup_env，最后加载runtime_contract。

已检查这些模块的顶层代码和实际可达helper：有界文件读、哈希/JSON、module构造、字典和事件计数初始化、源字节exec、类型检查及sys.meta_path注册。动态exec的对象是上述固定绑定源。bounded_events.EventBudget构造和take没有创建进程或线程；startup_env仅初始化常量并定义函数。它们不包含另一条项目进程创建路径。

runtime_contract.py:6的`import codec_bounds`是该模块首个执行导入。实际异常在此发生，后面的ctypes/admission_policy及运行逻辑未到达。codec_bounds.py存在且哈希匹配，但VerifiedFinder:58仍先交给PathFinder搜索；没有发现origin就返回None。隔离入口未将项目目录加入sys.path，也未先显式加载codec_bounds。因此“文件已绑定”不等于“导入可发现”。准备期元数据检查曾插入BASE，未覆盖这条真实启动链。

失败发生在outer的后续try/清理逻辑之前，未到达191行fork。此结论结合完整已执行项目前缀审查，而不是仅凭“在fork前”一句话。完整文件/行号/实际SHA见JSON中的14步调用链及8份源码快照。

## 导入副作用与信任边界

标准库导入不等于无执行。已读取importlib/资源helper/ABC/tempfile等当前源码：可达行为包含ABC注册、装饰器注册、模块/锁分配；分配锁不是启动线程。tempfile还可导入stdlib random，其模块级Random初始化和after-fork回调注册可达；注册回调不是fork。故“未到达项目科学RNG”不能扩写成“启动过程没有任何RNG相关初始化”。本任务仅读取这些源码，未导入它们来重演启动。

PathFinder会调用path hooks，扩展加载可能执行原生初始化。当前源码阅读不能恢复完整历史模块缓存、native执行与OS进程事件。应用层无后续派生结论仍依赖原有的不可变解释器/stdlib/native信任假设；`-I -S -B`本身不是禁止进程创建的沙箱。

## 当前进程检查与历史缺口

2026-10-23T18:18:08Z，仅针对已知wrapper73037和outer73047做了一次有界复合检查。`ps -p`因沙箱PermissionError未获运行权限，失败原样保留；两个`kill(pid,0)`均返回ESRCH。未发送终止信号，未扫描或操作无关PID，未重复轮询。无法补得已消失进程的kernel起始时间、父子/会话身份。原lease中的启动时点、父PID/SID推断与实际观察分开记录。

原target闭合lease证明直接child已reaped且direct cleanup unknown=false；它也明确记录outer session clearance=false。缺失的outer RECEIPT、完整历史后代/会话范围和OS事件记录不可由当前PID缺失补造。PHASE保留`target_failed_unknown`，其字节哈希与任务开始时一致。

## 交接边界

证据足以支持协调者考虑受限、非训练的文件/回执/源码复核；具体phase政策须由协调独立审查后决定。本报告不签发准入、不恢复原slot、不认可任何科学结果。E16的403秒费用和1397秒退休余额保留，E17使用独立120秒上限（含30秒收尾），费用另记RESOURCE_LEDGER。

原HANDOFF/CLOSURE/MANIFEST、实际stderr/lease/claim/phase及最后权威收尾回执3235d2551dfc42f09e27bb1932739c8d已按精确哈希登记；仅核对必要差额，没有重做1061文件审计。
