# C10–C12 独立回应裁定

日期：2026-10-07。裁定对象是**协调撰稿代理**的 `author_responses/COORDINATOR_RESPONSE.md` 及两个独立更正文件，不是人工作者 Wenyu Huang 的回应或认可。本人先前的 `risk_evidence_first_pass.md` 保持冻结；本裁定不回写首轮，也不借其他审稿人的赞成代替证明。

**现行最终状态：本范围各项均 closed within scope。** 下文保留第一次裁定时的两项 open 编辑意见；文末 Revision 2 追加记录其修正和关闭，不应把历史 open 状态误读为当前阻塞。

## 逐条处置

| 项目 | 状态 | 独立裁定 |
|---|---|---|
| C10：指示 ReLU 等价与非迁移边界 | **closed，维持原范围** | 回应保留 one-hot 支持、互不重叠 0/1 单元、任意子集分裂、精确总体报告重拟合；独立新样本上的报告误差项也保留。复制出生只保持风险，单个无限制单元可拟合后验，大步长梯度反例只否定无条件下降。没有新增普通宽度、记忆、泛化、Shannon 熵效率或训练速度保证。全容量、至多预算和零最优处理仍以首轮已核对的正式定理为准；回应摘要不替代这些前提。 |
| C11：完整报告域归一化与绝对风险 | **closed，维持原范围** | 回应明确最大曲率覆盖整个报告区间的逆像。它区分了平坦 OPT 趋零、审查补充构造的某个兼容层级两项绝对成本趋零，以及“所有价格下界见证均必有微小绝对风险”这一并未证明的泛化。量词正确，没有由平坦分母趋零推出任意层级或任意错误报告风险趋零。 |
| RE-01：把有界性误称固定尺度 | **closed，指定替换有效** | 新句明确只是统一上界；继续乘 `0<λ≤1` 保持严格适当性、上界和全部价格。这恰好修正了首轮指出的解释错误，没有改动次数或比值定理。原件保留，更正版标为历史副本。 |
| C12：有限证据范围 | **closed，限本次列举的 Phase 8–10 与审查计算** | 回应正确区分历史执行收据、读入已存成本后的算术检查、新审查检查和独立科学重跑；浮点成本的精确分区枚举不是严格数值证书，凸化不是随机全局优化。以下 A-R02 是句子范围需再写明的编辑问题。 |
| RE-02：Phase 9 辅助渐近不对称收据 | **closed as qualification，历史证据缺口仍保留** | 回应承认收据 hash 对应研究笔记而不是最终附录，并承认未找到相邻专用 stdout 日志。直接 diff 中显示公式内容一致不能把最终文件变成 hash 一致，也不能产生独立重跑。故可关闭“不准确描述”的问题；不得宣称日志缺口已补齐或历史执行得到外部认证。 |

## 更正范围与旧文件保护核验

实际执行了独立只读核验，未重跑旧科学脚本：

1. 对 `qa/frozen_staging_manifest.json` 列出的 **486 个旧文件**逐一比较当前字节数与 SHA-256：**486/486 一致，零缺失、零改动**。结论范围就是该清单，不外推到未列出的桌面或远端文件。
2. `reviews/risk_evidence_first_pass.md` 当前 SHA-256 为 `f985c5c469c886d6e14545539d809dd3b0092f50bda19da5a5669a785446321e`，与 `qa/first_pass_freeze.json` 一致。
3. 原文完整待替换句仅出现一次。按字节检查，`corrections/PHASE8_DECISION_ZH_v2_1.md` **恰好等于**原文件加顶部版本提示及其空行，再将原第 42 行最后一句替换为勘误指定的新文字。没有其他正文变化。新文字位于更正版第 44 行。
4. 顶部版本提示明确其余内容保留 Phase 8 当时状态与建议，不代表 Phase 10 之后进度，因此没有把已过期的 Phase 8 研究路线重新包装为当前结果。勘误明确由研究协调代理提出，不表示 Wenyu Huang 亲自认可。

## 两处新增范围歧义：编辑项仍 open

**A-R01 / low / open：勘误中的风险趋零对象需说清。** `PHASE8_SCALE_ERRATUM_ZH.md` 的“后续 Phase 9/10 已显式说明绝对超额风险消失”省略了见证、归一化与平坦最优的限定。正确的独立文件表述应为：

> 后续 Phase 9/10 已显式给出归一化下界见证的平坦最优超额风险趋零界；这不表示任意层级或任意错误报告的超额风险都趋零。

协调回应正文已经正确区分量词，因此这不是新定理错误；但独立传播的勘误不应比回应宽。首轮补充的“存在一个兼容层级两项成本趋零”也不能改写成“所有兼容层级如此”。

**A-R02 / low / open：无训练声明需限定阶段。** 回应 C12 最后一句 “No experiments train a neural network” 在本段 Phase 8–10 范围内成立，若解读为整个历史项目则不成立：Phase 6 的训练代码和理论模型就在历史材料中。建议精确替换为：

> None of the listed Phase 8–10 computations or new audit-only checks trains a neural network; this statement does not describe the earlier Phase 6 training experiments.

这不是要求扩大实验、补训练或修改旧材料，只是防止跨阶段范围滑动。在以上限定下，没有发现新的实质数学过度解释。两项可通过仅修改新回应/勘误关闭；更正版正文的单句替换已经通过，无须另改。

## 本次审定版本

以下 hash 固定本次裁定所读版本；若新文件随后调整，应另加复核记录，不改首轮：

| 文件 | SHA-256 |
|---|---|
| `author_responses/COORDINATOR_RESPONSE.md` | `f269f4014528ca25a95096f1095d8a9cb9cae97a09568b525223a0724afe236e` |
| `corrections/PHASE8_SCALE_ERRATUM_ZH.md` | `0072bf2e26bf2dec89d8a5507b321125302ca5b987b7a5e65cac6a36f2542114` |
| `corrections/PHASE8_DECISION_ZH_v2_1.md` | `36a0e1eb7a9853a206a09daba6a98c6fb4ffee32d114633ce5d4fadf9b556ab5` |

本裁定只处置 C10–C12、RE-01/RE-02 与指定更正。C01–C09 的协调回应由相应审稿人裁定；本文件不提供全项目的正式验证、外部同行评审或历史优先权背书。

## Revision 2 复核追加：两项编辑问题 closed

协调代理收到上述两项范围提示后，保留原回应为 `author_responses/COORDINATOR_RESPONSE_v1.md`、原勘误为 `corrections/PHASE8_SCALE_ERRATUM_ZH_draft1.md`，并修改 canonical 文件。本人随后重新读取新文本、独立比较两组 diff，并重核旧文件清单。原 v1 / draft1 的 SHA-256 分别与上表初次审定版本完全一致；修改过程没有被覆盖。

- **A-R01：closed。** 现行勘误改为“后续 Phase 9/10 已显式说明其归一化下界见证的平坦最优超额风险趋零。”明确了归一化、特定下界见证与平坦最优三项范围，不再可能被当作任意报告或层级风险趋零的断言。勘误除此句外与 draft1 一致。
- **A-R02：closed。** 现行回应改为“None of the listed Phase 8–10 scientific computations or the new audit-only computations trains a neural network. This does not describe every earlier-phase experiment.”明确限定了无训练声明的适用阶段；不再涉及 Phase 6 的早期训练实验。回应 diff 只包含 revision 标题更新和该处范围修正。

现行版本摘要：

| 文件 | SHA-256 |
|---|---|
| `author_responses/COORDINATOR_RESPONSE.md` revision 2 | `e43fef1405ff7a93bf14be8c72195d7059a32776c2f10e0afbdcbb32754158eb` |
| `corrections/PHASE8_SCALE_ERRATUM_ZH.md` 修订稿 | `1f39d7bafb3734ac4bc305859f5f6ac962bc330b25b3de3bb47fa47564abda24` |

复核时 486 个冻结旧文件仍全部字节数/hash 一致，本人首轮仍与冻结 hash 一致；更正版历史正文 `PHASE8_DECISION_ZH_v2_1.md` 的 hash 也与上表一致，因此“只替换指定句子并加版本提示”的核验继续成立。

**最终处置：C10、C11、C12、RE-01、RE-02 及 A-R01、A-R02 均 closed within scope；没有本审稿范围内尚待更正的文字问题。** RE-02 所述历史缺少专用 stdout 收据是已明确披露的证据限制，并未被本次措辞修正消除；closed 不代表补做独立科学重跑、取得外部认证或修改任何旧科学结果。
