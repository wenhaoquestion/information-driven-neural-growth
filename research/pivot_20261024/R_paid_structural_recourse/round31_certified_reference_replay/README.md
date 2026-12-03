# R31 本地复现

当前入口与冻结对照见 BATCH_FREEZE_v2.json。v1 保存首次真实调用时的绑定，受审核的原源码字节保存在 REVIEW_INPUT_BASELINES.json。三份源是 A.json、B.json、C.json。当前宿主在放行第一条科学命令前拒绝了内存硬门，详情见 RESULT_ZH.md 与 GATE_PROBE_RECEIPT.json。请从项目原有共享锁和完整台账启动；仅复制本轮目录会丢掉锁、活跃暂停及剩余额度。

## 整批入口

从项目根进入本轮，以下是当前冻结的完整入口。它在本机以退出码 2 报父进程内存门被拒绝。

~~~sh
cd research/pivot_20261024/R_paid_structural_recourse/round31_certified_reference_replay
python3 -I -S -B run_batch.py BATCH_FREEZE_v2.json
~~~

在获准的本地 Linux 环境（现有 CPython ≥3.11）、与原工程共享**同一把可用互斥锁、同一份 runs/ 及实时 STOP/控制**时，先将已有冻结包绑定到该宿主的解释器及原预算凭据，再运行。以下两行是未在 Linux 实测的复现入口。复核原预算、挂载支持跨进程 flock 和手上最新授权是启用这一入口的前提。本次没有复制项目到另一台机器。

~~~sh
python3 -I -S -B bind_linux_host.py BATCH_FREEZE_linux.json
python3 -I -S -B run_batch.py BATCH_FREEZE_linux.json
~~~

bind_linux_host.py 保留原宿主路径，记录 Linux 的解释器、原预算文件、启动命令、锁和 STOP 的实际路径，逐字节比对原科学代码、输入、阈值与历史预算证据。新文件排他创建。其 workspace 路径按真实项目目录定位，可置于同一项目的不同挂载点。既有 runs/attemptNNN 的回执、缺失回执的整次预留继续占用原预算。旧冻结包列出的本机 Mach-O 文件可作为字节见证随原项目保留；Linux 工作进程执行自己的原生受限 CPython。

## 科学接口与产物

下列是传给锁内单个工作进程的参数形状，逐项实际参数已经写入冻结包。请使用整批入口运行本轮实例。

| 入口 | 参数 | 用途 |
|---|---|---|
| planner.py | INPUT CERT | 从原输入生成新的可传递 JSON 证书，含候选计数 |
| verify.py | INPUT CERT | 独立重建原分母、事件和总账；验收 JSON 写 stdout，拒绝位置写 stderr |
| controls.py c-log | C_INPUT CERT | 写出指定的 C 往返控制 |
| controls.py compare | INPUT CERT VERIFIED_JSON | 枚举原非连续分区，逐容量、逐提交和冻结行为核对 |
| controls.py faults | C_INPUT C_CERT OUTDIR | 各从合格 C 证书生成一份单字段变更 |

每次已放行批次使用新的 runs/attemptNNN，含 reservation.json、receipt.json、命令 stdout/stderr、三个证书、验收报告和分母对照，三份故障证书在 faults/。程序不会重用已有证书文件。精度、舍入方向、真实比值表达式和界见 METHOD_ZH.md。冻结的单条诊断与预期退出码均可从 BATCH_FREEZE_v2.json 的 commands 读取。

## 资源与重建

Linux 父进程设置并读回 32 MiB 地址空间软上限，确认已映射总量可容纳。仅 fork 出的单一子进程可把自己限制设至最多 96 MiB，再 exec 受限的原生解释器，工作进程复查。Darwin 路径先申请父硬门，再通过已构建的 resource_pool 为子申请整任务 footprint 限额及 24 MiB CPython 分配池。申请失败立即返回。两路均另记父、子各自的 RSS 高水位及其和。每条命令前读 STOP/暂停，持同一 TRAINING.lock，子继承锁并自带剩余墙钟闹钟，单线程科学程序临近 25 秒截止即停；最多预留每批 30 秒、三批，缺回执保守全额收费。已知超时按完整实际墙钟纳入累计并关闭本轮重试，旧回执中的超时也会被拒绝。每输出文件 1 MiB，启动前检查剩余产物空间。保留字节最终按清单另核。

BUILD_RECEIPT.json 保存本机编译器的实际 argv、Python 版本、退出码和二进制摘要。以下是功能相同的构建命令；为保留已绑定文件，重建示例使用新的输出名。GATE_PROBE_BINDING.json 给出本机仅检查内存门的原始命令。

~~~sh
cc -std=c11 -O2 $(python3-config --includes) resource_pool.c -o resource_pool.rebuilt $(python3-config --embed --ldflags)
~~~
