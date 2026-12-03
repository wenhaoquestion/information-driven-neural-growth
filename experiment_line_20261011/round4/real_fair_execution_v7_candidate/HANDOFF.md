# E22：三父目录准备修补移交

已完成 F24-OPEN01 的源码与契约准备，等待另行派发真实 F25 增量审查。F24 的 scoped HOLD 保持不变。

- v7 因 BASE 同目录绑定而建立：原 43 模块中 42 个逐字不变，唯一原源码变化为 policy 要求真实 F25 身份；新增 helper 只准备 outer_runs、runs、overhead 三个固定父目录。
- 协调顺序：真实准入与历史检查 → prepare → stage → verify 同一三目录身份 → 再验 authority/pins/history → 原 commit。沿用原三把锁并在各步骤释放，不嵌套。
- 独立预审后的 v2 精确命令夹具 6/6 通过。v1 重复环境赋值的偏差结果只作诊断，原件保留；两次实际夹具共收费 4 秒。
- 源映射 122+5=127，28230 B，含未来文件的保留字节为 3744457。资源按 E21 基线一次加两次行政调用，合计 85 provider calls；新增回执空间纳入既有48 MiB。
- 真实父目录、五份准入文件、host_inputs、intent、once、ACTIVE、claim/slot/attempt 均未创建，目标执行为0。原20次仍为1次永久消耗失败与19次未执行；Full R1不可恢复。

最终内部复核：review/E22_FINAL_DELTA_REVIEW.json。完整绑定、账本和边界见 SOURCE_MANIFEST.json、RUNTIME_SPEC_TEMPLATE.json、RESOURCE_ENVELOPE.json、COMMAND_LEDGER.json、CLOSURE.json。最终发布命令由其唯一外部真实回执结算，未用预算全部退役；不得自行继续或将本移交视为 F25/目标准入。
