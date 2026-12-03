# M102 root 发展稿：坐标超额与原末层余量支付

本件在真实首稿后、首次全文前保存。原全域POSITIVE与真实全链NEGATIVE仍未闭合。科学执行全零。

## 已核的共同前缀与整行末对

M84§3在本域u>=v>BH、D=B给同一二至五层前缀：2..4原价<=48sB；第五层完整费<=8s v。保持至七层，由U5,U6,U7>v/B，后三层价<=8sB。s=max(t2,t3)<=T9，但T9定义仍含全部六个t_k。

对任一原对e=(i,j)，令mi>=mj=y。在每层把整行j同步移到i所在祖先，删空；原行不拆，层间嵌套且胞数不增。终八端取e加其余七单行，确细化修改后的P7，允许从至多五胞一次细分至八胞。无需执行九单例再回并。末层完整价r_e=(H+δ_e)/U8，不能漏付。

粗质量付款来自donor超可加取消F(j)和receiver质量<=1−y：
新增风险<=Phi(1−y,y)=h2(y)<=B²y。
故同一个原链价<=max{48sB+B²y/v,8sB+B²y/U7,r_e}。
最优末对的r_e=1，于是By<=T U7时给49TB。逐坐标xj<=xi时receiver加j向量<=2receiver，直接给96TB。

## finite_gate提出的更强坐标超额

写xi=mi pi、xj=mj pj，r=(xj−xi)_+，epsilon=|r|。任一含i的receiver C有
x_C+xj<=2x_C+r。
由F单调、齐次和二元混合上界，重派整行j后的完整风险
R'<=2R+F(r)+Phi(2,epsilon)。
r仅为分析向量，实际没有拆分原行；epsilon可以小于gamma甚至为0。

因mi>=mj=y，epsilon<=y TV(pi,pj)<=y。对pair聚合任一MAP，其非主联合质量至少y TV，故至少epsilon；epsilon<=y<=Mpair/2。二元粗化和最大概率分支给
F(pair)>=Mpair h2(epsilon/Mpair)>=epsilon ln(y/epsilon)。
再用y>=gamma，而非epsilon>=gamma，得到
F(r)+Phi(2,epsilon)<=F(pair)+(B²+ln12)epsilon<=F(pair)+2B²epsilon。
零epsilon按连续解释，且可直接回到96TB支配特例。

因此最优末对F(pair)<=U8且r_e=1时，
tau9<=97TB+2B²epsilon/U7。
若B epsilon<=T U7，则tau9<=99TB。此为真实同一P2..P8的原预算子域，不含G、不要求Dstar或保MAP末对。

## 原Jensen余量的可核充分条件

令delta*=U8−H=min原对δ。加权Pinsker给
δ_ij>=mj TV(pi,pj)^2
（mi>=mj），因而最优末对
epsilon<=sqrt(y delta*)<=sqrt(delta*/2)。
Pinsker须在附稿给二元粗化与Bernoulli KL二阶导>=4的简短自足证明，闭支持按连续处理；不作外检。

所以原量条件
U8−H<=2(T U7/B)^2
足够得到99TB完整链；这不需要先识别G或认证Dstar。U8=H时最优对后验相同，重行联合向量支配轻行，给96TB。

若真正原全链负族tau9/(TB)发散，以上真实上界迫B sqrt(U8−H)/(T U7)发散；更精确，对所有最优末对中的最小可用坐标超额epsilon_*，B epsilon_*/(T U7)必须发散。它们是必要条件，不能当作真实源构造或全部原链下界。

## 尚未闭合的分支

一般廉价末对的epsilon尚未由原完整T/U7控制。schedule尝试两方向期望/后验平滑：即便将来证明比较式，也须按5..7自身分母另付。原U8<=Uk/B仅对k<=4有保证，5..7只有U8<Uk；不能把这项范围过推用于全域闭合。该共同作者的早期过推已指出并将在其真实发展稿保留修正，首稿不追改。

真实九行负族仍要排除所有末对及所有约束前缀；本轮没有只给坏M8或含G旧界冒充原T预算。M91、M93原条件界继续只作范围对照。两作者将保存首次全文，根稿再整合已证lemma，保持严格部分口径。
