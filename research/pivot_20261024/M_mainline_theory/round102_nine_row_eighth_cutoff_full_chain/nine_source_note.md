# M102 九行作者稿：末对坐标超额与真实完整链

本稿得到新的末对相容性付款，但没有完成整个冻结域的正端，也没有认证真实全链负族。对任一原最优八端保留的原对 \(e=\{i,j\}\)，定向使 \(x=m_i\ge y=m_j\)，写联合标签向量 \(v_i=m_ip_i,v_j=m_jp_j\)，定义
\[
 \epsilon_e=\sum_{a=1}^4[v_j(a)-v_i(a)]_+ .
\]
实际把整个 \(j\) 行同步送往 \(i\) 的早层祖先，所得同一完整原链满足
\[
 \boxed{\quad \tau_9\le97T_9B+\frac{2B^2\epsilon_e}{U_7}.\quad} \tag{1}
\]
若 \(B\epsilon_e\le T_9U_7\)，即有 \(99T_9B\) 完整链。进一步，完全以原量表述的子域为
\[
 U_8-H\le2(T_9U_7/B)^2
 \quad\Longrightarrow\quad \tau_9\le99T_9B.                   \tag{2}
\]
零差 \(U_8=H\) 可取96。后文也允许付费重选非最优末对。所有结论均在本轮整个九行 \(D_8\) 中成立，无 \(D^*\)、\(G\)、同 MAP 合对或 M91 额外结构条件。

## 1　原对象和已付前缀

完整保持 [QUESTION.md](QUESTION.md) 的正有理具名不可分原质量、声明 \(\gamma\)、四坐标闭后验及所有非连续 at-most 原菜单。允许纯行、零支持、缺标签、重复和 MAP 并列。记
\[
 H=\sum_iF(i),\quad B^2=1+\ln(1/\gamma),\quad v=U_4,\qquad
 BH<v<B^2H,\quad U_7>v/B\ge U_8>0.
\]
\(T=T_9=\max_{2\le k\le7}t_k\) 不截短、不改成一条链的最优值。当前 \(H>0,T\ge1,B^2\ge1+\ln9\)。

按 M84 已收 §3 的 \(D=B\) 构造，因 \(U_3\ge v>BH\)，存在一条实际前缀
\[
 P_2\preceq P_3\preceq P_4\preceq P_5,\qquad
 \frac{R(P_k)}{U_k}\le48sB\ (k=2,3,4),\qquad R(P_5)\le8sv,     \tag{3}
\]
其中 \(s=\max(t_2,t_3)\le T\)。第六、第七层保持这个至多五胞态，由 \(U_k\ge U_7>v/B\)，
\[
                   R(P_k)/U_k\le48TB\quad(2\le k\le7).         \tag{4}
\]
这是同一前缀，尚未支付第八层；不是不同层独立最优的拼接。

## 2　末端精确表达只作工具

定义
\[
 h_i=F(i),\quad \delta_{ij}=F(ij)-h_i-h_j,\quad
 \delta_{ijk}=F(ijk)-h_i-h_j-h_k .
\]
它们非负。任一 at-most \(k<9\) 分区可在非单行胞内按原行细分至恰 \(k\) 胞，风险不增；原菜单有限，故最优值可以饱和达到。因此
\[
 U_8=H+\min_{i\ne j}\delta_{ij},                               \tag{5}
\]
\[
 U_7=H+\min\left\{
 \min_{\{i,j,k\}}\delta_{ijk},\quad
 \min_{\{i,j\}\cap\{r,s\}=\varnothing}(\delta_{ij}+\delta_{rs})
 \right\}.                                                   \tag{6}
\]
这是三行胞或两不交对的符号分类，没有执行原对或分区枚举。三行增量未被写成三个对增量之和。

真实七八边可同时饱和：先把细端补至八胞，再在新细胞的并组内把粗端细化至七胞。新粗端细化原粗端且粗于新细端，两个风险不增。对末对 \(e=\{i,j\}\)，令
\[
 L_e=\min\left\{\min_{k\notin e}\delta_{ijk},\quad
       \min_{f\cap e=\varnothing}(\delta_e+\delta_f)\right\}.
\]
于是
\[
 t_7=\min_e\max\left\{\frac{H+L_e}{U_7},
                            \frac{H+\delta_e}{U_8}\right\}.   \tag{7}
\]
该七端不必平坦最优，也不必是独立 \(t_6\) 使用的七端。

令 \(\kappa_e\) 为始终把 \(i,j\) 放在同胞的实际二至七层前缀的最小最大原价格。则
\[
 \tau_9=\min_e\max\{\kappa_e,(H+\delta_e)/U_8\}.                \tag{8}
\]
任一这种前缀可接末对加七单行；任一完整链的八端可饱和成一个原对，而前缀仍保留该对。因此 (8) 覆盖闲置容量及全部原链。它只是证明工具，不计本稿主要新进展，也不提供免费求解算法。

## 3　整行重定向的坐标超额

固定任意原对，定向 \(x=m_i\ge y=m_j\)。对任一原分区，把整个 \(j\) 送入 \(i\) 的胞；二者本已同胞则不动，空 donor 删除。对全部早层用相同去向规则。

这是原指标映射 \(j\mapsto i\)、其他指标保持所诱导的分区，因此原细化关系保持，胞数不增。全部新早层都把 \(i,j\) 放在同胞；末对加七单行细化新 \(P'_7\)，所以第八层可直接到达，未先借九单例再回并。

令
\[
 r=(v_j-v_i)_+,\qquad \epsilon=|r|=\epsilon_e .
\]
\(r\) 仅为解析向量，实际没有拆行或标签分流。原接收胞向量 \(C\) 包含 \(v_i\)，故
\[
                         C+v_j\le2C+r .
\]
完整齐次熵逐坐标单调，合并增费至多来源熵 \(\Phi\)。所以
\[
 F(C+v_j)\le2F(C)+F(r)+\Phi(2M_C,\epsilon)
             \le2F(C)+F(r)+\Phi(2,\epsilon).
\]
donor 删除行只降费，其余胞保持，得到
\[
                  R(P')\le2R(P)+F(r)+\Phi(2,\epsilon).         \tag{9}
\]
没有移动的情形仍满足此非严格界；若 \(\epsilon=0\)，新增项恰为零。

## 4　残差熵由真实原对支付

令 \(V=\operatorname{TV}(p_i,p_j)=\tfrac12\sum_a|p_i(a)-p_j(a)|\)。因为 \(x\ge y\)，
\[
 [yp_j(a)-xp_i(a)]_+\le y[p_j(a)-p_i(a)]_+,\qquad
                         0\le\epsilon\le yV\le y.             \tag{10}
\]
设 \(M=x+y\)，取原对聚合后验的任一 MAP \(c\)。其非主量满足
\[
 D=x[1-p_i(c)]+y[1-p_j(c)]\ge yV\ge\epsilon,                  \tag{11}
\]
因为 \(V\le[1-p_i(c)]+[1-p_j(c)]\)。同时 \(\epsilon\le y\le M/2\)。

若 \(D\le M/2\)，二元粗化及 \(h_2\) 在半区间递增给 \(F(ij)\ge Mh_2(\epsilon/M)\)。若 \(D\ge M/2\)，聚合最大坐标不超过一半，熵至少 \(\ln2\)，仍不低于 \(h_2(\epsilon/M)\)。因此
\[
               F(ij)\ge Mh_2(\epsilon/M)
                            \ge\epsilon\ln(y/\epsilon).       \tag{12}
\]
零残差按连续值0处理。

当 \(\epsilon>0\)，由 \(F(r)\le\epsilon\ln4\)、\(\epsilon\le1\)，
\[
 F(r)+\Phi(2,\epsilon)\le
                 \epsilon[1+\ln12+\ln(1/\epsilon)].
\]
只用真实原行 \(y\ge\gamma\)，把对数分成 \(\ln(1/y)+\ln(y/\epsilon)\)，由 (12) 得
\[
 F(r)+\Phi(2,\epsilon)
 \le F(ij)+(B^2+\ln12)\epsilon
 \le F(ij)+2B^2\epsilon.                                     \tag{13}
\]
最后因 \(B^2\ge1+\ln9>\ln12\)。残差可以远小于 \(\gamma\)；没有假设 \(\epsilon\ge\gamma\)，没有为残差定义新源。

## 5　同一个末对的完整原价格

对任意原对，(4)、(9)、(13) 与该末对八端构成同一完整链，给
\[
 \tau_9\le\max\left\{
 96TB+\frac{F(ij)+2B^2\epsilon_e}{U_7},\quad
                      \frac{H+\delta_e}{U_8}\right\}.         \tag{14}
\]
两项使用同一个 \(e\)，不能分别取最小值拼接。

这允许有价重选非最优末对。若固定绝对 \(K,L>0\) 下，存在同一个原对满足
\[
 H+\delta_e\le KTB\,U_8,\qquad B\epsilon_e\le L T U_7,
\]
则 \(F(ij)\le H+\delta_e<KTB\,U_7\)，所以
\[
                        \tau_9\le(96+K+2L)TB.                \tag{15}
\]
\(K=L=1\) 给99；不要求它精确达到 \(U_8\)，但两个预算必须同对支付。

若 \(e\) 达到原 \(U_8\)，则 \(\delta_e=U_8-H\)、\(F(ij)\le U_8<U_7\)，第八层价格为1。由 \(TB\ge1\)，(14) 推出 (1)，以及 \(B\epsilon_e\le TU_7\) 时的99。若 \(\epsilon_e=0\)，直接使用 (9) 的零新增项而不宽付 (13)，得
\[
                              \tau_9\le96TB.                  \tag{16}
\]

为得到完全原量的子域，自足证明一个二元比较。对两个分布 \(p,q\)，将正差坐标并为一类作二元粗化；Bernoulli KL 关于第一参数的二阶导为 \(1/[u(1-u)]\ge4\)，在参考点值和一阶导均零。因此
\[
                     D_{\rm KL}(p\Vert q)\ge2\operatorname{TV}(p,q)^2.
\]
零支持按连续或无穷情形处理。取 \(q=(xp_i+yp_j)/M\)，得
\[
 \delta_e=xD_{\rm KL}(p_i\Vert q)+yD_{\rm KL}(p_j\Vert q)
 \ge\frac{2xy}{M}V^2\ge yV^2.
\]
由 (10)，
\[
                         \epsilon_e\le\sqrt{y\delta_e}.        \tag{17}
\]
最优末对的共同 \(\delta_*=U_8-H\ge0\)，且 \(y\le1/2\)。所以
\[
         \tau_9\le97TB+\frac{\sqrt2 B^2\sqrt{U_8-H}}{U_7}.      \tag{18}
\]
条件 (2) 使 \(B\epsilon_e\le TU_7\)，因此99成立。零差 \(U_8=H\) 由 (17) 给零超额，再由 (16) 得96。纯行、缺支持和最优对并列均包含，原 \(\gamma\) 不变。

## 6　真实负族所必须排除的结构

在全部达到 \(U_8\) 的末对及质量定向中取 \(\epsilon_*=\min\epsilon_e\)。若本轮真正负族满足 \(\tau_9/(T_9B)\to\infty\)，(1)、(18) 必迫
\[
 \frac{B\epsilon_*}{T_9U_7}\longrightarrow\infty,\qquad
 \frac{B\sqrt{U_8-H}}{T_9U_7}\longrightarrow\infty.              \tag{19}
\]
这是对原完整链的必要结构，不仅是某个固定接口失败。还必须排除 (15) 中可付费重选的非最优末对；只坏最廉价一对不够。

这些必要条件没有认证源族。仍缺从全部真实相邻预算和九行结构自动控制某个可用末对的超额，或者构造一列真实九行源使全部可重选末对和前缀均昂贵。当前没有源实例、抽象标量可实现性或全链负族声明。

M100 真实九行族已由 F0 覆盖，不是本题负族；M91 只覆盖其额外必要条件域，M93 是相反容量七截点，M101 的含 \(G\) 界不能无证换成 \(TB\)。本稿的新链不以这些额外范围为假设。末层为真实第八层，所有原 \(U_2,\ldots,U_8\) 和全部 \(t_2,\ldots,t_7\) 保留。

## 7　真实历史、来源和成本

已读本轮五冻结、INPUT_FREEZE、CONTINUE167；开始时 live STOP/PAUSE 未见。M101 指定六源，M91 题面／接收／positive_note，M93 题面／接收及 M84 原 QUESTION/THEORY 均已读取。只调用已收范围，不再次正式复核；当前证明未调用 M93 条件引理。

[真实首稿](nine_source_first_draft.md) 写在超额引理出现前；[发展稿](nine_source_development.md) 保存主作者整行重派／零支配起点和本作者正残差付款。初始消息采用 \(r=(v_j-(y/x)v_i)_+\)，随后在首次全文前加强为更小的 \(r=(v_j-v_i)_+\)，计发展科学加强1项；不是已落盘完整稿修正。TV及原价格推论在作者交流中核算，主作者也独立写出 (2)，不重计独立成果。

一次首次全文 apply_patch 调用因补丁行缺前导符而在校验阶段拒绝，未创建或修改文件；本件才是实际首次全文。该事件为行政调用1次，不是科学执行或全文后修订。首次全文机械读回发现式 (6)、L_e 定义及式 (14) 共3处行末孤立反斜线，已同批改为显式空白命令，并更新本记录。真实首次全文保存在 [改前件](nine_source_before_display.md)，[精确差异](nine_source_display.diff) 保留本批全部变化。当前全文后批次1、显示修正3处、伴随历史更新1处，科学纠错和范围修正0；以后实际编辑仍须先留真实 before 与 exact diff。

作者核算不是唯一正式非作者复核，不派审查人。科学数值、源实例风险、原对／三行胞／分区／路径执行枚举、扫描、采样、模拟、训练、外检、安装、付费、上传全部0。数学分类和极小不是免费算法；读取后验、评价／拒绝、见证选择、精度、路由、日志、存储和实施另计。文件核验属保管。完整主问、一般 \(N\)、旧 \(M_8/D^*\)、数学终审、外部原创性及实际网络质量／规模／总成本仍开放；新暂停和 live STOP 优先，不开后继。

