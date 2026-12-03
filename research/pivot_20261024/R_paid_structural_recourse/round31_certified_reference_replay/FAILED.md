# R31 首个可复现阻塞

实际运行冻结入口 `python3 -I -S -B run_batch.py BATCH_FREEZE_v1.json`，退出码 2，原文 `batch refused: Darwin parent footprint gate refused: kern_return=8`。失败发生在父进程准入，尚未分配 attempt、预留秒数或打开 A。没有失败样例可归因到规划、精度、验收或对照。重现该系统错误只需冻结入口或资源空探针。

独立的已编译子进程空探针保持同一把共享锁，只加载 Python 解释器和守卫，返回 78。内核对 96 MiB 整任务限额返回 8（KERN_NO_ACCESS）。空载的 24 MiB CPython 分配池有效，但不能限制池外本机映射。Darwin 普通 AS/RSS/DATA 限额不能建立有效内存硬门；对子进程申请 jetsam 参数成功后，读取／设置实际限额返回 EPERM，不能据此放行。

另外检查了本机已有 WASI CPython 的空载启动。3.13.11 的线性客体可定硬上限 24 MiB，Node 宿主空载高水位已达 112432 KiB；宿主和监督器的合计开销仍缺硬门。3.14.6 的原模块最低内存为 40 MiB，强压至 24 MiB 在空启动时越界。均无读入 A/B/C；这些是运行环境检查。依题面停在完整资源边界之前。

实现阶段有三项实际修订：监督器从 Darwin 首版加入 Linux 地址空间和矩阵／外部输入绑定，再补 Darwin 父进程硬门；对照程序补入自动断言 A 的非平凡 E、B 的轻点及 C 的所指定轨迹。旧字节和每项精确差异均随轮保留。无科学重试、错例替换或阈值修改。
