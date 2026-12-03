# R43 正向证明　整个低熵精度带上的同一付费历史

本稿处理冻结域的充分端。记 \(a=2^{-j},\ j\ge32,\ 1/j\le\varepsilon\le1/8\)，\(\Lambda=\ln(e/a)=1+j\ln2\)，原内部熵满足 \(a\le H_X\le16a\)。取
\[
                 c=2^{-24},\qquad C_M=88,\qquad C_J=128 .
\]
若 \(\eta\le c a\varepsilon^2/\Lambda\)，下面的确定性全信息规则输出一份原索引历史。它在每个正式容量满足 \(R_X(P_k)\le(1+\varepsilon/4)U_k(X)\)，同时满足
\[
 M\le88\varepsilon^{-1/4},\qquad
 J\le\min\{Q_N,128N\varepsilon^{-1/4}+10s^2\}
   \le\min\{Q_N,128(N\varepsilon^{-1/4}+s^2)\},
 \qquad S=N-3,\quad W\le K+1 .
\]
所有分母都是原具名原子可非连续、at-most \(k\) 分组的完整风险。

给定真有理源 \(X=(m,x)\)，按物理序执行有理加权保序合池。每行初始为一池，池值为其真成功质量与总质量之比；相邻左池均值不小于右池时合并并继续回看。最终最大等值池均值扩回原行记为 \(z_i\)。每池内部前缀的 \(\sum m_i(x_i-z_i)\) 非负，全池和为零。合池时这一性质由左右均值及新均值的夹逼保留。对任意非降报告，乘非增系数 \(\ln((1-q_i)/q_i)\) 后分部求和，可得真交叉熵至少为投影源交叉熵；池内常值时取等。再逐行以投影均值最小化，说明 \(z\) 达到题定的 KL 极小值。所有池均值都在 \((0,1)\) 内且有理，因为真行质量正、后验在开区间。

令 \(u_*=\min_i\min(x_i,1-x_i)\)，选
\[
 \beta=c\varepsilon^2(u_*/16)^2,\qquad
 y_i=(1-\beta)z_i+\beta\,{i\over N+1}.
\]
实际交给有序规划器的代理是全部原行 \(Y=(m,y)\)，其后验严格递增且为开区间有理数。由 \(h(x)\ge\min(x,1-x)\) 及熵窗上端，\(u_*\le H_X\le16a\)，故
\[
              0<\beta\le c a^2\varepsilon^2
                         \le c a\varepsilon^2/\Lambda .
\]
最后一步用 \(a\ln(e/a)\le1\)。设 \(p_{i1}=m_ix_i,\ p_{i0}=m_i(1-x_i)\)，\(q_{i1}=m_iy_i,\ q_{i0}=m_i(1-y_i)\)。每个 \(q\) 项至少为对应投影联合项的 \(1-\beta\) 倍，因此
\[
 D(p\Vert q)\le\eta-\ln(1-\beta)
           \le\eta+2\beta
           \le3c a\varepsilon^2/\Lambda .                                      \tag{1}
\]
此算法不计算 \(\eta\) 的实值，也不需要统一的最小后验界。

只在证明中设裁剪宽度 \(\theta=2^{-21}a\varepsilon^2\)。报告在 \([\theta,1-\theta]\) 内时，逐个标签的对数损失 \(f(i,b)\) 非负且至多
\[
 B=\ln(1/\theta)=j\ln2+21\ln2+2\ln(1/\varepsilon)\le3\Lambda .                    \tag{2}
\]
这一界对整带统一成立。由 \(\varepsilon\ge1/j\)，末项至多 \(2\ln j\)；对整数 \(j\ge32\)，有 \(2\ln j\le j\ln2\)，例如函数 \(j\ln2-2\ln j\) 在 \(j\ge32\) 上导数为正，且在 32 处等于 \(22\ln2>0\)。又 \(21\ln2\le j\ln2\)。因此将裁剪带来的新对数因子直接并入原 \(\Lambda\) 即可。

令 \(G\) 为原具名行的任意确定性分区，可有非连续胞。以 \(R_T^\theta(G)\) 表示源 \(T=X,Y\) 在该分区内各胞报告裁到上述区间时的最小完整风险。自由最优报告是各胞真均值。把低于 \(\theta\) 的均值 \(v\) 改报 \(\theta\)，额外损失是 \(\operatorname{kl}(v\Vert\theta)\le-\ln(1-\theta)\le2\theta\)；高端反射相同。按胞质量加权后，
\[
                   R_T(G)\le R_T^\theta(G)\le R_T(G)+2\theta .                  \tag{3}
\]
对于两源使用的同一组裁剪报告，用欧氏范数反三角不等式，
\[
 |\sqrt{\mathbb E_p f}-\sqrt{\mathbb E_q f}|
 \le\|\sqrt f(\sqrt p-\sqrt q)\|_2
 \le\sqrt{B D(p\Vert q)} .
\]
这里 \(\sum(\sqrt p-\sqrt q)^2\le D(p\Vert q)\) 由
\(-\ln t\ge2(1-\sqrt t)\) 逐项相加得到；联合表的所有项都正。对同一个胞内常值报告类取最小，平方根最优损失仍满足此界。由 (3) 分别向两个方向去裁剪，只需加一份 \(\sqrt{2\theta}\)。结合 (1)(2)，
\[
 \begin{split}
 |\sqrt{R_X(G)}-\sqrt{R_Y(G)}|
 &\le\sqrt{B D(p\Vert q)}+\sqrt{2\theta}\\
 &\le\bigl(3\cdot2^{-12}+2^{-10}\bigr)\varepsilon\sqrt a
   ={7\over4096}\varepsilon\sqrt a
   <{\varepsilon\sqrt a\over512}=:\Delta .
 \end{split}                                                                  \tag{4}
\]
同质量且同原索引使两源可用的所有 at-most \(k\) 分区族完全一致。对 (4) 取极小，得
\[
                 |\sqrt{U_k(X)}-\sqrt{U_k(Y)}|\le\Delta .                       \tag{5}
\]
这两步分别控制选中路径和原非连续基准。

在严格有序的显式有理 \(Y\) 上，运行 R30 的完整确定性规划与验收，精度取 \(\alpha=\varepsilon/16\)。它读取有理胞费包围、用固定格与扰动的容量 DP 选择有限候选、在交替切口链上生成真实 S/E；每个候选包括完整路由和逐次费用，失败候选另付计算。只需引用其较宽正式质量界
\[
                    R_Y(P_k)\le(1+\alpha)U_k(Y).
\]
R30 的 \(\alpha^{-1/4}=2\varepsilon^{-1/4}\) 给同一输出史的 \(M\le88r\) 与 \(J\le\min(Q_N,128Nr+10s^2)\)，\(r=\varepsilon^{-1/4}\)。因为始终在全部原行上规划，真质量、\(N\)、轻点数 \(s\)、每次 token 跨越的半开原子区间完全相同，代理费用就是每笔真实收费。

将该份路径在原真源各胞重新拟合。由 (4)(5) 以及 \(U_k(X)\ge H_X\ge a\)，
\[
 \begin{split}
 \sqrt{R_X(P_k)}
 &\le\sqrt{1+\varepsilon/16}\,[\sqrt{U_k(X)}+\Delta]+\Delta\\
 &\le\left[1+\varepsilon/32
       +(2+\varepsilon/32){\varepsilon\over512}\right]\sqrt{U_k(X)}\\
 &< (1+\varepsilon/16)\sqrt{U_k(X)}.
 \end{split}
\]
用了 \(\sqrt{1+v}\le1+v/2\)、\(2+\varepsilon/32<3\) 及 \(1/32+3/512=19/512<1/16\)。平方后，
\[
 R_X(P_k)<(1+\varepsilon/8+\varepsilon^2/256)U_k(X)
            \le(1+\varepsilon/4)U_k(X).
\]
因此整条路径具有足够余量。该推导对每个正式 \(k\) 同时成立。

执行时每次 E 合并原相邻两胞，建立单个缓冲，按原协议在旧态、合并态和重分态之间服务，恢复同一个永久 token。每阶段恰有一次 S；初态仅一次免费两胞选择。原 \(S=N-3\)，驻留 \(W\le K+1\)。第 \(K\) 阶段的入口、缓冲创建及释放、重复服务和重分/分裂前后均用真 \(U_K(X)\) 归一化，初态用 \(U_2(X)\)。每次收费引用原区间真质量，回访照算。

全源读入、保序合池的有理计算、严格化及复制原行、R30 的固定精度胞费近似、至多 \(N\) 个前缀终点及全部失败验收、选中史日志与路由写出，分别付费。R30 的 \(O((B_Y+2)^{32})\) 位界以显式代理总码长 \(B_Y\) 为参数，包括上述其内部工作，不使用无限精度对数 oracle。其余真源预处理和独立审计另计。承诺后审计按原 \(m,x\) 重算每笔收费与每个服务态；求原分母可仅在审计计算中按 \((x_i,i)\) 排序，再作 at-most 区间 DP。排序不改变实际物理路由。用有理上下包围逐步加精，使各态比值包围宽度至多 \(1+\varepsilon/8\)，由于 \(R,U_k\ge a>0\) 而终止，正式风险由
\((1+\varepsilon/4)(1+\varepsilon/8)<1+\varepsilon\) 认证。全源编码、排序、对数精度、DP、逐事件账本与路由核查另列。

本稿是充分端的解析构造，没有证明必要端。实际抽样、科学数值、实例或枚举执行、扫描、模拟、训练、R31、外检、安装、付款、上传均为零。项目数学终审、外部原创性、实际网络质量、规模和总成本仍单列。
