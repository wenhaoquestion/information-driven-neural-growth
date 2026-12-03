# M101 唯一非作者正式复核首报

任务：P09-M101-MAP-PRESERVING-EIGHT-CELL-MERGE。复核者：unique_review。

结论标签：PASS_strict_partial_M101_multi_edge_merge_prices_and_original_entropy_payment_full_target_open。

结论：通过本轮所陈述的严格部分结果及其适用范围。多条同色邻边共享尾预算、两个原参数子域、原行内部熵支付条件、定量熵亏与真正负族的必要条件成立；整原 D8 上的普适 POSITIVE、真实 D* 全菜单 NEGATIVE、D* 非空／空性均未解决。本报告不宣布协调接收，也不将本接口结果外推为一般 O(TB)、任意七端或全链负端。

本轮首次且唯一正式非作者复核为1次，实际首报版本为1版。本人未参与 M101 作者推导；root、finite_gate、schedule 为共同作者，作者交叉核算不计正式复核。未委派其他审稿者，未正式重审旧轮。首次写定本件后立即保存真实同字节、不同 inode 的独立原件 review_report_original.md；无待修，不另造“初始”报告。

| 正式意见分类 | 数量 |
|---|---:|
| 科学阻断／科学必改 | 0 |
| 存证形式必改 | 0 |
| 范围／措辞必改 | 0 |
| 显示／排版必改 | 0 |
| 可选修改意见 | 0 |
| 正式科学修正 | 0 |
| 正式形式修正 | 0 |
| 正式范围／措辞修正 | 0 |
| 正式显示／排版修正 | 0 |
| 复核报告自校修正 | 0 |
| 尚待修复事项 | 0 |

## 1. 控制、版本及实际审查边界

先读取本轮 QUESTION、DISPATCH、DISPATCH_MESSAGE、PROTOCOL、RULES_FROZEN 与 INPUT_FREEZE；五输入实际摘要和长度全部符合首稿前冻结记录。读取 activated RESUME14、迁移、CONTINUE165，并检查 live STOP／PAUSE。首报落盘前后到 CONTINUE166，已完整读取；它保持 M101 原题，不重派本轮，不授权本复核介入 R61。把它作为额外轮外控制绑定，原 SOURCE_BINDINGS 和作者基线均未修改。报告写定前未发现更新暂停或 live STOP。

完整阅读主证明、两篇作者附稿、结果、失败说明、成本和真实首稿／发展／首次全文历史；对指定旧源只核其已接收结论、输入与输出适用范围。M100 新接收文件与其主稿、摘要、失败、成本及唯一报告版本一致；M96 桥只在同一实际粗端、同次原行选色和同一实际七端上使用。M97 固定 F0…F7 八行与本轮冻结问题逐字一致。M84 仅提供原菜单、相邻价与原链定义。旧数学不再作第二次正式审查。

实际逐路径读取并计算29件当前作者材料、29件原始副本、基线本身及15个原轮外来源；后到控制另1件。共75个不同实际路径，其中本地59、轮外16。29组副本均逐字相等、不同 inode、不是符号链接；不是仅接受摘要声明。基线 current／original 两映射完全一致，送审后修改列表为空。表中每个哈希均取自实际文件字节。

## 2. 原对象、全菜单与全部风险

原源仍是 N≥9、具名不可分正有理质量、声明 γ、四坐标闭后验；原 H、全部非连续确定性 at-most U_k、全部原 t_k 及 T、联合 G 均不变。BH<v<B²H、U7>v/B≥U8、U_(N−1)>0 保证所用原分母为正。未把实际最小胞质量改写为新的源 γ，没有重归一化色组，也没有把聚合胞当新不可分原子。

M8 的合格八端、全部合法胞 MAP、全部同所选色整胞对均保留。原 flat 八端由 U8<U7 被迫恰八个非空胞，T≥1 使它确属合格菜单；因此正向选它给 M8 上界合法，却不缩减原极小菜单，也不生成全菜单下界。至多四种所选颜色保证同色对存在。MAP 并列允许各合法选择；同色合并保留该合法色与原错配集合 Q，其余六胞和全部内部熵保留。

在原 D* 中调用已接收的 S=T+G≥2、B>4S≥8、U7<BH/4、U7>SU8 及 U8/(BH)<1/(4S)。这些都是同一源后果，不是独立可调标量。对任一合格八端及其同色合并七端，M100 的 Xi<(7/8)B²R≤(7/8)TBv 对同次 G 极小粗端统一适用；它只支付来源，不能反向把合并风险免费化。

## 3. 多边尾量、零端点与真实见证

对固定八端和固定合法胞选色，h 个非空色组给 k=8−h≥4 条组内相邻质量边。每个胞最多作为一条边的较小端，即便它还可作另一边的较大端，也没有再次领取该小端尾量。因此

\[
D=\sum_e d_e\le\sum_{A\in F}M(A)(1-\max p_A)
\le R(F)/(2\ln2).
\]

这里完整 R(F) 是同一个八端的风险；四后验熵与 MAP 错率界没有被误限定为纯二元源。固定权尾量不与其他八端或其他原选色拼合。

若某个 \(\ell_e=\ln(b_e/a_e)=0\)，该实际整对直接满足完整风险≤9R/4。若所有间隙为正，令 \(q=\min_e d_e\ell_e\)，则 \(q\sum_e1/\ell_e\le D\)，再由 Cauchy 得
\(q\le D\sum_e\ell_e/k^2\)。允许 d_e=0，此时 q=0，不对零尾量作除法。达到 q 的同一实际合对支付完整 \(R(E)\le9R/4+q\)；9R/4 保留其他六胞及所有内部风险，不只是合并增量。

在 D* 内旧 F5 失败确已排除零间隙或纯小端：9R/4≤9TU8/4<TBH，并且同色来源预算足够，故同一实际七端会触发 F5。主稿另列零间隙分支，作者预算稿在严格 D* 分支采用正间隙和正尾量，两者兼容。所有排序和极小值只是解析存在论证，没有执行原对、端态或源实例枚举。

## 4. 两个质量界、常数及同一原链

若每胞质量≥μ，所有组最大胞互不交且总质量≤1。组内对数望远镜与对数凹性给
\(\sum_e\ell_e\le h\ln[1/(h\mu)]\)。单胞色组实际间隙为零，仍满足宽上界。对
\(f(x)=x\ln[1/(x\mu)]/(8-x)^2\)，导数符号是
\((8+x)\ln[1/(x\mu)]-(8-x)\)；在1≤x≤4及ln[1/(4μ)]≥1时严格为正。故 h≤4 的全范围确可用 h=4 上界，缺标签没有漏掉。

取 μ=γ、R=U8，D* 中适用条件成立，得到

\[
M_8\le\frac{U_8}{BH}
 \left[\frac94+\frac{B^2-1-\ln4}{8\ln2}\right]
 <\frac9{16S}+\frac{3B^2}{64S}.
\]

最后使用同源 U8/(BH)<1/(4S)、ln2>2/3，并去除负常数，方向正确。B≤9S 时，S≥2 使第一项≤9S/64；总界为63S/16<4S。该子域可与 D* 的必要 B>4S 相容，但证明没有认证该交集非空。整 D8 源若先触发旧固定出口则直接走旧链，否则使用此 M8 见证；这是正确的析取覆盖。

F3 失败使每一个原 flat 八端的每胞实际质量>2U8。M100 的已接收 U8 绝对上限确保 μ=2U8 时所需对数>1，故第二上界

\[
M_8\le\frac{U_8}{BH}
 \left[\frac94+\frac{\ln(1/(8U_8))}{8\ln2}\right]
 <\frac9{16S}+\frac{\ln(1/(8U_8))}{32\ln2\,S}
\]

成立。预算附稿将第一个≤加强为<也有依据：所有组的最小胞均严格大于 μ，且 D* 内相关尾量与间隙为正。若对数≤32ln2 S²，得到 M8<73S/64<2S。不能把该对数子域当成 D* 的普遍性质。

对这两个见证，M96 桥的同一个 P、同一个 E 可取 A=G、λ=7T/8、ρ≤CS，给

\[
\tau_N\le B[29G+24+(21/8)T+5CS]\le(41+5C)BS.
\]

29G+(21/8)T≤29S、24≤12S 分别合法。C=4、2 对应61、51；合旧出口统一64。两预算不会各自选一个不兼容的七端，因为来源界对任意被选同色合并都统一成立。所有原层、完整 T 和后缀由已接收桥保留；N=9 末层确为8，只用原 t2…t7，不借第九层或虚拟 t8。没有由 B(T+G) 自动推出 O(TB)。

## 5. 原 H 支付、量化亏量与冷行范围

小端 A 的 \(H_A=\sum_{i\in A}m_i h(p_i)\) 是原行内部熵，而
\(d_A=\sum_{i\in A}m_i[1-p_i(c)]\) 使用同次实际聚合所选色。除非每行同次也选 c 为原 MAP，不能把 d_A 改写为原 MAP 错率和。主稿、附稿及已澄清摘要均保持这一区别。

a≥γ、b≤1 给 ln(b/a)≤B²−1。若 H_A≥Bd_A，则同一个七端完整风险满足
\(R(E)\le9R/4+BH_A\)。D* 中

\[
R(E)/(BH)<1+9T/(16S)<25/16<S.
\]

G≥1 和 S≥2 保证最后两个比较。原源条件 C=1 的桥为46BS，与旧出口仍统一64。该价格不必≤T，因此不能单凭 D* 断言条件见证不存在或冻结 F5 已触发；足够 T≥25/16 或真正高 M8 分支才可作相应排除。这一范围在当前所有交付中已准确限定，不是本次发现的待修错误。

若小端全部原行同原色 c 且 e_i≤e^(−B)，二元粗化给 h(p_i)≥e_i ln(1/e_i)≥Be_i；e_i=0 取连续值0。于是确有 H_A≥Bd_A。不同原色冷行混合不满足这一自动推论，含一条冷行的混合胞也不能称全冷小端。固定 θ>0 的变体给 θ^(-1)+9T/(16S)，其常数依赖 θ，不把可趋零的源参数伪作绝对常数。

对真实 \(D_A=[d_A-H_A/B]_+\)，将 \((1-B^{-2})H_A/H\) 宽付为 H_A/H，得到附稿逐对价格式。全部合格端、选色及合法定向的菜单有限，辅助 D_min 可取最小；在达到 D_min 的同一个候选上给

\[
M_8<25/16+(B-B^{-1})D_{\min}/H.
\]

这不重定义 M8，也没有把不同对的内部熵和亏量混拼。高 M8>25/16 时每个可选小端须 H_A<Bd_A；真正负族还迫 BD_min/[H(T+G)]→∞。逐行正部上界来自正部次可加性，方向正确。

N=9 的额外定位仅调用已接收 F2 失败结构：四个互异原色冷行、四暖行、一基本池行。实际八胞由一两行胞加七单行胞组成，故至少两条冷行仍单列。再加 M8>25/16，或 T≥25/16 时，每个单列冷行若存在可选同色另胞，必须比它严格更重；相等时可取冷行为小端，也会给条件证书。没有同色另胞时该比较为空。上述附加前提不可删，不能外推到一般 N 或含冷行的两行混合胞。当前稿保留全部前提。

## 6. 负端必要条件与未完成部分

由两个真实 M8 上界，如果未来存在真实 D* 族且 M8/S→∞，则必有 B/S→∞ 及 ln[1/(8U8)]/S²→∞。重排的精确常数
\(B^2>(64/3)SM_8-12\) 和
\(\ln(1/(8U_8))>32\ln2\,SM_8-18\ln2\)
正确。它们是完整菜单极小的必要条件，不是独立标量可实现性或真实负族证书。

t6、t7 的最优边可使用不同七端；它们各自≤T不证明共同低费八端存在。交叉细分可能超八胞，风险单调下降也不自动满足 R(F)≤TU8。G 极小的可行性含合法互异 MAP 与同次原行选择，不能借作自由 flat 极小性；同父正确核最多给 I≤Gv，缺少支付 v/(BH) 与恢复尾行的统一控制。两作者稿把这些留下作为未闭路线，没有冒称独立 R2 定理或全源结论。

M100 九行族仍是已 F0 覆盖的对照，未改名为 D* 负族。没有证明本轮 D* 非空，也没有证明其为空。即使未来 M8 接口负端成立，它仍不推出任意七端、选择修复或原完整链发散。原全域 POSITIVE、真实全菜单 NEGATIVE 均保持开放，符合冻结允许的严格部分交付。

## 7. 真实历史、差异与执行成本

3份首稿、3份中间发展稿及各自两段发展差异全部核验，共6份 development diff。6件首次全文／交付件与五冻结角色分开：THEORY、两附稿、RESULT、FAILED、COSTS；PROTOCOL／RULES_FROZEN 不倒算为发展稿。首次全文实际路径映射已核，source 的首次完整字节是 merge_source_before_scope.md，RESULT 对应 RESULT_before_scope.md。

6份发展 diff 和2份 scope diff 均由实际前后字节及原历史 from/to 标签精确重建相等。特别 merge_source_development_to_first_full.diff 的历史 target 标签是 merge_source_note.md，其实际对应 after 字节现存 merge_source_before_scope.md；没有错用当前 scope 后版本或清洗历史。两个 scope 差异只补 D* 适用域及同批真实历史，数学公式未改。

审前历史准确分类为：首次全文后1批范围澄清2处，source 伴随历史更新1处；科学纠错0、科学加强0、成本修正0、显示修正0、独立行政修订0。finite_gate 早期消息的九行冷胞范围过推在发展阶段修正1项，真实发展记录保留；不把它记成首次全文后或正式审中错误，也不假称其写入过首稿。作者工具／路径事件按成本记录保留，非科学运行。

本次复核仅作符号推导、文本读取、文件哈希及精确差异重建。一次只读行政校验脚本有多余方括号，在 Python 解析阶段被拒绝；未执行脚本主体、未写文件、未产生科学运行，修正该命令后校验通过。它不是作者改稿、正式意见修正、报告自校或科学失败，单列为复核行政调用重试1次。

科学数值、源实例风险/PAVA/DP/切口/路径执行、科学枚举、扫描、采样、模拟、训练、外检全部0；安装、付费、上传0。未新建或操作原生聊天、未自派后继、未写旧轮／控制／R60／R61。证明中排序与极小存在不构成免费算法；读源、获取后验、评价／拒绝、候选选择、精度、路由、日志、存储及实施成本仍另计。本报告不认证外部原创性、项目数学终审或实际网络质量／规模／墙钟／总成本。

## 8. 逐路径实际 SHA-256 绑定

路径均相对本轮目录。归档正文的相对引用仍按其原轮目录语义理解，不改副本字节。以下共75行，路径互不重复且对应75个不同实际文件；不把本报告或其副本列为自身输入。

### 本地59项：当前29、原始独立副本29、基线1

| 路径 | 摘要 |
|---|---|
| `COSTS.md` | `fdd3e09140f78199c8f6dde26d6b4f7c6b601b26ee45b818bd1bf512211306d7` |
| `DISPATCH.json` | `daf1019a5803beeea70edcbfb8832deb046099164162131f614b00948ce47726` |
| `DISPATCH_MESSAGE.md` | `b9e673d58ace54ff98b029ce7c57824c4d3ccb9691e2757010b1a45ff4799e78` |
| `FAILED.md` | `7ae61990249f9072af51a167c34f1aa7bf26a99978573faa20c858180c1f5491` |
| `INPUT_FREEZE.json` | `948b599df2abc11bc537721f2310c164de03e5ceb6d4edec8dd2e5e4aa4e0804` |
| `PROTOCOL.md` | `08794deee1e388873a0a3c48a0ed9d52dc407f4292af793a173a98704c05abbc` |
| `QUESTION.md` | `e8d15d0bfe08776562e5ff342699d54d3b2cd4a53773e0744c11630d416fceab` |
| `RESULT_ZH.md` | `56b66e267169f4afbdd7dd769bf94608d31374225a44e215a09564337440baa7` |
| `RESULT_before_scope.md` | `d3e71948658a6569381980058a56467dff9dd7761ffa281253358c32fc328f0f` |
| `RESULT_scope.diff` | `314ed3195ed86075d4b3f95979076dff97b17711727e75591b4fb75e2afcf41b` |
| `RULES_FROZEN.md` | `ceb8939e74cc0be970112d6119c52c7a47d6e069c0d1704450a707635a1188ff` |
| `SOURCE_BINDINGS.json` | `c6f68e6757a99f2e1b4909cb2f3734ec6a187ad5ec1d41190f4c32a767561b97` |
| `THEORY.md` | `4957ea9d3036148d10e44bbc4c2291ea2ce07b5190639211c90546b18bdbd3fb` |
| `THEORY_development.md` | `82a0cce46ebb710ead9fb6aa087d799950837032b1f6f9243f746a63891137f0` |
| `THEORY_first_draft.md` | `bc4fd221ad9d9bb5c40804450673240b4619b8c8f90904dcce57393bfa173516` |
| `development_THEORY_stage1.diff` | `0fbb91b4506becb609cb4d39d17516fbae29c27d93ae31b330e303f8167c0657` |
| `development_THEORY_stage2.diff` | `7561510b85723a1847468a27d93ac62825801576407a91845a7285cf33c1467f` |
| `merge_budget_development.md` | `629de6153994c318a91662f6a1e485c5c3d65b6736ddb2082bef1e650fb6a9cd` |
| `merge_budget_development_to_first_full.diff` | `cf68efd1c298cfa29c83126bd2d3a4435450f2988c6fc768aabe5b9cfcd2a308` |
| `merge_budget_first_draft.md` | `756f80b815809d205d124d6ee8bfc10e85a6235c49c197248237403ba26a159c` |
| `merge_budget_first_to_development.diff` | `ad77bdff5b4615df5eb6f4ceda966c00543ac86089152a9a13ffbd3383a38edc` |
| `merge_budget_note.md` | `b15de2e1a9c55ad7347e282b381abdc044a04ea8cacdef1856b50def03fc6345` |
| `merge_source_before_scope.md` | `d4ac263d01ce93bd569ce643a0a49ef2a7238ae84fc918be27b04b660bedc66f` |
| `merge_source_development.md` | `63a9a13ad779a4715d31d42ce0fa2c81d5a698844ccf7f73394c7177e0d0dc51` |
| `merge_source_development_to_first_full.diff` | `b7cf8cd38ecd649de5fdb94c3faf0b63aeaca141aef0ccb88ccf66538fb5f993` |
| `merge_source_first_draft.md` | `72155b57b742f52b5375a50e9b14966c915a878aab2509d6b330475d1cd3ab48` |
| `merge_source_first_to_development.diff` | `452993171fda16737acbd3106f800dbd57aa5c1826ffeea2e4e2fff60e26cad4` |
| `merge_source_note.md` | `c055314c3bcfa59669d1a7ae43059936d56fab8539ad7378dafd53b46270dc11` |
| `merge_source_scope.diff` | `5d14923cf9386cce4d39c8075463fa725aee60eb1f6b1e5aec663d57615f1d06` |
| `original_baseline/COSTS.md` | `fdd3e09140f78199c8f6dde26d6b4f7c6b601b26ee45b818bd1bf512211306d7` |
| `original_baseline/DISPATCH.json` | `daf1019a5803beeea70edcbfb8832deb046099164162131f614b00948ce47726` |
| `original_baseline/DISPATCH_MESSAGE.md` | `b9e673d58ace54ff98b029ce7c57824c4d3ccb9691e2757010b1a45ff4799e78` |
| `original_baseline/FAILED.md` | `7ae61990249f9072af51a167c34f1aa7bf26a99978573faa20c858180c1f5491` |
| `original_baseline/INPUT_FREEZE.json` | `948b599df2abc11bc537721f2310c164de03e5ceb6d4edec8dd2e5e4aa4e0804` |
| `original_baseline/PROTOCOL.md` | `08794deee1e388873a0a3c48a0ed9d52dc407f4292af793a173a98704c05abbc` |
| `original_baseline/QUESTION.md` | `e8d15d0bfe08776562e5ff342699d54d3b2cd4a53773e0744c11630d416fceab` |
| `original_baseline/RESULT_ZH.md` | `56b66e267169f4afbdd7dd769bf94608d31374225a44e215a09564337440baa7` |
| `original_baseline/RESULT_before_scope.md` | `d3e71948658a6569381980058a56467dff9dd7761ffa281253358c32fc328f0f` |
| `original_baseline/RESULT_scope.diff` | `314ed3195ed86075d4b3f95979076dff97b17711727e75591b4fb75e2afcf41b` |
| `original_baseline/RULES_FROZEN.md` | `ceb8939e74cc0be970112d6119c52c7a47d6e069c0d1704450a707635a1188ff` |
| `original_baseline/SOURCE_BINDINGS.json` | `c6f68e6757a99f2e1b4909cb2f3734ec6a187ad5ec1d41190f4c32a767561b97` |
| `original_baseline/THEORY.md` | `4957ea9d3036148d10e44bbc4c2291ea2ce07b5190639211c90546b18bdbd3fb` |
| `original_baseline/THEORY_development.md` | `82a0cce46ebb710ead9fb6aa087d799950837032b1f6f9243f746a63891137f0` |
| `original_baseline/THEORY_first_draft.md` | `bc4fd221ad9d9bb5c40804450673240b4619b8c8f90904dcce57393bfa173516` |
| `original_baseline/development_THEORY_stage1.diff` | `0fbb91b4506becb609cb4d39d17516fbae29c27d93ae31b330e303f8167c0657` |
| `original_baseline/development_THEORY_stage2.diff` | `7561510b85723a1847468a27d93ac62825801576407a91845a7285cf33c1467f` |
| `original_baseline/merge_budget_development.md` | `629de6153994c318a91662f6a1e485c5c3d65b6736ddb2082bef1e650fb6a9cd` |
| `original_baseline/merge_budget_development_to_first_full.diff` | `cf68efd1c298cfa29c83126bd2d3a4435450f2988c6fc768aabe5b9cfcd2a308` |
| `original_baseline/merge_budget_first_draft.md` | `756f80b815809d205d124d6ee8bfc10e85a6235c49c197248237403ba26a159c` |
| `original_baseline/merge_budget_first_to_development.diff` | `ad77bdff5b4615df5eb6f4ceda966c00543ac86089152a9a13ffbd3383a38edc` |
| `original_baseline/merge_budget_note.md` | `b15de2e1a9c55ad7347e282b381abdc044a04ea8cacdef1856b50def03fc6345` |
| `original_baseline/merge_source_before_scope.md` | `d4ac263d01ce93bd569ce643a0a49ef2a7238ae84fc918be27b04b660bedc66f` |
| `original_baseline/merge_source_development.md` | `63a9a13ad779a4715d31d42ce0fa2c81d5a698844ccf7f73394c7177e0d0dc51` |
| `original_baseline/merge_source_development_to_first_full.diff` | `b7cf8cd38ecd649de5fdb94c3faf0b63aeaca141aef0ccb88ccf66538fb5f993` |
| `original_baseline/merge_source_first_draft.md` | `72155b57b742f52b5375a50e9b14966c915a878aab2509d6b330475d1cd3ab48` |
| `original_baseline/merge_source_first_to_development.diff` | `452993171fda16737acbd3106f800dbd57aa5c1826ffeea2e4e2fff60e26cad4` |
| `original_baseline/merge_source_note.md` | `c055314c3bcfa59669d1a7ae43059936d56fab8539ad7378dafd53b46270dc11` |
| `original_baseline/merge_source_scope.diff` | `5d14923cf9386cce4d39c8075463fa725aee60eb1f6b1e5aec663d57615f1d06` |
| `review_baseline.json` | `2726ffebb63c80e6461fa742cd034ae7de531b064475baad3648720283fed0c7` |

### 轮外16项：冻结来源15、首报前后到控制1

前15项保持 SOURCE_BINDINGS 的原版本；最后一项 CONTINUE166 为首报前实际读取的额外控制，不追改冻结来源或基线。

| 路径 | 摘要 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE165_EIGHT_CELL_MERGE_PRICE_AND_UNKNOWN_ENTROPY_DEPLOYMENT_ZH.md` | `484c776f6965ae572f39dbf26d7e9b910e6114547662a2cf71d8c7502ed94221` |
| `../round100_fixed_residual_domain_feasibility/COORDINATOR_ACCEPTANCE.md` | `2a867acb698c50c76852d26c8321adde66ce8c7b640e2f6ef38d8e09f0ba8e01` |
| `../round100_fixed_residual_domain_feasibility/THEORY.md` | `1f5b77e924d890db222d0da2668188210c5aa490b07f2a23bde6b499cd9b6d8c` |
| `../round100_fixed_residual_domain_feasibility/RESULT_ZH.md` | `62ad2548b37004c94b0aee0cd7eb8a2596f7dd13973b14a6ca68971fbbb6ad99` |
| `../round100_fixed_residual_domain_feasibility/FAILED.md` | `02ba0f0ba25dedc3ca8a8ad99e1a07d640b0fbdb683be121f6f9f63b4fb2adfe` |
| `../round100_fixed_residual_domain_feasibility/COSTS.md` | `60a4cde5867054526211108fcc16e9afcefc01ea7f5c3f62804b0f0a693e5f86` |
| `../round100_fixed_residual_domain_feasibility/review_report.md` | `76b656c64368133cf40d9e8200c5b669105d38fd61e81869ecb63cba263e9030` |
| `../round96_eight_capacity_coarse_interface/THEORY.md` | `7e8ad81879f0d4b019230e1a10ad8ea67718905ce3df3736fc1a8f1f4011c893` |
| `../round96_eight_capacity_coarse_interface/interface_note.md` | `72fe7870fea3d79f7d1d3fc1327d757aaca6bed2489e0102ad231c74cbd1ee43` |
| `../round96_eight_capacity_coarse_interface/positive_note.md` | `1653ce1bfb35b9a1e7ae097b42b33e7de8f2aa8c220ad25995974533f0a8a58c` |
| `../round96_eight_capacity_coarse_interface/COORDINATOR_ACCEPTANCE.md` | `1016def6e16373ab08d6d4dca75a061ecb65a00e25a74991c308e38e9af91d81` |
| `../round97_joint_coarse_seven_end_selection/QUESTION.md` | `542188cba9f90eb0c181de7f58e6788e38eeeff982320cf61a08bbe1af0bbe43` |
| `../round84_four_label_square_root/QUESTION.md` | `6f4d5dd76d6f7c3a6fad131989dc8a841167d9278c6eae38c765b8b5c11632fd` |
| `../../CONTINUE166_ALL_PRECISION_DEPLOYMENT_AND_EIGHT_CELL_MERGE_ZH.md` | `93ba07ad797dbbc4ecce12d2cf19701449b4ab23224c455c667779bd528217b2` |

