# R51 POOL 真实发展首写

角色为独立作者分量，不是正式复核。先完整读取本轮 QUESTION、DISPATCH_MESSAGE、双协议，读取 R50 COORDINATOR_ACCEPTANCE、THEORY、FAILED 和 FLOW_AUTHOR。仅使用原完整源、同一未经平滑真 Z；科学数值、实例、PAVA/DP、切口评价或枚举、采样、扫描、模拟、训练、R31、外检、安装、付费、上传均为零。写前 live CONTROL 的 research_paused=false、pause_request.active=false，根/live/本轮 STOP 不存在。

最初考察 R50 的 E_rs=(w_r+w_s)J_rs/W。单用 J_rs≤J_B 后相加会产生 q−1，故不能作为本轮闭合预算。思路转向直接保留远流所需的能量，而不要求每条边的完整成对 Jensen 损失都可求和。这避免了成对均值与全池均值不一致产生的小质量对数。

首个已闭合的发现如下。固定同一真池，来源均值 t_r 有序，任意交点 b_rs 位于 t_r 与 t_s 之间，δ_rs=t_s−t_r、v_rs=b_rs(1−b_rs)、κ_rs=w_rw_s/W。定义

    D_rs = κ_rs δ_rs² / (v_rs+δ_rs).

令 ψ(t)=(sqrt(t),sqrt(1−t))，H²(x,y)=||ψ(x)−ψ(y)||²。中点 m=(x+y)/2 满足 v(m)≤v(b)+|x−y|；逐坐标有 (sqrt(x)+sqrt(y))²≤2(x+y)，因此

    H²(x,y) ≥ (x−y)²/[4m(1−m)],
    (x−y)²/[v(b)+|x−y|] ≤ 4H²(x,y).

全池加权 Hilbert 方差恒等式给

    Σ_{r<s}κ_rs H²(t_r,t_s)
      = Σ_r w_r||ψ(t_r)−ψ(z)||²
        − W||Σ_r(w_r/W)ψ(t_r)−ψ(z)||²
      ≤ Σ_r w_rH²(t_r,z)
      ≤ Σ_r w_rd(t_r||z)=J_B≤η_B.

故 Σ_{B,r<s}D_rs≤4η，完全无报告数因子。没有构造替代投影；ψ 只是解析嵌入，z 是原全池真均值。

若每条边取 0<w_rs≤v_rs，远池定义 δ_rs>w_rs，则

    F_rs,far≤(2v_rs/w_rs)Σ_{B far}D_rs,B.

特别 w_rs=u λ_rs v_rs 时，Σ λ_rs F_rs,far≤8η/u。这里使用一个共同 u；只对满足 uλ_rs≤1 的任意边子集求和也成立。尚未处理其余极大跨度边，也未把该远流结论宣称完整主桥。

随后要解决的第二个预算问题是 R50 单侧带质量 E_rs,w 的来源重复。单条边原最优性仅给 E≤32λw M_rc_r(1−c_r)/d²，直接相加仍会重复 M_rh(c_r)。可能的新结构是：原最优的相邻最低报告区间限制了来源均值 t_r，非相邻交点往往不可能有近池；可进一步证明若一条非相邻近边存在，其宽度已覆盖相邻报告间隔，随后利用近带兼容性、一次性同时改派及供体重拟合支付。当前没有把这种设想写成已证引理。

已向 root 及时发送上述全池能量恒等式和远流预算。主终点仍待来源近带及极端项统一求和；方法障碍不是真实优化风险反例。本发展文件为真实首写，不覆写；最终稳定推导另写 POOL_AUTHOR.md。
