# M46：首两单胞实际末边证书类的完整八源三次根上界

P09-M46-SINGLETON-BOTTOM；RESUME11；2026-10-27。

本轮冻结证书类的上界闭合：
\[
\boxed{\tau_8\le8s[1+\log(1/\gamma)]^{1/3}.} \tag{1}
\]
取原 \(s=2T_8\)，得到
\[
\boxed{\tau_8/T_8\le16[1+\log(1/\gamma)]^{1/3}.} \tag{2}
\]
要求同源实际P2/P3以及首两胞为1、2的同一低价6/7边。
不预设额外廉价对、中层形状或独立边相容性。
本结果不覆盖末边第二胞跨23/234的其他M45分支，
不宣布全M45、全G8或本子类匹配下界。

## 1. 冻结对象与已接收入口

恰八个不可分原子，\(m_i\ge\gamma>0,\sum_i m_i=1\)，
\(0<\gamma\le1/8\)，有序二元后验允许端点并列。
所有风险是自然对数Shannon TOTAL：
\[
R(A)=M_Ah(x_A),\quad R(P)=\sum_{A\in P}R(A),\quad
h_i=R(i),\quad H_0=\sum_i h_i,\quad
d_A=R(A)-\sum_{i\in A}h_i .
\]
\(S_e\) 表示只保留相邻原对e的精确七胞分区，
\(\rho_e=R(S_e)=H_0+d_e\)。
原 \(U_2,\ldots,U_7\) 允许非连续胞和确定性at-most平坦分区，
\(v=U_7>0\)。\(\tau_8\) 优化同一完整2/3/4/5/6/7嵌套链；
\(T_8\) 是五条真实相邻最优价格的最大值。

记
\[
p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v,\quad
\mu=U_5/v,\quad\nu=U_6/v,\quad
b=[1+\log(1/\gamma)]^{1/3},\quad k=R(12)/(sv).
\]
已给
\[
p\ge u\ge\lambda\ge\mu\ge\nu\ge1,\quad
H_0\le v,\quad p\le2b^3,\quad b\ge1. \tag{3}
\]
共同 \(s\ge2T_8\ge2\) 支付实际
\[
P_2=12|345678,\quad P_3=12|3|45678,\quad
R(P_2)\le sU_2,\quad R(P_3)\le sU_3, \tag{4}
\]
以及同一实际精确区间边
\[
Q_6=1|2|F_1|F_2|F_3|F_4\to Q_7,\quad
R(Q_6)\le sU_6,\quad R(Q_7)\le sv,\quad F_1F_2F_3F_4=345678. \tag{5}
\]
其他实际相邻边各自独立，不能拼端点。

[M45完整接收](../round45_two_six_tail/COORDINATOR_ACCEPTANCE.md)
与 [M45主稿](../round45_two_six_tail/THEORY.md) 已证：
\(\lambda\le8b\) 或 \(u\le b^2\) 时 \(\tau_8\le8sb\)。
在本轮(5)分支，反设
\[
\tau_8>8sb \tag{6}
\]
进一步迫使
\[
\lambda>8b,\quad u>b^2,\quad k>5b\lambda,\quad
\nu>\frac{343}{64}\frac{b^3\lambda^3}{p^2}
\ge\frac{343}{256}\left(\frac{\lambda}{b}\right)^3,\quad
\lambda<\frac32b^{5/4}. \tag{7}
\]
这些来自M45三条各自完整链，是已接收输入，不作为本轮新成果。
特别 \(p\ge u\ge k>5b\lambda\)。
任何实际P2三胞细化的价格/s不超过
\[
p/u<2b. \tag{8}
\]

本轮使用已接收有序三聚合乘积及方向界：
\[
R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC), \tag{9}
\]
\[
J(A,B)\le b^3\min(Z_A,Y_B),\quad
R(AB)\ge c_0\min(Z_A,Y_B),\quad c_0=2\log2, \tag{10}
\]
其中 \(J(A,B)=R(AB)-R(A)-R(B)\)，
\(Y_A=\sum_{i\in A}m_ix_i,\ Z_A=\sum_{i\in A}m_i(1-x_i)\)。
只用实际有序聚合、原质量和完整风险。
见 [M41工具接口](../round41_split_left_triple/THEORY.md)。

## 2. 新末层完成引理：U4尺度五胞也能支付原U5/U6/U7

(7)给出新的预算重组：
\[
\boxed{
\frac{\lambda}{\mu}\le\frac{\lambda}{\nu}
<\frac{256b^3}{343\lambda^2}
<\frac4{343}b<\frac b{85}.
} \tag{11}
\]
因此U4尺度的五胞层不再必须具有U5尺度风险，
也无需经过原给定Q6；原分母仍逐层保留。
详见 [merge_budget_note](merge_budget_note.md)。

设W5是实际精确区间五胞分区，满足
\[
R(W_5)\le s\lambda v. \tag{12}
\]
它本身在第五层的价格/s至多 \(\lambda/\mu<b/85\)，
其任意精确六胞细化在第六层的价格/s至多 \(\lambda/\nu<b/85\)。

若W5某胞含原对e且 \(\rho_e\le2sbv\)，
可选保留e的精确六胞细化，再到 \(S_e\)：
\[
W_5\to W_6\to S_e. \tag{13}
\]
这些细化存在，因为 \(S_e\) 是W5的七胞细化；
在其间选择一次合并所确定的六胞层即可。
第七层实际由给定的 \(\rho_e\) 支付为至多2sb。

若W5有一个至少含三个原子的胞，选其中连续三个原子a、b、c。
取W6为该三原子胞及其余五个单胞，恰六胞且细化W5。
由(9)，
\[
R(ab)R(bc)\le(h_a+h_b+h_c)R(abc)\le s\lambda v^2.
\]
选择实际较小的一对e，得到
\[
\rho_e\le v+v\sqrt{s\lambda},\qquad
\frac{\rho_e}{sv}\le\frac1s+\sqrt{\lambda/s}
<\frac12+\frac{\sqrt3}{2}b^{5/8}<2b. \tag{14}
\]
于是 \(W_5\to W_6\to S_e\) 的原第五、第六、第七层全部已付。
此处允许换末对，但没有回改前层标签，也没有把第七层当免费追加。

## 3. 新实际第四层归约：仅留下一个交错形状

真实相邻区间化提供实际精确W4，\(R(W_4)\le sU_4=s\lambda v\)。
由 \(k>5b\lambda\)，
\[
R(12)>5bsU_4>R(W_4),
\]
所以W4不能有胞包含12，其首胞必为1。
余形状恰为相容P2的 \(1|2|A|B\)，或跨2|3的 \(1|2C|D|E\)。

### 3.1 W4为1|2|A|B

取完整前四层
\[
P_2\to12|A|B\to W_4.
\]
第三层为P2细化，由(8)支付；第四层在s内。
A、B划分六个原子，至少一胞含三个原子。
可选择一个精确五胞细化W5仍保留至少三原子胞，
随后用第2节完成原第六、第七层。
所有六层不超过2sb，矛盾于(6)。

### 3.2 W4为1|2C|D|E，且C、D、E不全是双胞

这里 \(CDE=345678\)，取实际五胞细化
\[
W_5=1|2|C|D|E,\qquad R(W_5)\le s\lambda v.
\]
右三输入完整和至多 \(s\lambda v\)，原父345678由spv支付。
(9)选择一个实际相邻合并V2，增量至多 \(sv\sqrt{\lambda p}\)。
完整前五层为
\[
P_2\to12|V_2\to1|2|V_2\to W_5. \tag{15}
\]
第三层由(8)支付；第四层的完整风险为 \(R(W_5)+j\)，
故其价格/s至多
\[
1+\sqrt{p/\lambda}<1+b/2<2b. \tag{16}
\]
第五层由(11)支付。
因为C、D、E非空、总共六个原子且不全是双胞，至少一个含三个原子；
由第2节补付第六、第七层，完整链又不超过2sb。

所以反设(6)时，唯一未被上述新链排除的实际W4形状是
\[
\boxed{W_4=1|234|56|78.} \tag{17}
\]
这不是把形状穷尽当科学成果；归约的实质是(11)–(16)
在原U5/U6/U7下支付实际中层和可换末对。
全部归约见 [crossing_fifth_note](crossing_fifth_note.md)。

## 4. 新交错交换：测试34，昂贵时改为保留23

详见 [interleaving_note](interleaving_note.md)。
在唯一剩余(17)中，构造
\[
W_5=1|2|34|56|78,\qquad R(W_5)\le s\lambda v.
\]

### 4.1 若34末层在2sb内

若 \(\rho_{34}\le2sbv\)，
对实际右三输入34、56、78用同一原spv父，按(15)构造前四层；
接W5后，保持34细化到六胞，再到 \(S_{34}\)。
第5、6层由(11)支付，第7层由实际 \(\rho_{34}\) 支付，
整条完整链不超过2sb，反驳(6)。

### 4.2 否则234三胞乘积实际支付23

剩下 \(\rho_{34}>2sbv\)。
因为 \(\rho_{34}\le v+R(34)\) 且 \(sb\ge2\)，得到
\[
R(34)>sbv>0. \tag{18}
\]
实际W4支付 \(R(234)\le s\lambda v\)，原基线支付
\(h_2+h_3+h_4\le v\)。只对这三个原子应用(9)：
\[
R(23)R(34)\le(h_2+h_3+h_4)R(234)\le s\lambda v^2.
\]
由明确正的(18)得
\[
\boxed{R(23)<\lambda v/b,\qquad \rho_{23}\le v+\lambda v/b.} \tag{19}
\]
这是新实际风险交换，不是把W4的U4预算直接改成U7预算，
也不要求Q7原先保留23。

### 4.3 新粗层与共同第三层都保留原费用

两个粗祖先为
\[
C_L=123|45678,\qquad C_R=1|2345678.
\]
相对原P2的风险差分别为
\[
J(12,3)-J(3,45678)\le b^3Y_3,\qquad
J(2,345678)-J(1,2)\le b^3Z_2.
\]
用(10)中的实际R23选择一个固定C0，再用(19)与 \(p>5b\lambda\)，得
\[
\frac{R(C_0)}{sU_2}
\le1+\frac{b^3R(23)}{c_0spv}
<1+\frac{b^2\lambda}{c_0sp}
<1+\frac b{5c_0s}<2b. \tag{20}
\]
方向选择用的是Y3/Z2，由R23真实支付；
没有把R234错误用于同一坐标。

共同第三层为
\[
D_3=1|23|45678 .
\]
精确风险差 \(R(D_3)-R(P_3)=d_{23}-d_{12}\le R(23)\)，故
\[
\frac{R(D_3)}{sU_3}
<1+\frac{\lambda}{sbu}<2. \tag{21}
\]

### 4.4 三个真实右输入付清第四至第七层

取右三个实际输入 \(4,56,78\)。
其完整风险
\[
I=h_4+R(56)+R(78)\le R(W_4)\le s\lambda v,
\]
父45678由原P3支付为suv。
(9)选择相邻合并为V2，增量 \(j\le sv\sqrt{\lambda u}\)。
构造另一条实际完整六层链
\[
\boxed{
C_0\to D_3\to1|23|V_2
\to1|23|4|56|78
\to1|23|4|5|6|78
\to S_{23}.
} \tag{22}
\]
每一步真实细化，胞数为2、3、4、5、6、7。
第五层风险有
\[
R(1|23|4|56|78)=\rho_{23}+d_{56}+d_{78}
\le\rho_{23}+s\lambda v. \tag{23}
\]
第四层再加真实j，其价格/s至多
\[
\frac{\rho_{23}}{s\lambda v}+1+\sqrt{u/\lambda}
\le\frac1{s\lambda}+\frac1{sb}+1+\sqrt{u/\lambda}<3b. \tag{24}
\]
这里 \(\lambda>8b,\ u\le2b^3\)，故平方根小于b/2。
第五、第六层分别除原mu和nu；
由 \(\mu\ge\nu\) 与(11)、(19)，两者价格/s均小于
\[
\frac1{s\nu}+\frac{\lambda}{sb\nu}+\frac{\lambda}{\nu}
<\frac12+\frac1{85s}+\frac b{85}<2b. \tag{25}
\]
最后一层实际由(19)及(7)支付：
\[
\frac{\rho_{23}}{sv}
\le\frac1s+\frac{\lambda}{sb}
<\frac12+\frac34b^{1/4}<2b. \tag{26}
\]
粗层与第三层已由(20)、(21)付清，
故完整(22)不超过3sb，再次反驳(6)。

第3节穷尽实际W4，第4节两支互斥且完备，所以反设(6)不可能。
这证明(1)与原归一化(2)。

## 5. 原范围、未宣称事项与成本

本轮只闭合(4)、(5)的M46实际证书类。
给定Q6/Q7用于取得已接收失败守卫；新见证可换成
不同但逐层相容的完整链。并非要求所有独立边共享中层。
没有把反设阈值8s当成新的固定s证书去调用其他子类定理。

首两胞不是1、2的其他实际末边，完整M45类、全G8和本子类匹配下界
均未被宣布解决；不推断神经网络宽度、FLOPs或训练优势。
没有证明或需要强接口 \(g\le C\mu\)，也未把其未证当反例。
旧M36强归约、旧压力族及其证书成员性不重跑。

原非连续at-most分母、端点并列、零单胞熵和 \(U_7>0\) 域始终保留。
所有新链精确覆盖原2至7层，除法仅在正原分母或(18)正因子上发生。
旧线去重依据已精读的
[M44原范围对照](../round44_eight_atom_gap/lower_and_obstruction_note.md)。
原全部数学最终核验、外部原创性和实际网络质量／规模／总成本义务保持。

科学数值秒数、批次、扫描、训练、科学数值内存、安装、付费和上传均0。
文档、控制、JSON、链接和哈希为行政核验。

