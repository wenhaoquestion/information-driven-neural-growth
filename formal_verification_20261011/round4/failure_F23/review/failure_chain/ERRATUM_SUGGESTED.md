# F23 启动链审查勘误建议

实际 E16 原槽失败发生在训练前：`outer.py:157 → bootstrap_verified.py:124/_load:68 → runtime_contract.py:6`，异常为 `ModuleNotFoundError: No module named codec_bounds`。真实 stderr、退出码 1 和一次消费 CLAIM 一致。`codec_bounds.py` 文件存在且匹配冻结 SHA；失败是隔离导入链的可发现性缺口。

`bootstrap_verified.py:119–124` 手动加载 bounded_events、verified_imports、startup_env，随后执行 runtime_contract。`VerifiedFinder.find_spec` 在第58行先让 PathFinder 搜索，找不到即在第59–60行返回；第70–85行只注册 meta_path finder，并未加入项目搜索路径或按绑定文件直接解析模块。实际 `-I -S -B` 调用因此在新导入 codec_bounds 时失败。历史完整 sys.path/module-cache 快照缺失，此解释基于真实调用、源码和栈，没有重演启动。

F22 把 `independent_executable_pass` 设为 true，并以 23 项源码增量及环境审查支持 exact execution 准入；本次结果暴露其未闭合“准确隔离启动中全部项目传递导入可发现”的审查义务。保留 F22 与 HB03 原批准及哈希，附加本勘误；当前不能复用该准入。不要把资源边界算术通过改写成启动链已跑通。

后续 Stage2 的 `admission_check.py:4` 明确先 `sys.path.insert(0, str(BASE))`，第5行才导入 runtime_contract。它确实检查了文档、源码和环境，却改变了本次故障所涉及的导入条件，未调用实际 outer/bootstrap 链。该预检发生在 F22 之后，不能误写成 F22 已执行的测试。F22 最终 30 项 fixture 的已有声明仅覆盖变更 guard，历史 57 次中的 2 次失败仍保留；它们没有覆盖真实启动拓扑。HB03 的 465 项元数据/哈希/回执检查也不能补成这一覆盖。

异常在 outer 第165行 try 主体之前抛出，因此后续第191行 fork、coordinator/observer/learner/audit 未到达。这是有固定 Python/stdlib/native 合作性信任边界的项目源码前缀结论。外部 command_lease 第260行已经实际 Popen 创建 PID 73047，该直接子进程已 reap；不能声称全流程没有 spawn。缺失 outer RECEIPT、session_clearance=false 和 target_failed_unknown 必须保留，当前 PID 缺席或新非训练 gate 均不能补造历史 OS 级清理证明。

stdlib 导入链可到达 importlib.resources → tempfile → random。random 的模块级实例初始化及 after-fork 回调注册可能发生；注册回调不等于 fork。可以说没有进入科学/模型 RNG，不可泛称零 RNG 初始化。原生加载、历史 I/O 与外部推理成本未知，不记零。

本子审查只读源码文本和证据并哈希，未运行项目模块、启动器、probe、fixture、NumPy、模型、数据或编译。准确源码与证据 SHA、行号和成本回执引用见 FAILURE_CHAIN_REVIEW.json、EVIDENCE_PINS.json、PREFIX_PIN_CHECKS.json。自身收尾时一次错误使用回执 task_id 字段的 KeyError 已保留并计费；真实字段 task 绑定正确任务，不是 gate 缺陷。
