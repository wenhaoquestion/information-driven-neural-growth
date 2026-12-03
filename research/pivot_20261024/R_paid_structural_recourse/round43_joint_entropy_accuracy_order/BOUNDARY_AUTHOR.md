# R43　稀有逆序行的整带首切障碍

本文是共同作者独立解析证明。对每个整数 \(j\ge32\) 以及该 \(j\) 的每个有理精度 \(1/j\le\varepsilon\le1/8\)，以下构造均有效。使用
\[
 a=2^{-j},\quad \Lambda=\ln(e/a),\quad
 t={2a\over j},\quad b={1-2t\over2},\quad v=2\varepsilon .
\]
五行原质量和后验，按固定物理位置依次为
\[
 m=(b/2,b/2,t,t,b),\qquad
 x=(t,t,1/2+v,1/2-v,1-t).
\]
所有参数有理，质量正且和为一，\(0<t\le1/16\)、\(0<v\le1/4\) 使全部后验位于开区间 \((0,1)\)。下文令 \(L_t=\ln(1/t)=j\ln2+\ln(j/2)\)，不用科学计算或执行参数实例。

取正整数 \(j\ge32\)，以 Jensen 积分和梯形上界得到
\[
                 {2\over3}\le\ln2\le{3\over4}.
\]
因 \(\ln(j/2)+1\le j/2\)，二元熵的一般界
\(tL_t\le h(t)\le t(L_t+1)\) 给
\[
 {4a\over3}\le h(t)<3a,\qquad L_t\ge{2j\over3}.
\]
原内部熵满足
\[
 H_0=(1-2t)h(t)+2t h(1/2+v).
\]
下界至少为 \((7/8)(4a/3)>a\)，上界小于 \(3a+2t\ln2<4a\)。故源在冻结的 \([a,16a]\) 熵窗内，且对整个精度带统一。

对两条中间行同报 \(1/2\)，其余各行报真值，是一份可行保序报告。二元 KL 的卡方上界给
\[
 \eta\le
 t\operatorname{kl}(1/2+v\Vert1/2)+
 t\operatorname{kl}(1/2-v\Vert1/2)
 \le 8tv^2={64a\varepsilon^2\over j}.
\]
又 \(\Lambda/j=\ln2+1/j<1\)，因此
\[
                         \eta\le64\,{a\varepsilon^2\over\Lambda}.             \tag{1}
\]

考虑原允许的非连续分区
\(Q=\{\{1,2,4\},\{3,5\}\}\)。每胞质量恰为 \(1/2\)，其均值互补。设
\[
                         \mu=2t(1-t).
\]
左胞均值为
\(2bt+2t(1/2-v)=\mu-2tv=\mu-4t\varepsilon\)，故
\[
                         U_2\le R(Q)=h(\mu-4t\varepsilon).                   \tag{2}
\]
此处的 \(R(Q)\) 已经按两个胞的真实均值拟合。

间隙 2 和 4 的物理首切互为反射。其两胞质量分别为 \(b\) 和 \(1-b=b+2t\)，两个中间后验和为 1，故两者的最小真实风险均为
\[
 F=b h(t)+(1-b)h(r),\qquad
 r={bt+t\over1-b}={t(3-2t)\over1+2t}.
\]
有 \(bt+(1-b)r=\mu\)。因二元熵的 Jensen 缺口等于加权 KL，
\[
 h(\mu)-F=b\operatorname{kl}(t\Vert\mu)+(1-b)\operatorname{kl}(r\Vert\mu)
 \le {b(t-\mu)^2+(1-b)(r-\mu)^2\over\mu(1-\mu)} .
\]
这里的分子恰等于 \(b(\mu-t)^2/(1-b)\le t^2\)，因为 \(b\le1-b\) 且 \(\mu-t=t(1-2t)\le t\)。分母满足
\[
 \mu(1-\mu)=2t(1-t)(1-2t+2t^2)
 \ge 2t\,{15\over16}\,{7\over8}={105\over64}t .
\]
故所有重拟合的改进已被准确计入，得到
\[
                       0\le h(\mu)-F\le{64\over105}t<{2\over3}t .            \tag{3}
\]
不需要只用原锚报告评价侧切。

接着估计轻行偏离报告分界的收益。由于 \(\mu\le2t\)，
\[
 h'(\mu)=\ln{1-\mu\over\mu}
 \ge L_t-\ln2+\ln(1-2t)\ge L_t-1 .
\]
最后一式用 \(-\ln(1-2t)\le2t/(1-2t)\le1/7\) 及 \(\ln2\le3/4\)。熵在所用小区间递增且导数递减，故
\[
 h(\mu)-h(\mu-4t\varepsilon)\ge4t\varepsilon(L_t-1).
\]
还因 \(t\le\mu\le2t\)，有 \(h(\mu)\le2t(L_t+1)\)。结合 (2)(3)，
\[
 \begin{split}
 F-(1+\varepsilon)R(Q)
 &\ge4t\varepsilon(L_t-1)-{2t\over3}
                   -2t\varepsilon(L_t+1)\\
 &=t\left[\varepsilon(2L_t-6)-{2\over3}\right]\\
 &\ge t\left[{2L_t-6\over j}-{2\over3}\right]
 \ge t\left[{2\over3}-{6\over j}\right]>0 .
 \end{split}                                                                  \tag{4}
\]
在以 \(\varepsilon\ge1/j\) 替换时，\(2L_t-6>0\) 已由 \(j\ge32\) 保证。该不等式统一覆盖整带，无须先固定 \(\varepsilon\) 再放大 \(j\)。

间隙 3 的两胞均值互补，左均值为 \(\mu+4t\varepsilon\)。它小于 \(5t/2\le5/32<1/2\)，故该首切风险为 \(h(\mu+4t\varepsilon)\ge h(\mu)\ge F\)，因而也由 (4) 严格失格。间隙 1 切开同值左锚，左报告为 \(t\)，右报告严格大于 \(t\)。把第二行归到左胞，先保留两个旧最优报告，该行损失就严格减少；右胞仍非空，再拟合只会下降，所得恰为间隙 2。故间隙 1 的风险严格大于已失格的间隙 2。单胞为上述切分的粗化，也不能降低风险。

至此每个物理连续 at-most 二胞分区都满足
\[
                        R(P)>(1+\varepsilon)R(Q)\ge(1+\varepsilon)U_2.
\]
与 (1) 及熵窗一起，给出 \(j_0=32,\ A=64,\ N=5\) 的统一必要端。首层的结构障碍已经排除任意随后动作，无需假定任何质量搬运或次数预算。

为核对综合稿的宽松版本，也可将 \(v\) 换为 \(3\varepsilon\le3/8\)，仍在有理内点域。上述侧切公式与 \(\mu\) 完全相同，正确非连续风险改为 \(h(\mu-6t\varepsilon)\)。若只保留较宽的重拟合缺口 \(h(\mu)-F\le2t\)、斜率 \(h'(\mu)\ge L_t-2\)，同样推得
\[
 F-(1+\varepsilon)R(Q)\ge
 t\bigl[\varepsilon(4L_t-14)-2\bigr]
 \ge t\left({2\over3}-{14\over j}\right)>0
 \quad(j\ge32).
\]
其 \(\eta\le144a\varepsilon^2/j\le144a\varepsilon^2/\Lambda\)，因此可宽取 \(A=256\)。该版本的全部四切论证亦相同。原 \(2\varepsilon\) 版本仅表明可用稍小的充分障碍常数，临界最佳系数未确定。

全文为纯解析推导。未调用外部搜索，未运行样本、数值、枚举或参数扫描、模拟、训练及 R31；未安装、付款、上传。本文为共同作者手稿，不承担本轮唯一独立正式复核。
