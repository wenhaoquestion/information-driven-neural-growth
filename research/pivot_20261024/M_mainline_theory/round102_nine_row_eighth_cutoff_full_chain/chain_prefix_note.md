# M102　九行原末对的同步祖先迁移与完整原链子域

本文为早末端相容路线的首次完整共同作者稿，不是正式复核。研究域严格为本轮冻结的整个九行 \(\mathcal D_8\)，不增加 \(D^*\)、\(G/T\)、保 MAP 合对或特殊冷暖行结构。本文得到完整原链的源依赖界及几个显式子域；全域绝对 \(C T_9B\) 正端及真实全原链负族均未完成。

## 1　原量与共同作者结果

原联合标签向量记 \(x_i=m_i p_i\)，始终是四坐标闭单纯形上的九条具名不可分原行。记
\[
 F(x)=|x|\ln|x|-\sum_a x_a\ln x_a,\qquad
 \Phi(g,y)=(g+y)\ln(g+y)-g\ln g-y\ln y.
\]
零坐标取连续延拓。完整内部熵为 \(H=\sum_iF(x_i)\)，原风险、原 \(U_2,\ldots,U_8\)、全部原 \(t_2,\ldots,t_7\) 及 \(T=T_9\) 均不变。令
\[
 B^2=1+\ln(1/\gamma),\quad v=U_4,\quad
 BH<v<B^2H,\quad U_7>v/B\ge U_8>0.                  \tag{1}
\]
所以 \(H>0,\ T\ge1,\ B>1\)。本轮有 \(\gamma\le1/9\)，且 \(\gamma\) 始终是原声明下界，绝不改成某个残量的下界。

对一个真实原对 \(e=\{i,j\}\)，取 \(m_i=x\ge y=m_j\)，定义
\[
 \begin{split}
 F_e&=F(x_i+x_j),\\
 \delta_e&=F_e-F(x_i)-F(x_j),\\
 r_e&=(H+\delta_e)/U_8,\\
 \eta_e&=\sum_a\bigl(x_j(a)-x_i(a)\bigr)_+.
 \end{split}                                                     \tag{2}
\]
这里 \(r_e\) 是这一个原对加其余七单行的真实八层价格。

共同作者闭合的主要式为
\[
 \boxed{\quad
 \tau_9\le
 \max\left\{
 96TB+\frac{F_e+2B^2\eta_e}{U_7},\,
 \frac{H+\delta_e}{U_8}
 \right\}\quad\text{对每个同一原对 }e .
 \quad}                                                         \tag{3}
\]
式 (3) 不要求所选对达到 \(U_8\)，也不要求同 MAP。两项必须由同一个原对同时支付。特别地，若某一个原对满足
\[
 H+\delta_e\le KTB\,U_8,\qquad B\eta_e\le LTU_7
 \quad(K,L\ge0),
\]
则
\[
                       \tau_9\le(96+K+2L)TB.                     \tag{4}
\]
实际有 \(K>0\)，因为 \(U_8>0\)。取 \(K=L=1\) 得 \(99TB\)。

若 \(e\) 达到原最优八层，则 \(r_e=1,\ F_e\le U_8\)，从 (3) 得
\[
                  \tau_9\le97TB+\frac{2B^2\eta_e}{U_7}.          \tag{5}
\]
以下还给出较紧的质量界、零超额界和仅由原价格及 \(H\) 表述的子域。它们是完整原链结论，不只是一个固定模板的局部可行性。

归因明确：根作者提出 M84 前缀与固定指标同步迁移、质量及坐标支配支；finite_gate 提出 TV 残量支付并加强为联合向量正部超额。本文作者对完整熵、闭边界、Pinsker 尺度与所有原分母作独立共同作者核算，并把同步迁移写成原指标映射。与 finite_gate 重合的正部观察不另计独立发现。

## 2　M84 已接收接口确实给整个本轮的二至七层

令 \(u=U_3\) 及 \(s=\max(t_2,t_3)\le T\)。由 (1)，
\[
 u\ge v>BH,\qquad B^2H<Bu.
\]
因此 [M84 THEORY §3](../round84_four_label_square_root/THEORY.md) 的早期构造可取 \(D=B\)：它给同一条实际原链
\[
 P_2\preceq P_3\preceq P_4\preceq P_5,\qquad |P_k|\le k,
\]
满足
\[
 \frac{R(P_k)}{U_k}\le48sB\quad(k=2,3,4),\qquad
                         R(P_5)\le8sv.                           \tag{6}
\]
这是定点调用已接收的早期接口，不是调用 M84 另一个独立全链后再逐层拼接。

取 \(P_6=P_7=P_5\)。允许闲置容量，并且每个 \(k=5,6,7\) 都有 \(U_k\ge U_7>v/B\)，所以
\[
                  \frac{R(P_k)}{U_k}<8sB\quad(k=5,6,7).          \tag{7}
\]
至此二至七层是一条固定原链；唯一新增任务是把真实八层原对与它相容。此接口未使用 \(G\)，更未把含 \(G\) 的旧结论改为 \(T\)。

## 3　原最优八端与固定指标映射

任一至多八胞原分区可逐次拆出整原行，细化为恰八胞而风险不增。九行恰八胞必由一个原对及七个单行组成。因此
\[
 U_8=H+\delta_*,\qquad
                      \delta_*=\min_{i\ne j}\delta_{\{i,j\}}.    \tag{8}
\]
这是有限原菜单的解析结构证明，没有执行原对枚举或风险评价。原最优值取到；不必预设任意给定最优端已饱和。

固定同一个对 \(e=\{i,j\}\) 及方向 \(j\to i\)。在原指标集上定义
\[
 f(j)=i,\qquad f(\ell)=\ell\quad(\ell\ne j).
\]
对 (6)–(7) 的每层取
\[
 \widehat P_k=\{f^{-1}(A):A\in P_k,\ f^{-1}(A)\ne\varnothing\},
                      \qquad k=2,\ldots,7.                      \tag{9}
\]
也就是在每一层将整行 \(j\) 送往整行 \(i\) 所在的祖先；若二者本来同胞，该层不动。

同一个逆像运算保留细化关系，并且只可能删掉空 donor，故
\[
 \widehat P_2\preceq\cdots\preceq\widehat P_7,\qquad
                         |\widehat P_k|\le|P_k|\le k.
\]
所有 \(\widehat P_k\) 都把 \(i,j\) 放在同一胞。于是
\[
 P_8^e=\{\{i,j\}\}\cup\{\{\ell\}:\ell\notin\{i,j\}\}
\]
细化 \(\widehat P_7\)，风险正是 \(H+\delta_e\)。这已是一条真实二至八层原链。没有先构造第九层单行态再反向合并，没有临时增加容量，没有改变后验或复制、拆分原行。

## 4　整行 donor 内部熵抵消：质量支与零超额支

只看一层中二行分开的情形。令 recipient 向量为 \(C\)，其中含 \(x_i\)；donor 向量为 \(D\)，其中含 \(x_j\)。齐次熵超可加给
\[
 F(D)\ge F(D-x_j)+F(x_j).
\]
而来源二元熵上界给
\[
 F(C+x_j)\le F(C)+F(x_j)+\Phi(|C|,y).
\]
因此原行 \(j\) 的完整内部熵确实取消，得到
\[
 R(\widehat P_k)\le R(P_k)+\Phi(|C|,y)
                 \le R(P_k)+h_2(y)
                 \le R(P_k)+B^2y.                               \tag{10}
\]
第二步用 \(|C|\le1-y\) 和 \(\Phi\) 单调性；末步用
\[
 h_2(y)\le y\ln(1/y)+y,\qquad y\ge\gamma.
\]
故每个原对都给
\[
 \tau_9\le\max\left\{r_e,\ 48TB+\frac{h_2(y)}{U_7}\right\}
          \le\max\left\{r_e,\ 48TB+\frac{B^2y}{U_7}\right\}.       \tag{11}
\]
若同一最优原对的较小行满足 \(By\le TU_7\)，则 \(\tau_9\le49TB\)。

若进一步有联合向量逐坐标支配 \(x_j\le x_i\)，则 \(C+x_j\le2C\)。由 \(F\) 逐坐标单调及齐次性，
\[
 F(C+x_j)\le2F(C),\qquad R(\widehat P_k)\le2R(P_k).
\]
于是
\[
                    \tau_9\le\max\{96TB,r_e\}.                   \tag{12}
\]
最优末对给 \(96TB\)。相同后验、较小质量行送较大行是其特例；闭坐标零不产生困难。

## 5　联合向量超额的完整熵支付

仍取 \(x\ge y\)，令
\[
 r=(x_j-x_i)_+,\qquad |r|=\eta_e.
\]
recipient 含 \(x_i\)，因此逐坐标有
\[
                    C+x_j\le2C+r.
\]
利用齐次性、单调性及来源熵，
\[
 \begin{split}
 F(C+x_j)
 &\le2F(C)+F(r)+\Phi(2|C|,\eta_e)\\
 &\le2F(C)+F(r)+\Phi(2,\eta_e).
 \end{split}
\]
配合 §4 的 donor 抵消，可安全地写成
\[
       R(\widehat P_k)\le2R(P_k)+F(r)+\Phi(2,\eta_e).               \tag{13}
\]
\(r\) 仅是分析中的非负标签向量；它不是新增原输入，也不享有质量下界 \(\gamma\)。

设 \({\rm TV}=\frac12\|p_i-p_j\|_1\)。由于 \(x\ge y\)，
\[
                 0\le\eta_e\le y\,{\rm TV}\le y\le(x+y)/2.        \tag{14}
\]
下面证明残量熵由原对完整风险支付：
\[
                         F_e\ge\eta_e\ln(y/\eta_e).               \tag{15}
\]
\(\eta_e=0\) 时右侧定义为零。否则令 \(M=x+y\)，取原对聚合后验的任一 MAP 坐标 \(c\)，非主质量为
\[
 D=x(1-p_i(c))+y(1-p_j(c))
   \ge y\bigl[(1-p_i(c))+(1-p_j(c))\bigr]
   \ge y\,{\rm TV}\ge\eta_e.
\]
若 \(D\le M/2\)，二元熵在 \([0,1/2]\) 单调，故
\[
 F_e\ge M h_2(D/M)\ge M h_2(\eta_e/M)
             \ge\eta_e\ln(M/\eta_e)\ge\eta_e\ln(y/\eta_e).
\]
若 \(D>M/2\)，原对的最大概率小于 \(1/2\)，于是
\[
 F_e\ge M\ln2,\qquad
 \eta_e\ln(y/\eta_e)\le y/e\le M/(2e)<M\ln2.
\]
这证明 (15)，包括后验有零或 MAP 并列的边界。

四标签给 \(F(r)\le\eta_e\ln4\)。又因 \(0<\eta_e\le1\)，
\[
 \Phi(2,\eta_e)
 =2\ln(1+\eta_e/2)+\eta_e\ln(1+2/\eta_e)
 \le\eta_e\ln(1/\eta_e)+(1+\ln3)\eta_e.
\]
结合 (15)、\(y\ge\gamma\) 得
\[
 \begin{split}
 F(r)+\Phi(2,\eta_e)
 &\le\eta_e\ln(y/\eta_e)
       +\eta_e\ln(1/y)+(1+\ln12)\eta_e\\
 &\le F_e+(B^2+\ln12)\eta_e
 \le F_e+2B^2\eta_e.                                             \tag{16}
 \end{split}
\]
最后一步仅用 \(B^2\ge1+\ln9>\ln12\)。这里从未对可能很小的 \(\eta_e\) 误用 \(\eta_e\ge\gamma\)。

(13)–(16) 给同一实际链的每层界
\[
                      R(\widehat P_k)\le2R(P_k)+F_e+2B^2\eta_e. \tag{17}
\]
代入原价格 (6)–(7)，并用 \(U_k\ge U_7\) 得 (3)。若末对最优，则 \(F_e\le U_8\le U_k\)，所以附加完整对费每层至多一，而 \(TB\ge1\)，由此得到 (5)。

两方向超额之差等于质量差 \(x-y\)，因此把较小行送往较大行最小化正部质量。等价地，
\[
 \eta_e=\frac{\|x_i-x_j\|_1-|m_i-m_j|}{2}.
\]
这是同一固定方向的选择，不是各层分别挑方向。

## 6　原 Jensen 差、Pinsker 及可重选末对

令 \(\bar p=(xp_i+yp_j)/(x+y)\)。原对 Jensen 增量满足
\[
 \delta_e=xD(p_i\Vert\bar p)+yD(p_j\Vert\bar p).
\]
混合后验在两原行支持上为正，所以没有非法的无穷差。标准 Pinsker 不等式按自然对数为 \(D(p\Vert q)\ge2{\rm TV}(p,q)^2\)。由
\[
 {\rm TV}(p_i,\bar p)=\frac{y}{x+y}{\rm TV},\qquad
 {\rm TV}(p_j,\bar p)=\frac{x}{x+y}{\rm TV},
\]
得
\[
            \delta_e\ge\frac{2xy}{x+y}{\rm TV}^2\ge y\,{\rm TV}^2.
\]
因此
\[
             \eta_e\le y\,{\rm TV}\le\sqrt{y\delta_e},\qquad
                         \eta_e\le\sqrt{\delta_e/2}.              \tag{18}
\]
后一式使用
\[
 y^2{\rm TV}^2\le
 \frac{y(x+y)}{2x}\delta_e\le\delta_e/2
\]
以及 \(x+y\le1,\ y\le x\)。根号必须覆盖 \(\delta_e/2\)，不是 \(\sqrt{\delta_e}/2\)。

对任何达到 (8) 的同一原对，
\[
 U_8-H\le2(TU_7/B)^2
 \quad\Longrightarrow\quad
 B\eta_e\le TU_7
 \quad\Longrightarrow\quad
                              \tau_9\le99TB.                     \tag{19}
\]
若 \(U_8=H\)，则最优对的两后验相同；选小质量行向大行迁移，有 \(\eta_e=0\)，由 (12) 得更紧的 \(96TB\)。

不必强制最优末对。对任一真正原对，若其末层 \(H+\delta_e\) 稍贵但超额足够小，可以直接使用 (4)。证明只需
\[
 F_e\le H+\delta_e\le KTB\,U_8\le KTB\,U_7,
 \qquad 2B^2\eta_e\le2LTB\,U_7.
\]
所以 \(K=L=1\) 的 \(99TB\) 子域可以由一个非最优末对见证。不能用某一对的低 \(r_e\) 配另一对的小 \(\eta_e\)。

所有这些界都保留原 \(H\)、完整 \(T\) 与原八层分母。无需 \(G\)、保 MAP 七端、M91 特定九行核型或 M93 的相反截点。

## 7　未闭合处与真实发展记录

由 (5)，若真的存在 \(\tau_9/(TB)\to\infty\) 的合法负族，那么沿该族每个原最优八层对都必须具有
\[
 \frac{B\eta_e}{TU_7}\longrightarrow\infty
\]
的统一最小值发散；(11) 也迫使最优对的较小质量相应无法小付。再由 (18)，必要地
\[
                  \frac{B\sqrt{U_8-H}}{TU_7}\longrightarrow\infty.
\]
这些只是实际原链上界推出的必要条件，未给真实负族，也未证明冻结域不允许它们。一般全部相邻 \(t_k\) 目前仍未自动支付某一个末对的超额。

本作者真实首稿曾研究两迁移方向按 \(x/(x+y)\)、\(y/(x+y)\) 混合的分析账目：期望标签向量等于把两原后验平滑至共同均值后保留旧分区的向量，凹性给期望风险上界。这不是物理分流。拟议的
\(\sqrt{B^2\delta R}+B^2\delta\) 平滑风险比较尚未证明，本文不把它列为结果。

首稿还曾写“原 \(U_8\le U_k/B\) 或可支付整个前缀”。这一范围推用过宽：实际只对 \(k\le4\) 有
\[
 U_8\le v/B\le U_k/B;
\]
对 \(k=5,6,7\) 仅知 \(U_8<U_k\)，没有额外 \(1/B\)。根作者指出后，本作者确认并停止该全域推断。即使上述平滑式后来成立，按现有粗估计仍不能直接付晚层。本次首次全文前的尺度／范围纠正已写入实际发展文件，真实首稿原字节保留。

不同 \(t_6,t_7\) 的原见证不共享七端，不能靠各自低价逐层拼接；本稿通过固定指标映射避免这一问题，但没有证明它覆盖整个冻结域。固定迁移模板失败也不等于原 \(\tau_9\) 负端。

## 8　来源、成本与保存阶段

已完整读取本轮 QUESTION、DISPATCH、DISPATCH_MESSAGE、PROTOCOL、RULES_FROZEN、INPUT_FREEZE。定点来源包括 M101 已接收主稿与范围文件、M91 QUESTION／接收／positive_note、M93 QUESTION／接收，以及 M84 QUESTION 与本稿实际调用的 THEORY §3。旧结果仅按接收范围引用，不重审或修改旧稿。CONTINUE167 已读；本稿写入前 live STOP 与 PAUSE_AFTER_CURRENT 均不存在。

真实阶段为：

1. chain_prefix_first_draft.md：初始平滑设想与已知前缀。
2. chain_prefix_development.md：共同作者已证超额路线及首稿尺度纠正。
3. chain_prefix_note.md：本件首次完整稿。
4. 两份逐阶段 exact diff 分别保存。首稿和发展稿均未被覆盖。

发展阶段：尺度／范围过推纠正 1 项；未证明的平滑设想作为未闭尝试保留。首次完整稿写入前有 1 次工具输入封装解析失败，未执行文件写入，计行政格式重试 1、科学失败 0。首次完整稿后修改批次为 0，科学纠错／范围／显示修改均为 0。

本文作者未执行科学数值、源风险计算、实例、原对或分区枚举、扫描、采样、仿真、训练、外检、安装、付费、上传；全部为 0。文件读取、hash、diff 与显示检查只用于行政保管。未启动正式复核，未派后继，未触碰全局控制或其他轮文件。

结果范围：新的完整链相容性及显式子域已经证明；整个 M102 原域的正负主问仍开放。外部原创性、实际求解效率、候选读取／评价／拒绝／选路／精度／日志／存储和部署成本不由这些存在性不等式自动支付。
