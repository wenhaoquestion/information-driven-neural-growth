# E16 实际单次运行：训练前启动失败

原槽 `FAIR01/main/20114300/screened/attempt01` 已进入 target phase，并留下 consumed CLAIM。唯一一次启动返回1；不重试、不换名、不改冻结源码。

实际 traceback 为 `ModuleNotFoundError: No module named 'codec_bounds'`。在 `-I -S -B` 隔离启动中，bootstrap 先手工加载基础守卫，再加载 `runtime_contract.py`；该文件第6行新增的 `codec_bounds` 导入无法通过当前 PathFinder 搜索路径发现。失败发生在 outer 第157行 bootstrap，早于第191行 fork。源码/批准核对通过不代表这个启动集成路径已经通过：准备阶段的纯元数据准入核对插入了项目导入路径，没有执行完整隔离启动链。测试和审查的历史通过结果保留，同时记录这一真实遗漏。

包装器记录目标外部时间0.108852958秒，按既定 ceil(elapsed)+1 计2命令秒。outer直接子进程已回收；核对时已知包装器和子进程PID均不存在。不过未生成 outer RECEIPT，缺少独立会话清理证明，故共享 PHASE 原样保留 `target_failed_unknown`，不把它升级为清理成功。

没有进入训练，实际到达的epoch/checkpoint均为0；没有 observer/worker/audit结果、完整数值见证、模型导出或返回检查点。预测质量、返回宽度和总成本优势均无结果，不能记成零或据此评价算法。官方测试与保存测试预测未读取。原生导入、系统内部I/O和推理调度中未观测成本仍为unknown。

`results/ACTUAL_RESULT.json` 汇集真实结果、缺失项和限制；TARGET_LEASE、TARGET_PHASE、TARGET_CLAIM为实际权威文件的逐字副本，TARGET_STDERR来自实际工具输出。最终 HANDOFF/CLOSURE/MANIFEST 冻结失败证据和全部历史。本E16单次执行阶段结束，后续仅等待独立失败/清理验收；原槽不可重新开放。

首次最终封存因把已有整数目标计数误当列表而失败；部分交接产物与失败脚本已保存在 `preparation/STAGE2/failed_publication01/` 并计费。修复仅涉及状态与交接元数据，目标没有再次执行。
