# E25：数值子进程 cwd 接口修复（仅源代码增量）

E24 的真实错误是 configure_worker 要求 aggregate/session，而 Supervisor 的 Popen 未传 cwd。补丁只改 attempts.py 和 real_driver.py：调用方计算一次 numeric_cwd，供原始严格守卫和 spawn 共用；spawn 经 _spawn_once 将同一 cwd 显式传入 Popen。argv、environment、ADAPTER_ATTEMPT_FD、继承进程组以及单次启动检查均保持原代码。

delta/ 中仅保存两个修改后的完整源文件，spawn_cwd.patch 给出对不可变 v8 原件的差异。它们是待独立验收、待未来明确集成的增量，并非新的可执行运行根；没有复制整条运行链，也没有改动 v8 或 E24 的任何文件。

目录生命周期沿用已有 Supervisor.reserve：_inside/_path 检查路径和符号链接，_mkdir 创建 session 及 trials，然后才启动子进程。本修复没有再创建、解析或放宽目录。cwd=None 默认值保留通用调用接口原先的行为；真实调用方现在显式提供已配置的路径，原始严格守卫仍会拒绝 None。

唯一规划的非学习回归夹具包含 baseline 与 patched 两个事先冻结的分支，每个执行一次。它抽取哈希绑定的实际 caller AST、Supervisor 方法和原始 configure_worker 守卫，在明确假的 stdlib 上下文中运行。baseline 必须在创建子进程前重现 cwd=None 拒绝；patched 只允许一个无害的字面量子程序验证 cwd、FIFO handoff、PGID 和 isolated/no-site 设置。两个分支都核对同一假 Supervisor 不能再次启动。

整个 main、真实 reserve、load_admission、科学导入和数据访问均不执行。假的 _live、内存 start 记录、固定 nonce 和未初始化的 BoundedTree 身份是明确的夹具替身，不能证明真实授权、保留树的容量约束或完整导入拓扑；真实 reserve 的目录生命周期仅静态检查。没有 sys.path 注入。夹具结果需要先有独立事前审查，再由实际回执证明，不能替代生产或科学验收。

F26 的历史批准原件保留，同时绑定 F27/F26_REVIEW_ERRATUM.json：原先漏查了相连的 spawn 实参与守卫，不以“不保证运行成功”掩盖这一具体审查遗漏。

本任务没有目标配额，不恢复种子 20114300 的两次已消费失败，也不创建任何新槽位或运行授权。剩余原请求均维持 HOLD；科学规则、120 epochs、25 检查点、数值见证与完整读回没有改变。
