# R43 唯一独立非作者正式复核原报告

任务：P09-R43-JOINT-ENTROPY-ACCURACY-ORDER。复核人角色：本轮唯一独立非作者正式复核员 /root/r43_formal。本人未参与本轮作者推导、原稿或综合稿编写，未派出任何复核、作者、后继或其他 agent。本报告为独占首次写入；未改动任何送审文件。

**结论：PASS / ACCEPT_FULL_AFFIRMATIVE_AND_MATCHING_ENTIRE_FROZEN_BAND。科学缺口 0；必改科学项 0；必改措辞项 0；可选修改请求 0。**

通过的是整个冻结域：每个整数 \(j\ge32\)、\(a=2^{-j}\)，以及该 \(j\) 的每个有理 \(1/j\le\varepsilon\le1/8\)。在完整真表已知且物理顺序固定的原协议中，充分端和必要端共同确定
\[
 f(a,\varepsilon)=\frac{a\varepsilon^2}{\ln(e/a)}
\]
的统一阶。综合稿常数 \(c=2^{-24},\,C_M=88,\,C_J=128,\,A=256,\,j_0=32\) 全部有效。该结论没有确定最佳系数，也不覆盖 \(\varepsilon<1/j\)、未知源统计学习或实际神经网络性能。

## 1. 复核对象、冻结绑定与方法

本报告绑定 REVIEW_INPUT_BASELINES.json，176075 字节，SHA256：
dfed1f9dea5fd963891f2707a1e2c8fbb2d3c997df82ac979eae7500838b640a。

已逐件比对其中 20 件送审原物、记录字节数、SHA256 和内嵌 base64 字节，全部一致；写入报告前再次核对全部 20 件。正文通读 QUESTION、DISPATCH、双协议、THEORY、RESULT_ZH、FAILED、三份 AUTHOR、四份发展原稿、资源与来源账目。AUTHOR_FIRST_WRITE_BASELINES 的 6 件首稿及 DEVELOPMENT_BASELINES 的 4 件发展原件均与现存文件逐字节一致。SOURCE_BINDINGS 中 5 件冻结输入、协调冻结 SHA 与内嵌原字节一致。

R30、R42 的双协议与本轮逐字节相同。来源账目绑定的 7 项先行资料字节和 SHA 全部核对。对 R30 只核实已接收定理的适用条件、同史预算、有限精度和日志接口；不重新正式复核已接收批次。R42 只作来源与方法对照；本轮新增精度常数重新推导。R34 未被用作本轮真源物理下界的证明前提。

所有科学核验均为人工解析。工具仅用于读原文、JSON/字节保管、SHA256 和本报告保存；未运行科学脚本、参数实例、数值评价、枚举、抽样、扫描、模拟、训练或 R31。四个首切的逐项公式是证明中对全部可能几何的解析分类，不是执行科学实例枚举。未外检、安装、付款、上传或操作全局控制。

## 2. 正向投影、严格化与端点常数

逐项核对加权保序合池。每个池内部原质量加权偏差前缀非负、全池和为零；合并左均值不小于右均值的两池时，跨池前缀的额外项为
\[
 w_l(z_l-z)+w'(z_r-z)\ge0,\quad 0\le w'\le w_r,
\]
在全右池处等于零，左内前缀亦保留性质。与任意非降报告的非增系数 \(\ln((1-q_i)/q_i)\) 分部求和，确得 \(L_X(q)\ge L_Z(q)\)。在 \(q=z\) 取等，而逐行最小化给 \(L_Z(q)\ge L_Z(z)\)，故构造达到原定义的 \(\eta\)。正质量、内点后验排除有限损失的端点报告；并列池可合并，不改变最优性。

设 \(u_*=\min_i\min(x_i,1-x_i)\)。由熵在半区间上的端点弦，
\(h(x)\ge2\ln2\,\min(x,1-x)\ge\min(x,1-x)\)，故
\(u_*\le H_0\le16a\)。因此
\[
 \beta=c\varepsilon^2(u_*/16)^2
 \le ca^2\varepsilon^2\le c f,
\]
最后一步是 \(a\ln(e/a)\le1\)。该 \(\beta\) 正且远小于 \(1/2\)，
\(y_i=(1-\beta)z_i+\beta i/(N+1)\) 是原全部 \(N\) 行上的严格递增内点有理列。它不改动原质量、物理行号、间隙或轻点阈值。

联合分布每个标签项满足 \(q_{ib}\ge(1-\beta)p^Z_{ib}\)，直接求和得
\[
 D(p\Vert q)\le\eta-\ln(1-\beta)
 \le\eta+2\beta\le3c f.
\]
无需计算 \(\eta\) 的实值作决策，亦无需预设统一最小后验下界。

对 \(\theta=2^{-21}a\varepsilon^2\)，
\[
 B=\ln(1/\theta)=j\ln2+21\ln2+2\ln(1/\varepsilon)\le3\Lambda,
 \qquad\Lambda=1+j\ln2.
\]
这里 \(\varepsilon\ge1/j\) 给末项至多 \(2\ln j\)；\(j\ln2-2\ln j\) 在 \(j\ge32\) 单调递增，端点值为 \(22\ln2>0\)，且 \(21\le j\)。因此整个带上均成立；没有把精度固定后再选 \(j\)。

## 3. 任意原分区及原非连续分母的双向转移

对任何原具名确定性分区 \(G\)，无论连续与否，将各胞自由最优报告裁至 \([\theta,1-\theta]\)。凸函数 \(\operatorname{kl}(v\Vert\theta)\) 在 \(0\le v\le\theta\) 的最大值在端点，且最大为 \(-\ln(1-\theta)\le2\theta\)；高端相同。按总质量一求和，
\[
 R_T(G)\le R_T^\theta(G)\le R_T(G)+2\theta,\quad T=X,Y.
\]
对同一份裁剪报告的标签损失 \(0\le g\le B\)，反三角不等式给
\[
 |\sqrt{E_pg}-\sqrt{E_qg}|
 \le\|\sqrt g(\sqrt p-\sqrt q)\|_2
 \le\sqrt{B D(p\Vert q)}.
\]
所用 \(\sum(\sqrt p-\sqrt q)^2\le D(p\Vert q)\) 方向正确，由
\(-\ln v\ge2(1-\sqrt v)\) 乘 \(p\) 后求和直接得到。报告类在两源中完全相同，故取最小仍成立。

去裁剪时，每一方向都只需一份 \(\sqrt{2\theta}\)，不必付双份，也未遗漏误差。于是
\[
 |\sqrt{R_X(G)}-\sqrt{R_Y(G)}|
 \le(3\cdot2^{-12}+2^{-10})\varepsilon\sqrt a
 =\frac7{4096}\varepsilon\sqrt a
 <\frac{\varepsilon\sqrt a}{512}=:\Delta.
\]
在完全相同的原具名、任意非连续 at-most \(k\) 分区族上取最小，可得
\[
 |\sqrt{U_k(X)}-\sqrt{U_k(Y)}|\le\Delta.
\]
原内部熵没有删去；\(U_k(X)\ge H_0\ge a\)。此处没有把分母改为真连续最优、保序池最优或代理最优。

## 4. R30 同一日志接口、预算与风险余量

显式 \(Y\) 具有 R30 要求的正有理质量、严格有序内点有理后验及 \(N\ge5\)。精度参数取 \(\alpha=\varepsilon/16\)，满足其允许域。已接收 R30 返回一份实际完整日志，较宽质量保证为
\(R_Y(P_k)\le(1+\alpha)U_k(Y)\)。因 \(\alpha^{-1/4}=2\varepsilon^{-1/4}=2r\)，同一日志上
\[
 M\le88r,\qquad
 J\le\min\{Q_N,128Nr+10s^2\}
 \le\min\{Q_N,128(Nr+s^2)\}.
\]
\(s=\#\{i:m_i<1/(2N)\}\) 仍按原行、原 \(N\) 与原质量计算，绝非按池数或代理压缩行计算。

原 \(X,Y\) 质量与全部切口索引一致，每个 E 的半开跨度
\((\min(g,d),\max(g,d)]\) 一致。因此每笔包括回访和跨阶段重复移动的收费逐项相同，\(M_X=M_Y\)，\(J\) 相同。不是分别为风险和两项费用挑选不同历史。

对每一正式输出，用上一节两个方向的界得
\[
 \frac{\sqrt{R_X(P_k)}}{\sqrt{U_k(X)}}
 \le1+\varepsilon/32+
       (2+\varepsilon/32)\varepsilon/512
 <1+\varepsilon/16.
\]
其中 \(\sqrt{1+v}\le1+v/2\)、\(2+\varepsilon/32<3\)，且
\(1/32+3/512=19/512<1/16\)。平方后
\[
 R_X(P_k)<(1+\varepsilon/8+\varepsilon^2/256)U_k(X)
 \le(1+\varepsilon/4)U_k(X).
\]
全体 \(k=2,\ldots,N-1\) 同时成立。平方的最后一步在本域有宽松余量，未丢失 \(\varepsilon=1/j\) 端点。

R30 的有限候选、前缀终点遍历、有理扰动表和有限对数包围接口可以直接用于可见代理。其固定精度和 \(O((B_Y+2)^{32})\) 位界以含 \(\varepsilon/16\) 的显式代理码长为参数；没有按不可计算实阈值作选路，也没有将代理的候选或被拒日志实际免费执行。

## 5. 主必要端：整带五行源与全部首切

对任意允许参数对，主稿取
\[
 t=2a/j,\quad u=3\varepsilon,\quad b=(1-2t)/2,\qquad
 m=(b/2,b/2,t,t,b),\quad x=(t,t,1/2+u,1/2-u,1-t).
\]
这给正有理质量和内点有理后验。统一有 \(t\le1/16\)、\(u\le3/8\)、\(b\ge1/4\)，质量和一。令 \(L=\ln(1/t)=j\ln2+\ln(j/2)\)。

真内部熵恰为
\[
 H_0=(1-2t)h(t)+2t h(1/2+u).
\]
由 \(h(t)\ge tL\)、\(1-2t\ge7/8\)、\(\ln2\ge2/3\)，下界至少 \(7a/6>a\)。上界
\[
 H_0\le t(L+1+2\ln2)<t(L+3)\le(2\ln2+1)a<3a
\]
成立，因为 \(\ln(j/2)+3\le j/2\) 对 \(j\ge32\) 有效。这比冻结熵窗上界 \(16a\) 更强。

将第 3、4 行同报 \(1/2\)，其余报真后验，是可行保序报告，故
\[
 \eta\le8tu^2=144a\varepsilon^2/j
 \le256a\varepsilon^2/(1+j\ln2).
\]
最后只需 \(144(\ln2+1/j)\le256\)，由 \(\ln2<1\)、\(1/j\le1/32\) 即得。这里仅用可行报告上界，没有误称它必须是精确投影。

取允许的非连续分区
\(Q=\{\{1,2,4\},\{3,5\}\}\)。两胞质量均为 \(1/2\)，真实拟合报告互补。写
\(\mu=2t(1-t)\)、\(q_\pm=\mu\pm2tu\)，则
\[
 R(Q)=h(q_-),\qquad U_2\le h(q_-).
\]
已独立核对加权成功质量及两报告互补性；\(q_->0\)，且
\(q_+<3t\le3/16<1/2\)。

间隙 3 的真实拟合风险是 \(h(q_+)\)。间隙 2、4 的两个轻行被放在同侧，其真实拟合风险均为
\[
 F=bh(t)+(1-b)h(v),\qquad
 v=\frac{bt+t}{1-b}=\frac{t(3-2t)}{1+2t},\qquad
 bt+(1-b)v=\mu.
\]
这些等式直接使用各胞真均值，覆盖最优重拟合，不是固定锚报告损失。

二点 Jensen 缺口由加权 KL 和卡方上界得
\[
 0\le h(\mu)-F
 \le\frac{b}{1-b}\frac{(\mu-t)^2}{\mu(1-\mu)}
 \le2t.
\]
二点方差恒等式正确；最后使用 \(b/(1-b)\le1\)、\(\mu-t=t(1-2t)\le t\)、\(\mu\ge t\)、\(1-\mu\ge1/2\)。因此两个侧切所有重拟合收益均已支付。

在 \([q_-,\mu]\) 上，\(h'(z)\ge L-\ln4>L-2\)。又
\(h(q_-)\le h(\mu)\le2t(L+1)\)，所以
\[
 F-(1+\varepsilon)h(q_-)
 \ge t\{\varepsilon(4L-14)-2\}.
\]
由于 \(4L-14>0\)，使用 \(\varepsilon\ge1/j\) 的方向合法，且
\[
 \varepsilon(4L-14)-2
 \ge4\ln2-14/j-2
 \ge 2/3-7/16=11/48>0.
\]
故最细精度 \(\varepsilon=1/j\) 仍有统一严格余量至少 \(11t/48\)。该证明同时覆盖带中每个精度，不依赖某条参数序列。

对中切，整个 \([q_-,q_+]\) 上 \(h'(z)\ge L-\ln6>L-2\)，因此
\[
 h(q_+)-h(q_-)\ge12\varepsilon t(L-2)
 >2\varepsilon t(L+1)\ge\varepsilon h(q_-).
\]
最后严格不等式只需 \(L>13/5\)，而本域已给 \(L\ge64/3\)。

间隙 1 左胞最优报告为 \(t\)，右胞最优报告严格大于 \(t\)。保留两报告，把第 2 行移至左胞，损失严格减少，右胞仍非空；再重拟合得到间隙 2，风险只会更低。因此间隙 1 也严格失格。单胞是二胞粗化，亦不能改善。

由 \(U_2\le R(Q)\)，上述四个首切均有
\(R(P_2)>(1+\varepsilon)U_2\)。首个正式容量已排除全部物理连续初态，后续任意有限 E、任意搬运或动作预算都无法补救初层失败。必要端使用统一 \(j_0=32\)，且对每一对允许 \(j,\varepsilon\) 独立给出同域真源。不是只排除固定代理、固定初切或某个预算常数。

## 6. 原稿中较紧版本的披露

BOUNDARY_AUTHOR 给出 \(u=2\varepsilon\)、\(A=64\) 的另一个有效整带构造。其精确侧切 \(F\) 与 \(\mu\) 不变，Jensen 缺口用
\(\mu(1-\mu)\ge(105/64)t\) 得到
\(h(\mu)-F\le(64/105)t<2t/3\)，并有
\(h'(\mu)\ge L-1\)。于是侧切净余量至少
\[
 t\{\varepsilon(2L-6)-2/3\}
 \ge t\{2/3-6/j\}>0.
\]
其 \(\eta\le64a\varepsilon^2/j\le64f\) 使用
\(\Lambda/j=\ln2+1/j<1\)，可由原稿的 \(\ln2\le3/4\) 核实；熵窗及其余首切也成立。

RESULT_ZH 明确把它归为共同作者另一个较紧版本，同时明示综合定理使用 \(u=3\varepsilon,A=256\)。该披露有效：没有把两种源混成同一构造，没有把较紧 A 冒充最佳系数，也未以它替代主稿已完成的整带证明。不需要修改。三份共同作者稿均被当作作者材料，未充作额外独立正式复核。

## 7. 原协议、全部瞬态、费用和有限精度真源审计

所选日志沿原顺序执行；初态仅免费选择一次。每阶段恰一次 S，因此总 \(S=N-3\)。E 使用相邻真实两胞，真实合并缓冲后重分，恢复同一个旧永久 token；外部边界与相邻身份不被免费删除、复制或重置。每次原收费为原半开跨度质量，重复移动和回滚逐笔重计。

对起于 \(q=K-1\) 胞的 E，驻留
\(q,q+1,q+1,q,q-1,q,q\) 的各事件与服务几何相容：创建缓冲仍服务旧态；合并提交、释放两旧对象、准备重分均服务真实合并态；重分提交服务新态；之后一次 S 到 \(K\)。故 \(W\le K+1\)。日志对每次 E 列真
\(R(P)\)、\(R(P^-)=R(P)-r_A-r_B+r_{A\cup B}\)、\(R(P')\)。初态使用原 \(U_2\)；每个新阶段从入口起，包括重复几何、缓冲事件、S 前后，均按新阶段原 \(U_K\) 报告。瞬态仅报告，没有擅加或删去质量要求。

锁定日志后的真源审计使用原 \(m,x\) 重算风险及每笔费用。为求原非连续 at-most 分母，允许只在计算中按 \((x_i,i)\) 排序。固定一组报告的交叉熵是后验的仿射函数，其最低包络可非降指派报告；同后验可一致归属，重新拟合不增费。故原最优存在后验序连续、至多 \(K\) 胞代表。at-most 区间 DP 因而等于原分母；并列时不强求恰 \(K\) 个非空不同报告。物理分子和动作仍按原顺序。

有理对数上下包围及上下 DP 不必辨认两个真实风险是否精确相等。所有服务风险与 \(U_K\) 至少为 \(H_0\ge a>0\)，有限候选与有限日志在逐步加精后必能达到每个比值区间 \(u/l\le1+\varepsilon/8\)。这是有限终止过程，不是无限精度 oracle。正式真比值已有 \(1+\varepsilon/4\) 余量，且
\[
 (1+\varepsilon/4)(1+\varepsilon/8)
 =1+3\varepsilon/8+\varepsilon^2/32<1+\varepsilon
\]
在本域成立，故可用有理上端认证。瞬态不设此风险上限，只核验包围与分母。

读入、精确合池、原行严格化、显式代理存储、R30 全部候选和拒绝、选路、日志、路由、真源排序与 DP、精度细化及独立逐事件审计分别列账。\(O(N(N+J))\) 基础日志槽位还另付字段位长；代价表和离线候选不混作免费驻留胞。R30 代理内部位界没有被冒称为实际网络总成本，也没有声称本轮已经执行科学路线或真源实例审计。

## 8. 接收范围与后续记录

完整冻结终点通过。必要端是整个带中每一点的物理初层障碍，配合小常数充分端足以排除一致渐近更大的普适容差；最佳绝对系数仍未确定。FAILED 对失败路线和未解范围的说明与证明一致。科学数值、实例执行、训练及外检为零的资源声明与本次复核行为相容。

无必改项、无待补科学论证、无可选修改请求。RESOURCE_LEDGER 与 STATUS 中 formal_review_count=0、awaiting 等是冻结的送审前状态，不能回写抹去；接收后的行政状态应另外保留原件与差异。本报告不修改这些文件。

本次仅为 R43 的唯一独立正式解析复核，不替代项目全数学终审、外部原创性检索、实际网络质量、规模或总成本证明。没有运行新的科学任务，也未自行派后继。

## 9. 稳定包逐件绑定

下列记录来自已逐件回读核验的同一冻结包；不是另建或改写送审基线。

| 文件 | 字节 | SHA256 |
| --- | ---: | --- |
| AUTHOR_FIRST_WRITE_BASELINES.json | 47651 | 3457d92bcf4a7a2cac300afe2b43d63c8fb674c30ee2bcc2d88c781f9efdd6b5 |
| BOUNDARY_AUTHOR.md | 5343 | ac4cfb970b04e260ce26ebbfd1dd7630c2de66fd8a6bed1a5f84e2b0de414c98 |
| BOUNDARY_DEV.md | 1081 | 25d079723ea97fe65c050547a13d70dfb29db82d9243ccee04e151c13ee68b44 |
| DEVELOPMENT_BASELINES.json | 7190 | e3bf753e222555ecabc954ee0a2af88b19ccfb225bbd0a709d85cc61b2dfc0ac |
| DISPATCH.json | 1501 | 6d628a8cd11e24dcc478b4ddcac00aadbffffd7ef9e0dfba9413f6c0c83a7a4d |
| DISPATCH_MESSAGE.md | 690 | 1577087786e019eb66fd2e68bc0ff610501340e0d51288f1aa3dfd166253f896 |
| EARLY_ROOT.md | 1165 | 8a3ddb2d8c2c8db2955169ae7569f91ebb73d3e5f9154e2eddf01dc882707624 |
| FAILED.md | 1966 | 510e6e9ea52aacd81e584b8c7811c1fd0afefdbf440e0daa19055d7470b314e1 |
| LOWER_AUTHOR.md | 5173 | 00ab72880cb1e5e4b15f65465191659789c88a7fc4df04c823149fdf725015ba |
| LOWER_DEV.md | 1237 | c00b24ae4663dd4d7b821711fe8bd74858506991de8aa19d70437f2b71429c49 |
| OPERATION_PROTOCOL.md | 2388 | beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7 |
| QUALITY_ADDENDUM.md | 1006 | 3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b |
| QUESTION.md | 4472 | 6a058def89a8571befd40fcc2e922a5baa8ab7916f14ea10c893abfa4ef94c3e |
| RESOURCE_LEDGER.json | 2115 | 957250ecdba49de22f7fabbc1869c83e9848366e16a63a6b03d25739ed55dcb6 |
| RESULT_ZH.md | 2072 | 6f11f2432e2d2b01505a4b960e24b3439e4ccf87e1fbdd2377fdddc351d1d157 |
| SOURCE_BINDINGS.json | 20962 | 393f6ac6373f3ff2124df3930294e28adc859cc649802521f2d178f29450195e |
| STATUS.json | 1680 | 31a33cca4f36f8f0b139d8ffc8eb5b795042a26338bc94d4e535855c97e3da64 |
| THEORY.md | 12803 | ff62ff04b615356ea8045f3145249b29db35105bf84c1d63d125725be39bbc7b |
| UPPER_AUTHOR.md | 7474 | 68a2951bd49fc20da40affb31b950b0e60105549afa559f671772ce9e12e9f4c |
| UPPER_DEV.md | 1267 | bca4795730cd0d72ba75d2c0b22c7585191af8d452cba3f149fb4d5519b25f53 |

## 10. 写入前 live 控制与保管声明

写入前 UTC：2026-11-07T02:11:58.354213+00:00。

CONTROL.json：220257 字节，SHA256 1028452459ff83dec598fdcf54a74e5fefee46076dd6c3cb51109a1713073cb2。读取时 current_resume=RESUME14_NEW_COORDINATOR、research_paused=false、pause_request.active=false、new_work_allowed=true；R43 在 active_task_ids 内，live STOP.json 不存在。本次首先读 live 控制及 STOP 存在性，并在写前再次读取；任何更新暂停或 STOP 仍优先。

本文件用排他创建模式首写；本次仅写本报告。报告内容生成前再次核对稳定包 SHA 与 20 件原物、7 项先行来源。随后的回读 SHA 与字节数由复核员交回协调者，不在本文件中作自引用哈希。
