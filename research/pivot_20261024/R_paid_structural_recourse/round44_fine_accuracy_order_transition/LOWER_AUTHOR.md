R44 的候选 \(g=a[\varepsilon/\Lambda]^{3/2}\)、\(\Lambda=\ln(e/a)=1+j\ln2\)，有覆盖全部冻结参数带的物理首切障碍。下面给出 \(N=5,\ j_0=32,\ A=2048\) 的有理构造。该结果满足必要端，但单独不证明 \(g\) 的充分性。文末另给较小 \(f=a\varepsilon^2/\Lambda\) 的全史充分对照。全部为符号论证，没有执行构造实例。

固定任意整数 \(j\ge32,\ a=2^{-j}\)，以及任意有理 \(a\le\varepsilon\le1/j\)。令
\[
 t=\frac{2a}{j},\qquad L=\ln(1/t)=j\ln2+\ln(j/2).
\]
按有理数比较选唯一整数 \(k\ge0\)，使
\[
 \frac{4^{-k}}4<\varepsilon j\le4^{-k},
 \qquad \rho=2^{-k}.
\]
由于 \(0<\varepsilon j\le1\)，该整数存在且可由逐次乘四的有限比较找到。它只定义符号算法，此处没有实际运行。于是
\[
 \sqrt{\varepsilon j}\le\rho<2\sqrt{\varepsilon j},
 \qquad 0<\rho\le1 .
\]
取
\[
 w=t\rho,\qquad u=\frac{3\rho}{j},\qquad b=\frac{1-2w}{2},
\]
在原物理位置依序给
\[
 (m_i)=(b/2,b/2,w,w,b),\qquad
 (x_i)=(t,t,\tfrac12+u,\tfrac12-u,1-t).                         \tag{1}
\]
所有量都为有理数，\(m_i>0,\sum m_i=1\)，且 \(0<x_i<1\)。以下宽界在整个带同时成立
\[
 0<w\le t\le1/16,\quad 0<u\le3/32,\quad b\ge1/4,\quad L\ge(2/3)j .
\]
常数估计用 \(\ln2\ge2/3\)，可由 \([1,2]\) 上对 \(1/x\) 的积分与 Jensen 给出。

**熵与保序缺陷。** 两轻行的熵相等，故
\[
 H_0=(1-2w)h(t)+2w h(\tfrac12+u).
\]
由 \(h(t)\ge tL\)，
\(H_0\ge(7/8)tL\ge(7/8)2a\ln2>a\)。
上端使用 \(h(t)\le t(L+1)\)、\(w\le t\)、\(h(\tfrac12+u)\le\ln2\)，得到
\[
 H_0\le t(L+1+2\ln2)<t(L+3)
 \le(2\ln2+1)a<3a.
\]
这里 \(\ln(j/2)+3\le j/2\) 对 \(j\ge32\) 成立，因为 \(\ln v+3\le v\) 在 \(v\ge16\) 上成立且左减右递减。因此 (1) 的源全都位于所要求的 \([a,16a]\) 熵窗。

将两轻行都报告为 \(1/2\)，其余行报本行真值，是原位置上的保序报告。卡方上界
\(\operatorname{kl}(p\Vert q)\le(p-q)^2/[q(1-q)]\)
给出
\[
 \eta\le8wu^2
       =\frac{144a\rho^3}{j^3}
       \le1152a\left(\frac{\varepsilon}{j}\right)^{3/2}
       \le1152g(a,\varepsilon)<2048g(a,\varepsilon).              \tag{2}
\]
最后一步使用 \(\Lambda\le j\)。例如对凸函数 \(1/x\) 用梯形积分界可得 \(\ln2\le3/4\)，于是 \(\Lambda/j\le1/32+3/4<1\)。无需判断给出的保序报告是否恰为全域极小点，候选上界已足够。

**所有首切已含自由重拟合。** 原允许的非连续二胞分区
\[
       Q=\{\{1,2,4\},\{3,5\}\}
\]
两胞各有质量 \(b+w=1/2\)。其最优均值互补。令
\[
 \mu=t+w(1-2t),\qquad q_-=\mu-2wu,\qquad q_+=\mu+2wu.
\]
直接按真质量求均值，得 \(R(Q)=h(q_-)\)，从而 \(U_2\le h(q_-)\)。所有上述值均为内点，且 \(0<q_-<\mu<q_+<3t<1/2\)。

物理间隙 3 切成的两胞同样各有质量 \(1/2\)，真均值为 \(q_+\) 及其互补，故重拟合风险恰为 \(h(q_+)\)。物理间隙 2 和 4 互为反射，已重拟合风险均为
\[
 F=b\,h(t)+(1-b)h(v),\qquad
 v=\frac{bt+w}{b+2w},\qquad bt+(1-b)v=\mu.                      \tag{3}
\]
因此比较 (3) 与 \(R(Q)\) 时没有冻结不适当的旧锚报告。

凹性缺口可按两胞均值相对于共同均值的 KL 表示，并用同一卡方界得
\[
 \begin{split}
 h(\mu)-F
 &=b\,\operatorname{kl}(t\Vert\mu)
       +(1-b)\operatorname{kl}(v\Vert\mu)\\
 &\le\frac{b(t-\mu)^2+(1-b)(v-\mu)^2}{\mu(1-\mu)}
  =\frac{b}{1-b}\frac{(\mu-t)^2}{\mu(1-\mu)}
 \le\frac{2w^2}{t}=2t\rho^2 .                                 \tag{4}
 \end{split}
\]
这里 \(b/(1-b)\le1,\ \mu-t=w(1-2t)\le w,\ \mu\ge t,\ 1-\mu\ge1/2\)。这一步显式核算把两轻行全放同一侧时可能得到的重拟合收益。

在 \([q_-,\mu]\) 上，\(h'\) 递减且
\(h'(z)\ge h'(\mu)\ge L-\ln4>L-2\)。
又 \(h(q_-)\le h(\mu)\le2t(L+1)\)，因为 \(\mu\le2t\) 以及 \(z\ln(e/z)\) 在此非降。于是
\[
 \begin{split}
 F-(1+\varepsilon)h(q_-)
 &\ge 2wu(L-2)-2w^2/t-2\varepsilon t(L+1)\\
 &=t\rho^2\left[\frac{6(L-2)}j-2\right]
       -2\varepsilon t(L+1)\\
 &\ge \varepsilon t(4L-14-2j)
 \ge \varepsilon t\left(\frac23j-14\right)>0.                  \tag{5}
 \end{split}
\]
替换 \(\rho^2\ge\varepsilon j\) 时，方括号为正，因为它至少是 \(2-12/j\)。末端常数在 \(j=32\) 已严格为正，故统一覆盖精度最低端 \(\varepsilon=a\)，无需随精度改变 \(j_0\)。

对中间首切，在整个 \([q_-,q_+]\) 上
\(h'(z)\ge L-\ln6>L-2\)，因此
\[
 \begin{split}
 h(q_+)-h(q_-)
 &\ge4wu(L-2)
 =\frac{12t\rho^2}{j}(L-2)\\
 &\ge12\varepsilon t(L-2)
 >2\varepsilon t(L+1)\ge\varepsilon h(q_-),
 \end{split}                                                                  \tag{6}
\]
其中 \(L\ge64/3\) 足够保证严格不等式。于是间隙 2、3、4 的全部最优报告风险均超过 \((1+\varepsilon)h(q_-)\ge(1+\varepsilon)U_2\)。

余下间隙 1 把同值左锚分在两侧。左胞最优报告为 \(t\)，右胞最优报告严格大于 \(t\)。保留此两份报告而把第 2 行归左，其损失严格下降，右胞仍有其他行；之后重拟合只会进一步下降，所得正是间隙 2。因此间隙 1 严格更差。若 at-most 二胞中也允许单胞，它是任意二胞状态的粗化，风险不会更低。所有物理首层均失格，任何后续费用常数、标签或全源知识都无法消除此首切障碍。

构造给定的是每一对允许参数的同一个源，必要端量词为
\[
 \forall j\ge32\ \forall\varepsilon\in\mathbb Q\cap[a,1/j]\ 
 \exists\text{上述有理五行源}\ 
 \forall\text{物理连续 at-most 二胞分区 }P,\quad
 R(P)>(1+\varepsilon)U_2 .
\]
结合 (2)，这完成 \(g\) 的同阶大常数必要端。由于 (2) 只给 \(\eta=O(g)\)，本证明尚不排除任意小常数的 \(g\) 充分性。尝试把锚噪声继续降到极低时，正确的非连续分区本身也会因吸收轻行而抬高报告，不能仅按原锚 logit 斜率推断更小缺陷。

**较小 \(f\) 的全史充分对照。** R43 的平方根转移可以直接延伸到本轮 \(\varepsilon\ge a\)。取 \(c=2^{-24}\)，原质量上求真保序报告 \(z\)，以
\[
 u_*=\min_i\min(x_i,1-x_i),\quad
 \beta=c\varepsilon^2(u_*/16)^2,\quad
 y_i=(1-\beta)z_i+\beta i/(N+1)
\]
构造同原行、同原质量的严格源 \(Y\)。\(u_*\le H_0\le16a\) 和 \(a\Lambda\le1\) 给 \(\beta\le cf\)。若 \(\eta\le cf\)，两联合分布的 KL 至多 \(3cf\)。分析报告裁剪宽度仍取 \(\theta=2^{-21}a\varepsilon^2\)，现在
\[
 B=\ln(1/\theta)\le4\Lambda ,
\]
因为 \(\varepsilon\ge a\) 给 \(2\ln(1/\varepsilon)\le2j\ln2\)，且 \(21\ln2\le j\ln2\)。对同一任意具名分区，先以共同裁剪报告的欧氏平方根范数比较，再各自取最小并去裁剪，得
\[
 |\sqrt{R_X}-\sqrt{R_Y}|
 \le\sqrt{B\,D(X\Vert Y)}+\sqrt{2\theta}
 \le(\sqrt{12}+4)2^{-12}\varepsilon\sqrt a
 <\varepsilon\sqrt a/512 .
\]
同一原 at-most 分区族取最小也比较原非连续 \(U_k\)。R30 在严格有序 \(Y\) 上取精度 \(\varepsilon/16\)，就如 R43 的同史组合，真正式风险至多 \((1+\varepsilon/4)U_k(X)\)，并有
\[
 M\le88\varepsilon^{-1/4},\qquad
 J\le\min\{Q_N,128N\varepsilon^{-1/4}+10s^2\},\qquad
 S=N-3,\quad W\le K+1 .
\]
原行、原质量及原 \(s\) 保留，逐笔实际跨度和收费相同。R30 的有限有理区间、候选生成/拒绝、固定精度及验收依可见代理码长另计；原全源读取、保序求池、严格化、路径日志和路由、真原分母与全部服务态审计分开收费。该充分对照只到 \(f\)，相对于 \(g\) 在细精度处有差距，不能称为本轮候选尺度的充分证明。

本文是共同作者必要端及对照手稿，不充当独立正式复核。全程未执行抽样、科学数值、算例、枚举、参数扫描、模拟、训练、R31 或外检，未安装、付款、上传。项目数学终审、外部原创性、实际网络质量、规模和总成本仍单列。
