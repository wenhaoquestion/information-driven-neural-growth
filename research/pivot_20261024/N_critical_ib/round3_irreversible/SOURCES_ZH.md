# N3：逐次精化与有限标签保留的量词

2026-10-25。已读 [CONTINUE11_IRREVERSIBLE_TOTAL_ZH.md](../../CONTINUE11_IRREVERSIBLE_TOTAL_ZH.md) 和 [DISPATCH.json](DISPATCH.json)。只核对下列两篇一手原文，不重审 N1/N2，不作一般 IB 综述或原创性认证；无数值、算术或训练程序。

## 本任务约束

N3 对每个 R 先固定旧随机通道给出的 $P_R(X,Z)$，再选单样本有限表示 T，要求

$$
Y-X-T,\quad I(X;T)\le R,\quad |\mathcal T|\le m,\quad
\exists\,g:\mathcal T\to\mathcal Z,\quad
\sum_{t:g(t)=z}P(X=x,T=t)=P_R(X=x,Z=z).
$$

g 是确定性函数，Z 的存储计入 T 的标签；后续编码仍可读取 X。固定旧通道不是只固定旧互信息点，也不是只要求存在随机核 $P(Z|T)$。这是 [N3 计划](../../CONTINUE11_IRREVERSIBLE_TOTAL_ZH.md) 的操作约束，不是以下文献的原定理。

## Equitz–Cover（1991）：渐近分层码与随机 Markov 条件

实际阅读：*Successive Refinement of Information*，IEEE TIT 37(2):269–275，作者 Stanford 存档的正式 PDF；读 §II Definition 2/3、§III Theorem 2 及其后 Codes for Successive Refinement（印刷页270–272）。[原文 PDF](https://isl.stanford.edu/~cover/papers/paper94.pdf)

Definition 2 对 i.i.d. 长度 n 源块，**存在一列**两级编码与解码函数；第一级消息与增量消息共同形成细描述，要求两级的渐近失真分别达到率失真界。Theorem 2 的条件是**存在**联合测试通道，使两边际各达相应率失真最优且

$$
p(\hat x_1,\hat x_2|x)
=p(\hat x_2|x)p(\hat x_1|\hat x_2),
\qquad X-\hat X_2-\hat X_1.
$$

末端退化核一般可随机；这不是要求单样本重建 $\hat X_1$ 必为 $\hat X_2$ 的确定性函数。其实际树码保留两级消息索引，后级解码读取两者，并按块长归一化的消息速率计费。[Definition 2、Theorem 2、§III.B](https://isl.stanford.edu/~cover/papers/paper94.pdf)

因此该定理不能直接认证“任意预先指定旧随机通道都可保持”，更不能把渐近码率等价改写成单样本总标签 m 的等价。这里只引用其 Markov/操作量词，未援引各失真族的具体可精化性结论。

## Charvin–Catenacci Volpi–Polani（2023）：已包含确定性嵌套，但不保留基数

实际阅读：*Exact and Soft Successive Refinement of the Information Bottleneck*，Entropy 25:1355，2023-09-19；作者机构库正式 PDF。读 §2.1 Definition 5、Proposition 1、§2.2 Proposition 4 的限制、§3.1 式(8)，以及 Appendix B.1–B.2 的定义和证明。其 λ 是原问题的互信息预算。[机构库原文](https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf)

**不能说经典 IB SR 没有确定性嵌套。**Definition 5 已要求存在 $T_1,S_2,\ldots,S_n$，使 $T_i=(T_{i-1},S_i)$ 各自是相应预算的 IB 最优表示。Proposition 1 等价地要求存在最优边际及其联合扩展，满足 $Y-X-T_n-\cdots-T_1$。这是联合存在量词，不是对所有给定旧通道的承诺。[Definition 5、Proposition 1](https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf)

等价证明的关键：Appendix B.1 将随机 Markov 链中的 $T_i$ 替换成

$$T'_i=(T_i,\ldots,T_1),$$

并保持 $I(X;T'_i)=I(X;T_i)$、$I(Y;T'_i)=I(Y;T_i)$。由此可确定性取回全部旧标签，**但证明不保持 $|\mathcal T_i|$**。N3 正是在这一步新增了总标签费用；不能把拼接旧标签视为免费。[Appendix B.1](https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf)

该文也研究固定边际：§3.1 在保持两个给定 $q(X,T_1),q(X,T_2)$ 的所有耦合中最小化 $I_q(X;T_1|T_2)$，得到 unique information。故不能笼统说经典分析从不固定旧通道；准确区别是该耦合优化未强制 $T_1=g(T_2)$，也未计算拼接后总标签受限的最优相关信息损失。[式(8)](https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf)

Appendix B.2 则使用联合设计的多层块编码，后级解码读取所有此前消息，并控制各层归一化速率；它同样不固定 N3 的单样本旧随机律。Proposition 4 的凸包刻画逆向还要求细表示解码矩阵的单射性，并检查边际一致性；即使得到随机兼容，也不能省略 N3 的确定性标签分组要求。[Appendix B.2、Proposition 4](https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf)

## 对本批证明的适用限制

经典结果已经提供随机退化、联合分层设计及保留互信息的确定性标签拼接。N3 应定位为在这些操作上**额外固定旧联合律并限制总标签数**的量化问题，不将“嵌套”本身作为新发现。上述结论没有直接给出 N3 的八标签必要性、四/七标签的严格 $R^2$ 亏损或分组极限泛函；这些需要本地全局证明，不能由 Markov 可兼容性或 unique information 为零代替。[N3 验收范围](DISPATCH.json)、[确定性拼接证明](https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf)

访问说明：两份 PDF 的文本可读；截图工具均未成功。2023 文的 PMC 入口遇验证、MDPI 入口返回 429，因此使用作者机构库全文。未逐页审计两文全部证明，也未审读其所有引用文献；本笔记只确认上述量词，不能作为外部新颖性认证。
