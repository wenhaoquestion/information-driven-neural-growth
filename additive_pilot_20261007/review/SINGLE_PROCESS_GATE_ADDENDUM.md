# 单进程确认入口补充复核

2026-10-07。此补充仅更新 `STATISTICAL_REVIEW_AND_GATE.md` 中确认外围入口的描述和版本；原总体、置信性、局部 oracle 与功效证明保持原审查记录。未重跑数学检查、未调用 RNG、未抽样。

**补充 gate：通过。** 当前 `confirm_once.py` 在单进程内调用 `infer_confirmation.run_files(counts_path, output_path)`，符合冻结资源协议。

只读核查确认：

- RNG 创建之前核验固定候选参数、种子`2026100723`、总标签数`10^6`以及功效证书全部 source SHA-256；失败即退出。
- `O_EXCL` 独占锁在 RNG 之前建立，保留一次尝试约束。
- 模拟端只将`candidate/counts/public_p/m`写入公共JSON；`run_files`只从该JSON读取推断输入。
- `run_inference`只允许上述四个字段，不读`CONFIRMATION_REFERENCE.json`，不接收reference posterior；同进程修改保留了函数输入边界。
- 无子进程调用；runtime记录单进程峰值内存与实际代码hash。

当前外围版本与 `PRE_CONFIRMATION_VALIDATION.json` 完全一致：

| 文件 | SHA-256 |
|---|---|
| `confirm_once.py` | `649f85362ae35cf14310074e319af6e486037dd6025a4dc63a0c2b097a98fbf7` |
| `infer_confirmation.py` | `bf97ae09de154bba5a5f1b9696ec30610d07f405ead7296a473f03eac0066afb` |
| `CONFIRMATION_REFERENCE.json` | `2c5317d09246222b16ae657e99a73aa2a37d25b00bce9ba2ed411e5cf6d6d661` |

当前功效证书引用的数学源hash也仍一致。机器可读记录为 `SINGLE_PROCESS_GATE_ADDENDUM.json`。负责人可继续既有授权内的一次确认；本补充不新增用户授权，不允许挑选种子重跑。
