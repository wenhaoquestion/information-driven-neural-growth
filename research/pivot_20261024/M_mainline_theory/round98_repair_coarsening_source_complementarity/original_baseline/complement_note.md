# M98：实际修复来源费的原粗端支付与互补缺口

本文为共同作者解析稿，不是正式非作者复核。新结论是在原样固定补集 \(D^*\) 上，对每一份合法的同次 \(G\) 极小粗端、原 flat 最优七端及合法锚选择，实际修复来源费满足
\[
 \boxed{\quad
 \Omega\le I+
 \left(G+1+\frac{\ln7}{\ln B}\right)H+\frac{2J}{B}
 < I+\left(G+\frac52\right)H,
 \qquad I=R(P)\le Gv.
 \quad}                                                     \tag{1}
\]
这不是把 \(\Omega\) 定义替换成一个代理，也不要求另择较便宜的锚。它对全部冻结候选逐一成立，因而兼容最外层极小。它尚不能证明主问的绝对互补界；本文不声称 \(D^*\) 非空、为空，或已经构造合法负族。

## 1. 原样输入与所用已收结论

全部符号沿本轮 [QUESTION.md](QUESTION.md)。具名正质量原行不可拆，原声明 \(\gamma\) 不改成实际最小质量，\(B^2=1+\ln(1/\gamma)\)。所有 \(U_k\)、完整 \(T\)、原内部熵 \(H\) 和固定 F0…F7 均保留。本文未把 \(B,T,G,H,J,v\) 当作可以彼此独立赋值的抽象量。

固定任意合法元组：

* 一份达到原 \(G\) 的至多四胞分区 \(P\)，胞所选 MAP 互异；
* 与它同次选择的原行 MAP \(a_i\)，原行错误率 \(e_i=1-p_i(a_i)\)；
* 一份原 flat 最优至多七胞分区 \(E\)，\(J=R(E)=U_7\)，以及其合法胞 MAP；
* 本轮冻结 \(9J/4\) 大胞算法中的任意合法大锚选择。

记 \(L=\{i:e_i\le1/B\}\)、\(S=L^c\)，\(Q_P,Q_E\) 分别是所选原行 MAP 与所在胞 MAP 不同的整行集合。令
\[
 I=R(P),\qquad
 I\le Gv,\qquad M(Q_P\cap L)\le GBH.                         \tag{2}
\]
只使用 [M97 接收](../round97_joint_coarse_seven_end_selection/COORDINATOR_ACCEPTANCE.md) 与其 [唯一原报告](../round97_joint_coarse_seven_end_selection/review_report_original.md) 已确认的固定补集后果及修复接口：
\[
 0<J<\frac{BH}{4}<\frac v4,\qquad
 B>4(T+G)\ge8,\qquad T,G\ge1.                               \tag{3}
\]
大胞严格按质量 \(>9J/4\) 定义，等号归小胞；每种有大胞的颜色选一个实际大胞作锚。移动对象仍是 \(L\setminus Q_P\) 中有锚颜色的原行，并严格沿冻结规则同步重派。本文不改变阈值、保护集、移动块、七端最优性或锚的量词。

为避免与粗父质量混淆，下文将颜色 \(c\) 的最终接收锚总质量写作
\[
 R_c^{\rm mass}=r'_c+y_c.
\]
冻结实际移动块仍为 \(X_{c\ell}\)，其中 \(\ell\) 是原七端 donor 胞；记
\[
 x_{c\ell}=M(X_{c\ell}),\qquad
 d_{c\ell}=\sum_{i\in X_{c\ell}}m_i e_i,
 \qquad
 \Omega=\sum_{c,\ell}d_{c\ell}
       \ln\frac{R_c^{\rm mass}}{x_{c\ell}}.                  \tag{4}
\]
只求和非空实际移动块。它们是原整行集合，质量至少 \(\gamma\)，没有把一个原行分流。若 \(d_{c\ell}=0\)，该项按连续值为零。

## 2. 接收锚的外部质量只付一次

设颜色 \(c\) 有非空 incoming 块。被移动行属于 \(L\setminus Q_P\)，且原行 MAP 为 \(c\)，因此 \(P\) 必有一个所选 MAP 为 \(c\) 的胞，记作 \(D_c\)，并且
\[
 X_{c\ell}\subseteq D_c.
\]
所选粗胞 MAP 互异，故这个 \(D_c\) 唯一。记 \(M_c=M(D_c)>0\)。所有新 incoming 行已经包含在 \(D_c\) 中，不能在 \(M_c\) 外再重复加上一份 \(y_c\) 或 \(18J\)。

令 \(V'_c\) 为最终接收锚的实际原行集合，定义
\[
 Z_c=M(V'_c\setminus D_c).
\]
这样有确切的集合质量上界
\[
 R_c^{\rm mass}\le M_c+Z_c.                                \tag{5}
\]
若 \(i\in V'_c\setminus D_c\)，它不是从别处新移来的 protected 行，只能来自原锚保留部分。对这样的行：若为高错行，则属于 \(S\)；若为低错且 \(a_i=c\)，因其不在 \(D_c\) 中而属于 \(Q_P\cap L\)；若 \(a_i\ne c\)，则相对原锚所选 MAP 属于 \(Q_E\)。所以
\[
 V'_c\setminus D_c
 \subseteq S\cup(Q_P\cap L)\cup Q_E.
\]
不同最终锚是同一个真实修复分区中的不交胞；因此外部集合也不交，不必为每种颜色重新支付上述整池。

原行熵满足 \(h(p_i)\ge e_i\)，故 \(M(S)\le BH\)。任何相对所选胞 MAP 错配的原行，在该坐标上的概率不超过 \(1/2\)，所以完整胞熵支付
\(M(Q_E)\le2J\)。结合 (2)，得到
\[
 \boxed{\quad
 \sum_c Z_c\le (G+1)BH+2J.
 \quad}                                                     \tag{6}
\]
这一步保留原锚的完整非保护部分，不把它当成纯接收者；也没有按颜色重复一份 \(S,Q_P,Q_E\) 质量。

## 3. 同粗父内的有限尾来源由完整父熵支付

记
\[
 d_c=\sum_\ell d_{c\ell},\qquad
 q_c=\sum_{i\in D_c}m_i\bigl(1-p_i(c)\bigr).
\]
所有移动行在 \(D_c\) 内、原行 MAP 为 \(c\)、且低错，故
\[
 0\le d_c\le q_c,\qquad d_c\le\frac{M_c}{B},\qquad
 q_c\le\frac34M_c.                                         \tag{7}
\]
最后一步只用粗父所选 \(c\) 是四坐标 MAP。它不要求每一条粗父原行都以 \(c\) 为 MAP。

这里须谨慎处理 \(x\ln(M_c/x)\) 的单调区间，不能把它当作全域递增。若 \(d_c>0\)，由 \(B>8\) 得
\[
 \frac{d_c}{M_c}<\frac18,
 \qquad
 \frac{q_c}{M_c},\ 1-\frac{q_c}{M_c}
 \ \ge\frac{d_c}{M_c}.
\]
二元熵 \(h_2\) 在 \([0,1/2]\) 递增且关于 \(1/2\) 对称，因此
\[
 \begin{aligned}
 F(D_c)
 &\ge M_c h_2(q_c/M_c)\\
 &\ge M_c h_2(d_c/M_c)\\
 &\ge d_c\ln\frac{M_c}{d_c}.
 \end{aligned}                                             \tag{8}
\]
若 \(d_c=0\)，最后一项为零，(8) 仍成立。

对固定目标色，实际 donor 胞最多七个。由于 \(d_{c\ell}\le x_{c\ell}\)，对正 \(d_{c\ell}\) 有
\[
 \begin{aligned}
 \sum_\ell d_{c\ell}\ln\frac{M_c}{x_{c\ell}}
 &\le\sum_\ell d_{c\ell}\ln\frac{M_c}{d_{c\ell}}\\
 &=d_c\ln\frac{M_c}{d_c}
   +d_c h\bigl((d_{c\ell}/d_c)_\ell\bigr)\\
 &\le F(D_c)+d_c\ln7.
 \end{aligned}                                             \tag{9}
\]
这里的归一权重只用于齐次熵恒等式，不是把原源、分母或 \(\gamma\) 重新规范化。零尾块可从该有限熵向量中删除。

对低错原行，\(h(p_i)\ge e_i\ln(1/e_i)\ge e_i\ln B\)，包含纯行的连续零端点。不同实际移动块不交，因此
\[
 \sum_c d_c\le\frac{H}{\ln B}.                              \tag{10}
\]
不同 \(D_c\) 也是原粗分区的不同父，故 \(\sum_c F(D_c)\le I\)。将 (9) 求和得到
\[
 \sum_{c,\ell}d_{c\ell}\ln\frac{M_c}{x_{c\ell}}
 \le I+\frac{\ln7}{\ln B}H.                                \tag{11}
\]

## 4. 实际来源费的完整原尺度上界

对每种目标色，保持 (4) 的原块和实际最终锚，精确分解
\[
 \sum_\ell d_{c\ell}\ln\frac{R_c^{\rm mass}}{x_{c\ell}}
 =\sum_\ell d_{c\ell}\ln\frac{M_c}{x_{c\ell}}
   +d_c\ln\frac{R_c^{\rm mass}}{M_c}.
\]
即便实际锚比粗父更小，也可用 (5)、(7) 和 \(\ln(1+x)\le x\) 得
\[
 d_c\ln\frac{R_c^{\rm mass}}{M_c}
 \le\frac{M_c}{B}\ln\left(1+\frac{Z_c}{M_c}\right)
 \le\frac{Z_c}{B}.                                         \tag{12}
\]
与 (6)、(11) 合并，正好得到 (1) 的第一个非严格上界。又因 \(B>8>7\) 以及 \(J<BH/4\)，
\[
 \frac{\ln7}{\ln B}<1,
 \qquad \frac{2J}{B}<\frac H2,
\]
从而得到 (1) 中的严格简化。它只在全源正 \(H\) 和固定补集的严格尺度处使用严格号；父级纯块和零尾块始终用非严格不等式。

结合 M97 已收的原声明 \(\gamma\) 界，对同一份实际修复还有
\[
 \frac{\Omega}{BH}
 \le\frac{B-1/B}{\ln B},
 \qquad
 \frac{\Omega}{BH}
 <\frac{Gv}{BH}+\frac{G+5/2}{B}.                            \tag{13}
\]
第二项是本稿新增的粗端完整费控制；它没有用执行搜索替换 \(G\) 极小量词，也没有把较贵粗端的 \(A\) 误换成 \(G\)。第一项仅列为已收对照，不作为本轮新成果。

## 5. 同七端聚合误差的精确分解

对原七端胞 \(V_\ell\)，所选 MAP 为 \(a_\ell\)、质量为 \(w_\ell\)，令
\[
 D^{\rm raw}_\ell=\sum_{i\in V_\ell}m_i e_i,
 \qquad
 K^{\rm drift}_\ell=
 \sum_{i\in V_\ell}m_i\bigl(p_i(a_i)-p_i(a_\ell)\bigr).
\]
每条原行所选 \(a_i\) 为合法 MAP，故 \(K^{\rm drift}_\ell\ge0\)，并有不作近似的恒等式
\[
 w_\ell\varepsilon_\ell
   =D^{\rm raw}_\ell+K^{\rm drift}_\ell.                    \tag{14}
\]
记该七端中所选 MAP 为 \(a\) 的胞总质量为 \(M^E_a\)。这与 (5) 的原粗父质量 \(M_c\) 不同，不能混用。冻结的实际合父来源量因此分解成
\[
 \begin{aligned}
 \Psi
 &=\Psi_{\rm raw}+\Psi_{\rm drift},\\
 \Psi_{\rm raw}
 &=\sum_\ell D^{\rm raw}_\ell
       \ln\frac{M^E_{a_\ell}}{w_\ell},\\
 \Psi_{\rm drift}
 &=\sum_\ell K^{\rm drift}_\ell
       \ln\frac{M^E_{a_\ell}}{w_\ell}.
 \end{aligned}                                             \tag{15}
\]
两项均非负。它只解释实际聚合误差的来源，不把原 \(\varepsilon_\ell\) 改为原行错误率。

例如，纯错配原行对 \(D^{\rm raw}_\ell\) 的贡献为零，却可能对 \(K^{\rm drift}_\ell\) 有正贡献；另一方面，\(\Omega\) 只计算真正被移动保护行的原尾质量。这说明不能把 \(\Omega\) 与 \(\Psi\) 的逐项权重认作同一向量。此陈述是恒等式的端点说明，不是构造或评价一个冻结域源实例。

## 6. 已证内容与仍缺的互补步骤

将 (13) 与冻结实际 \(\Psi/v\) 放在同一合法元组上，可得
\[
 \min\left\{\frac{\Omega}{BH},\frac{\Psi}{v}\right\}
 \le
 \min\left\{
   \frac{B-1/B}{\ln B},
   \frac{Gv}{BH}+\frac{G+5/2}{B},
   \frac{\Psi}{v}
 \right\}.                                                \tag{16}
\]
对所有冻结合法元组极小仍成立。因为第二个来源界对每一份 \(G\) 极小候选及每次合法锚都成立，这一步没有拼接不同候选的三个独立最小值。

但在固定尺度 \(BH<v<B^2H\) 中，\(v/(BH)\) 仍可能随 \(B\) 增长。本稿尚未证明：当实际 \(\Omega/(BH)\) 超过 \(C(T+G)\) 时，能在允许的原 flat 七端中选择一份实际 \(\Psi/v\le C(T+G)\)。反向也未证明。尤其 (14) 中的聚合标签漂移项，与保护低错行自身尾质量，不可用同一份裸质量估计直接相消。

需要的仍是原源上的联合支付或最优交换：利用原 flat 七端最优性、全部真实相邻价与原 \(G\) 粗费，排除两项同时昂贵的所有合法选择，或者构造严格保留全部量词的反例。本文没有用非最优七端、修改后的修复块、不同 MAP 组合或额外费用小假设来代替这一任务。没有把一个局部修复失败宣称为全链反例，也没有把 (16) 再包装成新的“若来源费小”子域。

N=9 时真实末层仍为 8；本文只研究冻结的两种原费用，没有调用第九层、虚拟相邻价或改变任何后缀分母。缺标签、纯行、零尾块、空移动集合及原行／胞 MAP 并列均按上述同次选择和连续值处理。

## 7. 真实发展与成本记录

1. `complement_first_draft.md` 是尚无完整互补证明时实际保存的早期首稿，保持原字节。它记录了原粗父来源方向及自然预算可能停在 \(Gv\) 的疑点。
2. 实际首次完整稿的原字节保存于 `complement_before_display_fix.md`：主辅助结论为 (1)，并给出 (14)–(15) 的真实原尾／聚合漂移分解；主问完整肯定、合法负族和固定补集非空性仍未解决。当前 `complement_note.md` 为下面一批显示修订后的稿件。
3. 首稿到实际首次完整稿的逐字发展差异为 `complement_development.diff`，其 after 对应 `complement_before_display_fix.md`。首次完整稿后实际修改 1 批：修正行尾孤立反斜线 8 处，其中 aligned 换行 6 处补成双反斜线，集合列项 2 处删除孤立反斜线；同批更新本记录。科学证明修正 0、范围修正 0、显示修正 8 处。实际修前件及准确修订差异为 `complement_before_display_fix.md`、`complement_display_fix.diff`。
4. 本文作者与 root、schedule 的交流均是共同作者推导／核算，不是正式非作者复核。本轮唯一正式非作者未在本稿推导阶段参与。

只解析及文件核验。科学数值、源实例或风险求值、原行／胞／分区／链执行枚举、扫描、采样、模拟、训练、外检、安装、付费、上传和 R31 执行均为 0。只写本轮 `complement_*`，不改旧轮、冻结输入或全局控制。
