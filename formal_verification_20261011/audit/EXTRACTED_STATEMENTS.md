
## manuscript/general_losses.tex:50
\begin{theorem}[Divergent endpoint slope]
\label{thm:gen-endpoint}
Suppose, in addition, that $\phi(x)=\phi(1-x)$ and
$\phi'(x)\to-\infty$ as $x\downarrow0$. Put
\[
 C=\phi(0)-\phi(1/2)>0,\qquad
 s_\varepsilon=-\phi'(\varepsilon),\qquad
 \delta_\varepsilon=\sqrt{C/s_\varepsilon}.
\]
There is a choice of positive $w_\varepsilon\le\varepsilon^2$ such
that the four-state source with masses
\[
 (p_A,p_C,p_D,p_B)=(c,w,w,c),\qquad c=(1-2w)/2,
\]
and posteriors
\[
 (\eta_A,\eta_C,\eta_D,\eta_B)
  =(\varepsilon,\delta,1-\delta,1-\varepsilon),
 \qquad w=w_\varepsilon,\quad\delta=\delta_\varepsilon,
\]
satisfies
\begin{equation}
 \rho_\phi
  \sim \frac{\sqrt{s_\varepsilon}}{2\sqrt C}
  \longrightarrow\infty
  \qquad(\varepsilon\downarrow0).
 \label{eq:gen-rate}
\end{equation}
All source and conditional label probabilities are positive for
sufficiently small $\varepsilon$.
\end{theorem}

## manuscript/general_losses.tex:220
\begin{proposition}[A comparison on intervals of bounded curvature]
\label{prop:gen-curvature}
Let all posteriors lie in a fixed compact interval
$J\subset(0,1)$, and suppose $\phi$ is twice continuously
differentiable there with
$0<m\le\phi''(x)\le M<\infty$. Define weighted squared-error
distortion by
\[
 E(\mathcal P)=\sum_{C\in\mathcal P}
                  \sum_{x\in C}p_x(\eta_x-\bar\eta_C)^2.
\]
Then every partition satisfies
\begin{equation}
 \frac m2 E(\mathcal P)\le D_\phi(\mathcal P)
                         \le\frac M2 E(\mathcal P).
 \label{eq:gen-curvature-comparison}
\end{equation}
For any collection of cardinalities whose optimal distortions
are positive, the minimum simultaneous hierarchy factors obey
\[
 \frac mM\rho_E\le\rho_\phi\le\frac Mm\rho_E.
\]
\end{proposition}

## manuscript/main.tex:210
\begin{lemma}[Flat stochastic encoders do not improve the benchmark]
\label{lem:flat}
For finite $X,Y$ and a fixed output budget $k$, the minimum of
$H(Y\mid Z)$ over all channels $X\to Z$ with at most $k$ states is
$R_k^*$.
\end{lemma}

## manuscript/main.tex:246
\begin{theorem}[Sharp deterministic and stochastic growth prices]
\label{thm:main}
The family \eqref{eq:parameters} satisfies
\begin{equation}
 \rho_{{\rm det},L}\sim\frac{\sqrt L}{2\sqrt{\log2}},
 \qquad
 \rho_{{\rm stoch},L}\sim\frac{\sqrt L}{4\sqrt{\log2}}.
 \label{eq:main}
\end{equation}
For all sufficiently large $L$, the unique flat optimal partitions, up to
cell labels, are
\[
 \cP_2^*=\{AC,DB\},\qquad \cP_3^*=\{A,CD,B\}.
\]
The deterministic formula also holds when every total risk in
\eqref{eq:det-price} is replaced by excess risk $D$.
\end{theorem}

## manuscript/main.tex:302
\begin{lemma}[Complete partition enumeration]
\label{lem:enumeration}
The seven two-cell partition costs are $2a,2b,q+r,t,t,u,u$.
The six three-cell partition costs are $a,a,b,b,r,q$.
\end{lemma}

## manuscript/main.tex:317
\begin{lemma}[The six costs and irreducible risk]
\label{lem:asymptotics}
Under \eqref{eq:parameters},
\begin{equation}
 a\sim w\delta L,\quad b\sim wL,\quad r\sim2w\log2,
 \quad t\sim wL,\quad q\to\log2,\quad u\to\log2,
 \label{eq:cost-asymptotics}
\end{equation}
and $B_0=2c h(w^2)+2w h(\delta)=o(w)$.
\end{lemma}

## manuscript/main.tex:385
\begin{proposition}[Exact eventual formula and Pareto frontier]
\label{prop:pareto}
For all sufficiently large $L$, $D_2^*=2a$, $D_3^*=r$ and
\begin{equation}
 \rho_{{\rm det},L}=\min\{\alpha_L,\beta_L\}.
 \label{eq:exact-det}
\end{equation}
Every deterministic hierarchy's vector of total-risk ratios at levels two
and three is coordinatewise at least one of
$(1,\alpha_L)$ and $(\beta_L,1)$, and both vectors are attainable.
\end{proposition}

## manuscript/main.tex:435
\begin{proposition}[Randomized hierarchy value]
\label{prop:randomized}
For sufficiently large $L$, the infimum over distributions on deterministic
hierarchies of
$\max_{k=2,3}\E R(\cH_k)/R_k^*$ equals
\begin{equation}
 \rho_{{\rm mix},L}
 =1+\frac{(\alpha_L-1)(\beta_L-1)}{\alpha_L+\beta_L-2}
 \sim\frac{\sqrt L}{4\sqrt{\log2}}.
 \label{eq:mix}
\end{equation}
\end{proposition}

## manuscript/main.tex:464
\begin{lemma}[Random-function converse for stochastic refinement]
\label{lem:stoch-lower}
Every pair of channels in \eqref{eq:markov} satisfies
\[
 \max_{k=2,3}\frac{H(Y\mid Z_k)}{R_k^*}\ge\rho_{{\rm mix},L}.
\]
\end{lemma}

## manuscript/main.tex:498
\begin{proposition}[Matching stochastic construction]
\label{prop:stoch-upper}
A three-state encoder and deterministic two-state coarsening attain
\[
 \max_{k=2,3}\frac{H(Y\mid Z_k)}{R_k^*}
 \sim\frac{\sqrt L}{4\sqrt{\log2}}.
\]
\end{proposition}

## manuscript/main.tex:556
\begin{theorem}[Four-state source-mass bound]
\label{thm:mass-bound}
If $|\mathcal X|=4$ and $p_x\ge\gamma>0$, there is a deterministic
hierarchy satisfying, simultaneously for $k=2,3$,
\begin{equation}
 D(\cH_k)\le10\{2+\log(1/\gamma)\}D_k^*,\qquad
 R(\cH_k)\le10\{2+\log(1/\gamma)\}R_k^*.
 \label{eq:mass-bound}
\end{equation}
The inequalities include zero-optimum cases without division.
\end{theorem}

## manuscript/main.tex:655
\begin{proposition}[Minimality and open-set robustness]
\label{prop:robust}
Four is the smallest source cardinality at which the deterministic
all-capacity hierarchy factor can exceed one. Two is the smallest
nontrivial target cardinality. For every finite $M$, a nonempty open set
of full-support four-by-two joint laws has both deterministic and
stochastic hierarchy price greater than $M$.
\end{proposition}

## manuscript/main.tex:688
\begin{proposition}[Exact reassignment cost]
\label{prop:recourse}
For the family \eqref{eq:parameters},
\[
 \operatorname{rec}(Z_2^*\mid Z_3^*)=w,
 \qquad H(Z_2^*\mid Z_3^*)=2w\log2.
\]
Splitting one cell and reassigning one input of mass $w$ connects the
optimal two- and three-cell partitions.
\end{proposition}

## phase2/manuscript/activation_observation.tex:26
\begin{proposition}[A parameter local minimum with unrepresented task information]
\label{prop:axis-local-min}
If
\begin{equation}
 0<\eta<\frac{\phi'(b_0)^2}{4|\phi''(b_0)|},
 \label{eq:axis-stability}
\end{equation}
the stated one-unit parameter vector is a local minimum of population
log loss on either task. It lies on a manifold of equivalent constant
predictors. Nevertheless
\[
 I_s(X;Y)=\log2-h(\tfrac12+\eta)>0,
 \qquad I_s(A;Y)=0.
\]
The entire laws of $(A,Y,R)$ are identical for the two tasks.
\end{proposition}

## phase2/manuscript/activation_observation.tex:99
\begin{theorem}[Exact observation-channel obstruction and attainable descent]
\label{thm:axis-observation}
Let $\Delta_s(\epsilon,v)=L_s(f_{\epsilon,v})-\log2$, and put
$d_j=d(|\epsilon v_j|)$. Then
\begin{equation}
 \Delta_s(\epsilon,v)
 =\frac12\left\{\log\cosh(d_1/2)+\log\cosh(d_2/2)\right\}
   +\frac{s\eta}{2}(d_1-d_2).
 \label{eq:axis-risk}
\end{equation}
Consequently:
\begin{enumerate}
\item Any possibly randomized controller whose entire task-dependent
observation consists of the population law of $(A,Y,R)$, or any number
of independent samples from that law, satisfies
\[
 \max_{s\in\{-1,+1\}}\mathbb E_s
       \Delta_s(\epsilon,v)\ge0.
\]
Here it may select both $\epsilon\ge0$ and the unit vector $v$ from
these observations. Expectations include its observations and randomness;
risk is evaluated on a fresh population input. The controller may also
decline to split, which gives zero change.
\item A controller with the input-residual second moment
$M_s=\mathbb E_s[(1/2-Y)XX^\top]$ can choose $v=e_2$ for $s=+1$
and $v=e_1$ for $s=-1$. For either task its exact gain is
\begin{equation}
 G(\epsilon,\eta)
 =\frac{\eta d(\epsilon)}2
  -\frac12\log\cosh\{d(\epsilon)/2\}
 \ge\frac{\eta d(\epsilon)}2-\frac{d(\epsilon)^2}{16}>0
 \label{eq:axis-gain}
\end{equation}
whenever $0<d(\epsilon)<8\eta$.
\end{enumerate}
\end{theorem}

## phase2/manuscript/activation_observation.tex:178
\begin{theorem}[Finite observations: sufficient and necessary sample order]
\label{thm:axis-samples}
Suppose the controller receives $n$ independent full pairs $(X_i,Y_i)$.
Define
\[
 U_i=(1/2-Y_i)(X_{i2}^2-X_{i1}^2),\qquad
 \widehat s=\operatorname{sign}\Big(\sum_{i=1}^n U_i\Big),
\]
with any fixed rule for a zero sum. Select the axis prescribed in
Theorem~\ref{thm:axis-observation} for $\widehat s$, with fixed
$\epsilon>0$ satisfying $d(\epsilon)<8\eta$. On either task,
\begin{equation}
 \mathbb P_s\{\Delta_s=-G(\epsilon,\eta)\}
 \ge1-\exp(-2n\eta^2).
 \label{eq:axis-sample-upper}
\end{equation}
Conversely, for any randomized procedure selecting a symmetric split
from $n$ full observations, if its probability of strict population
descent is at least $1-\delta$ on each task, where $0<\delta<1/4$,
then
\begin{equation}
 n\ge\frac{\log(1/(4\delta))}{-\log(1-4\eta^2)}.
 \label{eq:axis-sample-lower}
\end{equation}
For $0<\eta\le1/4$, the right hand side is at least
$3\log(1/(4\delta))/(16\eta^2)$.
\end{theorem}

## phase2/manuscript/high_order.tex:41
\begin{theorem}[A constrained weight--radius separation]\label{thm:boundary}
Under the preceding conditions:
\begin{enumerate}[label=(\roman*)]
\item For every fixed $p\in(0,1)$ and unit $v$,
\[
 R(f_{t,p})-\log2
   =K(v)\left(\frac{p}{1-p}\right)^2t^4+o(t^4)>0
\]
for all sufficiently small positive $t$. This positivity is uniform when
$p$ lies in any compact subinterval of $(0,1)$ and $v$ ranges over the unit sphere.
\item Choose $B(v)>0$ and let $p(t)=\kappa t^{d-4}$ for fixed $\kappa>0$.
Then
\begin{equation}\label{eq:jointlimit}
 R(f_{t,p(t)})-\log2
 =\{K(v)\kappa^2-\eta B(v)\kappa\}t^{2d-4}
    +o(t^{2d-4}).
\end{equation}
In particular, the choice
\[\kappa=\frac{\eta B(v)}{2K(v)}\]
gives strict descent with leading coefficient
\[ -\frac{\eta^2B(v)^2}{4K(v)}.\]
\item At the constant parent, the residual splitting matrix is zero.
More generally the derivatives in incoming weights of the label-dependent
part of the population loss agree with the independent-label law through
every order strictly below $d$.
\end{enumerate}
\end{theorem}

## phase2/manuscript/high_order.tex:147
\begin{proposition}[Raw score signal-to-noise cost]\label{prop:snr}
For the same even-parity law, let
$H_t(X)=\sigma(b+tV)-\sigma(b)-t\sigma'(b)V$ and estimate
$m_t=\E[(Y-1/2)H_t(X)]$ by an iid sample average. If $B(v)>0$, then
\[
 m_t=\eta B(v)t^d+O(t^{d+2}),\qquad
 \operatorname{Var}((Y-1/2)H_t)=2K(v)t^4+o(t^4).
\]
Thus the sample size needed for this estimator's standard error to be at
most $m_t$ is asymptotic to
$2K(v)[\eta^2B(v)^2]^{-1}t^{-2d+4}$.
\end{proposition}

## phase3/manuscript/betting_theory.tex:27
\begin{proposition}[Conditional validity of the implemented betting gate]
\label{prop:betting-gate}
For the implemented thresholds $\tau\in\{0,0.0005\}$,
conditional on an arbitrary training and decision history $H$, suppose
the compared predictions and $\tau$ are fixed, the audit observations
are iid, and $\mathbb E[D_i\mid H]\le\tau$. Then
$\mathbb P(E_n\ge1/\alpha_\mathrm{pair}\mid H)
\le\alpha_\mathrm{pair}$. The same bound holds for crossing the threshold
at any audit sample size, provided the prediction pair stays fixed.
Allocation $\alpha_\mathrm{pair}=0.05/(3\cdot8)$ gives probability at
most $0.05$ of any false accepted inequality during the eight-opportunity,
three-comparison implemented controller, with fresh audit data at each
opportunity.
\end{proposition}

## phase3/manuscript/complementarity.tex:15
\begin{proposition}[Complementary actions under a per-feature charge]
One has
\[
 F(\{+\})=F(\{-\})=\frac{\epsilon^2}{1+\epsilon^2},\qquad
 F(\{+,-\})=1.
\]
For $\epsilon^2/(1+\epsilon^2)<\lambda<1/2$, every rule that requires each
singleton addition to decrease risk plus $\lambda$ times width stays at
width zero, however many times the same opportunities recur. A two-feature
addition decreases that objective by $1-2\lambda>0$.
\end{proposition}

## phase3/manuscript/main.tex:257
\begin{proposition}[Conditional validity over the deployed history]
\label{prop:gate}
At each opportunity, suppose all proposal generation, branch fitting, and
choice of audit size occur before an independent iid audit block is
revealed, with each audit size at least two. Losses lie in $[0,1]$. Allocate comparison error probabilities
predictably with total at most $\delta$, over a finite or countable sequence.
Then, with probability at least $1-\delta$, every accepted continuation in
\eqref{eq:decision} has lower population risk than its incumbent, every
accepted growth improves on both incumbent and fitted continuation by more
than $\tau$, and every hold leaves population risk unchanged. Therefore the
deployed incumbent risk never increases and accepted growth improvements
sum to at most the initial risk. No power or architectural adequacy guarantee
is implied by a hold.
\end{proposition}

## phase3/manuscript/theory.tex:30
\begin{proposition}[Movement and paired variance]
\label{prop:movement}
One has
\begin{align}
 D&=h(2Y-p-q), & \Delta&=2\mathbb E[h(\eta-p)]-S,\label{eq:gain-movement}\\
 \operatorname{Var}(D)
 &=4\mathbb E[h^2\eta(1-\eta)]
   +\operatorname{Var}\{h(2\eta-p-q)\}.\label{eq:variance-movement}
\end{align}
In particular, $|D|\le1$ and $\operatorname{Var}(D)\le4S$.
If $a\le\eta\le1-a$ almost surely, for $0<a\le1/2$, then
$\operatorname{Var}(D)\ge4a(1-a)S$.
If $p=\mathbb E[Y\mid\mathcal A]$ and
$q=\mathbb E[Y\mid\mathcal B]$ for sigma fields
$\mathcal A\subset\mathcal B$, then $\Delta=S$.
\end{proposition}

## phase3/manuscript/theory.tex:67
\begin{proposition}[A movement-dependent sufficient audit size]
\label{prop:movement-upper}
Suppose an upper bound $S\le\bar S$ is fixed independently of the audit.
For $n$ iid paired observations and $u>0$, define
\[
 r_n=\sqrt{\frac{8\bar S u}{n}}+\frac{4u}{3n}.
\]
Each tail probability
$\mathbb P(\bar D_n-\Delta>r_n)$ and
$\mathbb P(\Delta-\bar D_n>r_n)$ is at most $e^{-u}$.
The test $\bar D_n>r_n$ therefore has false acceptance probability at most
$e^{-u}$ for $\Delta\le0$. When $\Delta>0$, the condition
\begin{equation}
 n>\max\left\{\frac{128\bar S u}{\Delta^2},
                  \frac{16u}{3\Delta}\right\}
 \label{eq:power-sample}
\end{equation}
gives power at least $1-e^{-u}$.
\end{proposition}

## phase3/manuscript/theory.tex:124
\begin{lemma}[Sequential testing, established change of measure]
\label{lem:stopped-kl}
Let $P,Q$ be finite observation laws with positive probabilities.
A randomized procedure observes iid draws, stops at a common stopping rule
$N$, and outputs an event $A$ determined by its stopped transcript.
There is no initial information whose distribution differs between the laws.
If $P(A)\ge1-\beta$ and $Q(A)\le\alpha$, then
\[
 \mathbb E_PN\,\operatorname{KL}(P,Q)\ge b_{\alpha,\beta}.
\]
\end{lemma}

## phase3/manuscript/theory.tex:157
\begin{theorem}[A movement-dependent necessary audit size]
\label{thm:movement-lower}
For every $0<d\le1/2$ and $0<\Delta\le d/2$, there are two constant
predictions with movement $S=d^2$ and two Bernoulli label laws such that
the proposed change is risk-neutral under the first law and improves
Brier risk by $\Delta$ under the second. Any audit with false acceptance
at most $\alpha$ under the first and power at least $1-\beta$ under the
second, with no initial distinguishing information, satisfies
\[
 \mathbb E_1N\ge b_{\alpha,\beta}\frac{S}{\Delta^2}.
\]
\end{theorem}

## phase3/manuscript/theory.tex:253
\begin{theorem}[Serial evidence cost and a matching audit]
\label{thm:reset-cost}
Under \eqref{eq:module-law}, take $\theta_t=\varepsilon$ for every $t$.
Every candidate has gain and movement
$\Delta_t=S_t=\varepsilon^2/K$. The initial excess Brier risk above the
Bayes predictor is $D_0=\varepsilon^2$.
Every fresh paired-audit controller satisfying the preceding requirements
obeys
\begin{equation}
 \mathbb E\sum_{t=1}^K N_t
 \ge\frac{K^2}{2\varepsilon^2}b_{\alpha,\beta}
 =\frac{K^2}{2D_0}b_{\alpha,\beta}.
 \label{eq:quadratic-reset}
\end{equation}
The expected number accepted is at least $K(1-\beta)$, and expected risk
reduction is at least $(1-\beta)D_0$.
Conversely, the same interface admits an audit satisfying these guarantees
with
\begin{equation}
 \mathbb E\sum_{t=1}^K N_t
 =K^2\left\lceil\frac8{\varepsilon^2}
       \log\frac1{\min\{\alpha,\beta\}}\right\rceil.
 \label{eq:quadratic-upper}
\end{equation}
\end{theorem}

## phase3/manuscript/theory.tex:344
\begin{theorem}[Precommitted reuse removes a factor $K$]
\label{thm:shared-evidence}
In the same population, fix all modules before seeing labels and assume
each $\theta_t$ is either at most $\varepsilon/2$ or exactly $\varepsilon$.
One common batch of
\begin{equation}
 n=\left\lceil\frac{16K}{\varepsilon^2}\log\frac{2K}{\delta}\right\rceil
 \label{eq:shared-n}
\end{equation}
iid labelled pairs is sufficient to accept every positive separated
alternative and reject every nonpositive proposed change with probability
at least $1-\delta$. The accepted modules can be installed successively.
On the subfamily $\theta_t\in\{0,\varepsilon\}$ the resulting network
contains exactly the needed modules on this event, including no growth
when all $\theta_t=0$.
\end{theorem}

## phase4/publication/finite/manuscript/general_losses.tex:50
\begin{theorem}[Divergent endpoint slope]
\label{thm:gen-endpoint}
Suppose, in addition, that $\phi(x)=\phi(1-x)$ and
$\phi'(x)\to-\infty$ as $x\downarrow0$. Put
\[
 C=\phi(0)-\phi(1/2)>0,\qquad
 s_\varepsilon=-\phi'(\varepsilon),\qquad
 \delta_\varepsilon=\sqrt{C/s_\varepsilon}.
\]
There is a choice of positive $w_\varepsilon\le\varepsilon^2$ such
that the four-state source with masses
\[
 (p_A,p_C,p_D,p_B)=(c,w,w,c),\qquad c=(1-2w)/2,
\]
and posteriors
\[
 (\eta_A,\eta_C,\eta_D,\eta_B)
  =(\varepsilon,\delta,1-\delta,1-\varepsilon),
 \qquad w=w_\varepsilon,\quad\delta=\delta_\varepsilon,
\]
satisfies
\begin{equation}
 \rho_\phi
  \sim \frac{\sqrt{s_\varepsilon}}{2\sqrt C}
  \longrightarrow\infty
  \qquad(\varepsilon\downarrow0).
 \label{eq:gen-rate}
\end{equation}
All source and conditional label probabilities are positive for
sufficiently small $\varepsilon$.
\end{theorem}

## phase4/publication/finite/manuscript/general_losses.tex:220
\begin{proposition}[A comparison on intervals of bounded curvature]
\label{prop:gen-curvature}
Let all posteriors lie in a fixed compact interval
$J\subset(0,1)$, and suppose $\phi$ is twice continuously
differentiable there with
$0<m\le\phi''(x)\le M<\infty$. Define weighted squared-error
distortion by
\[
 E(\mathcal P)=\sum_{C\in\mathcal P}
                  \sum_{x\in C}p_x(\eta_x-\bar\eta_C)^2.
\]
Then every partition satisfies
\begin{equation}
 \frac m2 E(\mathcal P)\le D_\phi(\mathcal P)
                         \le\frac M2 E(\mathcal P).
 \label{eq:gen-curvature-comparison}
\end{equation}
For any collection of cardinalities whose optimal distortions
are positive, the minimum simultaneous hierarchy factors obey
\[
 \frac mM\rho_E\le\rho_\phi\le\frac Mm\rho_E.
\]
\end{proposition}

## phase4/publication/finite/manuscript/main.tex:229
\begin{lemma}[Flat stochastic encoders do not improve the benchmark]
\label{lem:flat}
For finite $X,Y$ and a fixed output budget $k$, the minimum of
$H(Y\mid Z)$ over all channels $X\to Z$ with at most $k$ states is
$R_k^*$.
\end{lemma}

## phase4/publication/finite/manuscript/main.tex:265
\begin{theorem}[Sharp deterministic and stochastic growth prices]
\label{thm:main}
The family \eqref{eq:parameters} satisfies
\begin{equation}
 \rho_{{\rm det},L}\sim\frac{\sqrt L}{2\sqrt{\log2}},
 \qquad
 \rho_{{\rm stoch},L}\sim\frac{\sqrt L}{4\sqrt{\log2}}.
 \label{eq:main}
\end{equation}
For all sufficiently large $L$, the unique flat optimal partitions, up to
cell labels, are
\[
 \cP_2^*=\{AC,DB\},\qquad \cP_3^*=\{A,CD,B\}.
\]
The deterministic formula also holds when every total risk in
\eqref{eq:det-price} is replaced by excess risk $D$.
\end{theorem}

## phase4/publication/finite/manuscript/main.tex:321
\begin{lemma}[Complete partition enumeration]
\label{lem:enumeration}
The seven two-cell partition costs are $2a,2b,q+r,t,t,u,u$.
The six three-cell partition costs are $a,a,b,b,r,q$.
\end{lemma}

## phase4/publication/finite/manuscript/main.tex:336
\begin{lemma}[The six costs and irreducible risk]
\label{lem:asymptotics}
Under \eqref{eq:parameters},
\begin{equation}
 a\sim w\delta L,\quad b\sim wL,\quad r\sim2w\log2,
 \quad t\sim wL,\quad q\to\log2,\quad u\to\log2,
 \label{eq:cost-asymptotics}
\end{equation}
and $B_0=2c h(w^2)+2w h(\delta)=o(w)$.
\end{lemma}

## phase4/publication/finite/manuscript/main.tex:404
\begin{proposition}[Exact eventual formula and Pareto frontier]
\label{prop:pareto}
For all sufficiently large $L$, $D_2^*=2a$, $D_3^*=r$ and
\begin{equation}
 \rho_{{\rm det},L}=\min\{\alpha_L,\beta_L\}.
 \label{eq:exact-det}
\end{equation}
Every deterministic hierarchy's vector of total-risk ratios at levels two
and three is coordinatewise at least one of
$(1,\alpha_L)$ and $(\beta_L,1)$, and both vectors are attainable.
\end{proposition}

## phase4/publication/finite/manuscript/main.tex:455
\begin{proposition}[Randomized hierarchy value]
\label{prop:randomized}
For sufficiently large $L$, the infimum over distributions on deterministic
hierarchies of
$\max_{k=2,3}\E R(\cH_k)/R_k^*$ equals
\begin{equation}
 \rho_{{\rm mix},L}
 =1+\frac{(\alpha_L-1)(\beta_L-1)}{\alpha_L+\beta_L-2}
 \sim\frac{\sqrt L}{4\sqrt{\log2}}.
 \label{eq:mix}
\end{equation}
\end{proposition}

## phase4/publication/finite/manuscript/main.tex:484
\begin{lemma}[Random-function converse for stochastic refinement]
\label{lem:stoch-lower}
Every pair of channels in \eqref{eq:markov} satisfies
\[
 \max_{k=2,3}\frac{H(Y\mid Z_k)}{R_k^*}\ge\rho_{{\rm mix},L}.
\]
\end{lemma}

## phase4/publication/finite/manuscript/main.tex:518
\begin{proposition}[Matching stochastic construction]
\label{prop:stoch-upper}
A three-state encoder and deterministic two-state coarsening attain
\[
 \max_{k=2,3}\frac{H(Y\mid Z_k)}{R_k^*}
 \sim\frac{\sqrt L}{4\sqrt{\log2}}.
\]
\end{proposition}

## phase4/publication/finite/manuscript/main.tex:574
\begin{proposition}[Minimality and open-set robustness]
\label{prop:robust}
Four is the smallest source cardinality at which the deterministic
all-capacity hierarchy factor can exceed one. Two is the smallest
nontrivial target cardinality. For every finite $M$, a nonempty open set
of full-support four-by-two joint laws has both deterministic and
stochastic hierarchy price greater than $M$.
\end{proposition}

## phase4/publication/finite/manuscript/main.tex:607
\begin{proposition}[Exact reassignment cost]
\label{prop:recourse}
For the family \eqref{eq:parameters},
\[
 \operatorname{rec}(Z_2^*\mid Z_3^*)=w,
 \qquad H(Z_2^*\mid Z_3^*)=2w\log2.
\]
Splitting one cell and reassigning one input of mass $w$ connects the
optimal two- and three-cell partitions.
\end{proposition}

## phase4/publication/finite/manuscript/sharp_source_mass.tex:8
\begin{lemma}[A scalar logarithmic moment inequality]
\label{lem:log-moment}
Let $M\ge1$ and $0\le z\le M$. With continuous conventions at zero,
\[
 z(\log z)^2\le(2+\log M)(z\log z-z+1).
\]
\end{lemma}

## phase4/publication/finite/manuscript/sharp_source_mass.tex:29
\begin{lemma}[Square-root entropy perturbation]
\label{lem:entropy-lipschitz}
Let $\mu=(\mu_1,\ldots,\mu_m)$ be a positive probability vector. For
$u\in[0,\infty)^m$, define
\[
 E_\mu u^2=\sum_i\mu_i u_i^2,\qquad
 \operatorname{Ent}_\mu(u^2)
 =\sum_i\mu_i u_i^2\log\frac{u_i^2}{E_\mu u^2},\qquad
 F_\mu(u)=\sqrt{\operatorname{Ent}_\mu(u^2)},
\]
where $F_\mu(0)=0$. Then, for all nonnegative $u,v$,
\begin{equation}
 |F_\mu(u)-F_\mu(v)|
 \le\sqrt{2+\log(1/\min_i\mu_i)}
       \left(\sum_i\mu_i(u_i-v_i)^2\right)^{1/2}.
 \label{eq:entropy-lipschitz}
\end{equation}
\end{lemma}

## phase4/publication/finite/manuscript/sharp_source_mass.tex:81
\begin{theorem}[Four-state source-mass bound]
\label{thm:mass-bound}
If $|\mathcal X|=4$ and $p_x\ge\gamma>0$, there is a deterministic
hierarchy satisfying, simultaneously for $k=2,3$,
\begin{equation}
 D(\cH_k)\le K_\gamma D_k^*,\qquad
 R(\cH_k)\le K_\gamma R_k^*,\qquad
 K_\gamma=2+2\sqrt{3+\log(1/\gamma)}.
 \label{eq:mass-bound}
\end{equation}
The inequalities include zero-optimum cases without division.
\end{theorem}

## phase4/publication/finite/manuscript/sharp_source_mass.tex:177
\begin{corollary}[Sharp worst-case source-mass order]
\label{cor:sharp-mass-order}
For $0<\gamma\le1/4$, take the supremum of $\rho_{\rm det}$, or
of $\rho_{\rm stoch}$, over four-state sources with masses at least
$\gamma$, arbitrary finite target alphabets, and positive flat total-risk
benchmarks. Both suprema have order
$\Theta(\sqrt{\log(1/\gamma)})$ as $\gamma\downarrow0$.
\end{corollary}

## phase4/new_research/evidence/manuscript/main.tex:69
\begin{proposition}[Standard conditional-validity corollary]
Let $\mathcal H_{t-1}$ contain every earlier fitting sample, completed audit,
decision and optimizer state. Before revealing audit $A_t$, construct the
incumbent and all candidate predictors measurably from $\mathcal H_{t-1}$ and
independent proposal randomness. Suppose $A_t$ is iid from the task law,
independent of the complete pre-audit sigma field, including proposal
randomness, and the conditional probability of a falsely
accepted comparison is at most $\alpha_{tj}$, with predictable total
$\sum_{t,j}\alpha_{tj}\le\delta$. Commit only the chosen frozen candidate,
or hold the incumbent exactly. Then with probability at least $1-\delta$
every accepted inequality holds in population. After committing, $A_t$ may
enter $\mathcal H_t$ and any future fitting pool.
\end{proposition}

## phase4/new_research/evidence/manuscript/retained_theory.tex:31
\begin{theorem}[Exact ambiguity of retained moments]\label{thm:ambiguity}
One has
\begin{align}
 \mathcal R(h,B,e)
 &=\max_{\substack{\norm u_\infty\le1\\|B^\top\operatorname{diag}(\mu)u|\le e}}\ip hu\label{eq:primal}\\
 &=\min_{a\in\mathbb R^d}\left\{\norm{h-Ba}_1+\sum_j e_j|a_j|\right\}.
 \label{eq:dual}
\end{align}
In particular, $\mathcal R(h,B,0)=\operatorname{dist}_{L_1(\mu)}(h,V)$, which is zero if and only if $h\in V$.
\end{theorem}

## phase4/new_research/evidence/manuscript/retained_theory.tex:56
\begin{corollary}[No-data decision obstruction]
Let $\norm h_\infty\le1$ and $h\notin V$. Symmetric predictions
$p=(1-h)/2$, $q=(1+h)/2$ admit two binary-label laws with identical exact retained moments and strictly opposite gains. No randomized rule based solely on these moments can have type-I error at most $\alpha$ and power at least $1-\beta$ on both laws when $\alpha+\beta<1$.
\end{corollary}

## phase4/new_research/evidence/manuscript/retained_theory.tex:75
\begin{theorem}[Residual upper bound]\label{thm:upper}
For $u>0$ and $n\ge1$, let
\[
 F_n(u)=\sqrt{\frac{2Su}{n}}+\frac{4Mu}{3n}.
\]
Then $\PP(|\widehat\Delta-\Delta|>F_n(u))\le2e^{-u}$, with failure probability $e^{-u}$ for either one-sided endpoint. Accepting when $\widehat\Delta>F_n(u)$ has type-I error at most $e^{-u}$ for $\Delta\le0$. For $\Delta\ge\gamma>0$, it has power at least $1-e^{-u}$ whenever
\begin{equation}
 n>\max\left\{\frac{32Su}{\gamma^2},\frac{16Mu}{3\gamma}\right\}.
 \label{eq:upper-n}
\end{equation}
If $S=0$, the gain is exactly known and no fresh data are required.
\end{theorem}

## phase4/new_research/evidence/manuscript/retained_theory.tex:104
\begin{theorem}[Matching residual lower bound]\label{thm:lower}
Suppose $\norm h_\infty\le1$, $S>0$, and
\[
 0<\gamma\le \frac{S}{2M},\qquad
 \alpha,\beta\in(0,1),\quad\alpha+\beta<1.
\]
Use symmetric predictions $p=(1-h)/2$, $q=(1+h)/2$. A test receives exact $V$-moments, then observes a fresh iid stream of full $(X,Y)$ pairs, and may randomize and stop sequentially. Suppose it stops almost surely under the laws constructed below, has acceptance probability at most $\alpha$ under every law with $\Delta\le0$, and at least $1-\beta$ under every law with $\Delta\ge\gamma$. There is a law with gain exactly $\gamma$ under which
\begin{equation}
 \E N\ge \kl(1-\beta,\alpha)\frac{S}{\gamma^2}.
 \label{eq:lower-n}
\end{equation}
\end{theorem}

## phase4/new_research/evidence/manuscript/retained_theory.tex:172
\begin{proposition}[Adaptive transfer with historical uncertainty]
For a finite or countable sequence of such events,
\[
 \PP(\exists t:L_t>\Delta_t)\le\delta_0+\sum_t\delta_t.
\]
\end{proposition}

## phase5/manuscript/nonlinear_projection.tex:15
\begin{proposition}[A width-independent approximation obstruction]
The orthogonal projection of $f_*$ onto the class of all centered quadratic
forms plus constants is $cZ_1Z_2$. If $u_1,u_2$ are the corresponding
orthonormal directions and
$A_0=\frac c2(u_1u_2^\top+u_2u_1^\top)$, then every quadratic network,
of arbitrary width, with matrix $B$ and intercept $c_0$ satisfies
\[
 \mathbb E[(f_*(X)-q_B(X)-c_0)^2]
 =F_0+2\|B-A_0\|_F^2+c_0^2,
\]
where
\[
 F_0=.64b^2+.08(1-e^{-2})-.64a^4.
\]
The best predictor is realizable by two signed quadratic neurons.
\end{proposition}

## phase5/manuscript/source_counterexample.tex:18
\begin{proposition}[Constant preprocessing fails the literal universal claim]
\label{prop:source-constant-preprocessing}
Take orthogonal target directions $w_k^*$ with $\|w_k^*\|_2^2=d$,
$1\leq k\leq m_*\leq d$, and normalized weights
\[
 a_k=\frac{k^{-\gamma}}{\left(\sum_{j=1}^{m_*}j^{-2\gamma}\right)^{1/2}},
 \qquad \gamma>\frac12.
\]
Let $g_k(z)=(z^2-1)/\sqrt2$ and
\[
 Y=\sum_{k=1}^{m_*}a_kg_k(\langle w_k^*,X\rangle)
          +\sqrt\Delta\,\xi,
 \qquad \Delta>0,\quad \xi\sim N(0,1),
\]
with $X$ and $\xi$ independent. Choose $\mathcal T(y)=1$.
For $n\geq d\geq2$, select any number $r\leq m_*$ of the ordered
eigenvectors of $M$ by a rule depending only on its eigenvalues,
normalize them to $\sqrt d$, and pad the remaining output rows by zero.
The resulting weighted matrix reconstruction error satisfies
\begin{equation}
 \sum_{k=1}^{m_*}\frac{a_k^2}{d^2}
 \mathbb E\left[
 \|\widehat w_k\widehat w_k^\top-w_k^*w_k^{*\top}\|_F^2
 \right]\geq1.
 \label{eq:source-lower-error}
\end{equation}
The expectation is over the input sample; the assertion also holds for
random orthogonal teachers independent of those inputs.
\end{proposition}

## phase5/manuscript/theory.tex:47
\begin{theorem}[T1: Gaussian quadratic geometry]
\label{thm:quadratic-geometry}
For symmetric $A,B$,
\begin{equation}
 \mathbb E[q_A(X)q_B(X)]=2\operatorname{tr}(AB).
 \label{eq:quadratic-isometry}
\end{equation}
Consequently, under \eqref{eq:quadratic-model},
\begin{equation}
 R(B)-R(A_*)=2\|B-A_*\|_F^2,
 \qquad \frac12\mathbb E[YH(X)]=A_*.
 \label{eq:quadratic-risk-moment}
\end{equation}
\end{theorem}

## phase5/manuscript/theory.tex:89
\begin{theorem}[T2: fixed-summary spectral growth]
\label{thm:spectral-collapse}
Fix a symmetric matrix $S$ and set $B_0=0$. At each nonterminal step,
select a unit eigenvector $v_t$ of $S-B_t$ whose eigenvalue $\lambda_t$
has maximum absolute value, and set
\[
 B_{t+1}=B_t+\lambda_tv_tv_t^\top.
\]
For a fixed $\tau\geq0$, terminate before this update if
$|\lambda_t|\leq\tau$. Every nonzero update selects a previously
unselected eigencomponent of $S$, in nonincreasing absolute-eigenvalue
order. In at most $d$ updates the terminal result is
\begin{equation}
 B_{\rm stop}=\sum_{j:\,|s_j|>\tau}s_ju_ju_j^\top,
 \qquad S=\sum_{j=1}^d s_ju_ju_j^\top.
 \label{eq:hard-truncation}
\end{equation}
Intermediate truncations can be nonunique at ties.
The final strict-threshold result is invariant to these choices.
\end{theorem}

## phase5/manuscript/theory.tex:159
\begin{remark}[An explicit adaptive-reuse counterexample]
\label{rem:adaptive-counterexample}
Take $d=n=1$, $A_*=1$, $\sigma=0$, and $H=X^2-1$. Then $Y=H$.
Choose $B=S_1=H^2/2$, which is a legitimate data-dependent estimate.
Equation~\eqref{eq:empirical-moment-operator} gives $T_1(B)=B^2$.
Thus $\mathbb E[T_1(B)\mid B]=B^2$, generally different from $B$.
A same-sample residual correction is $C=B+G_1(B)=2B-B^2$, so
$|C-1|^2=(B-1)^4$. The fresh-block conditional variance in the next
theorem would instead be $14(B-1)^2$ and does not apply here.
\end{remark}

## phase5/manuscript/theory.tex:180
\begin{theorem}[T3: variance of a fresh residual correction]
\label{thm:residual-variance}
Define
\[
 c_d=\frac{d^2+9d+14}{2}.
\]
For any fixed symmetric $E$ and $Z_E=\tfrac12q_E(X)H(X)$,
\begin{equation}
 \mathbb E Z_E=E,\qquad
 \mathbb E\|Z_E-E\|_F^2
 =c_d\|E\|_F^2+2\operatorname{tr}(E)^2.
 \label{eq:exact-design-variance}
\end{equation}
Let $\mathcal F$ contain the complete history before a new block, and
let $B$ be a square-integrable symmetric $\mathcal F$-measurable matrix.
Conditional
on $\mathcal F$, the new $n$ observations are independent copies of
\eqref{eq:quadratic-model} and independent of $\mathcal F$. Set
\[
 E=A_*-B,\qquad
 C=B+\frac1{2n}\sum_{i=1}^n
             \{Y_i-q_B(X_i)\}H_i.
\]
Then
\begin{align}
 \mathbb E[C\mid\mathcal F]&=A_*,\\
 \mathbb E[\|C-A_*\|_F^2\mid\mathcal F]
 &=\frac{c_d\|E\|_F^2+2\operatorname{tr}(E)^2
                +\sigma^2d(d+1)/4}{n}.
 \label{eq:fresh-conditional-variance}
\end{align}
\end{theorem}

## phase5/manuscript/theory.tex:273
\begin{corollary}[Contraction with genuinely fresh blocks]
\label{cor:fresh-contraction}
Initialize a deterministic finite $B_0$ and repeat the unprojected update
in Theorem~\ref{thm:residual-variance}, with block size $n$ and fresh
independent blocks. Set
\[
 \kappa=\frac{c_d+2d}{n},\qquad
 \nu=\frac{\sigma^2d(d+1)}{4n}.
\]
For all integers $T\geq0$,
\begin{equation}
 \mathbb E\|B_T-A_*\|_F^2
 \leq\kappa^T\|B_0-A_*\|_F^2
       +\nu\sum_{j=0}^{T-1}\kappa^j.
 \label{eq:contraction-sum}
\end{equation}
If $n>c_d+2d$, the sum equals
$(1-\kappa^T)/(1-\kappa)$ and $\kappa<1$.
If instead every update is replaced by a best symmetric rank-at-most-$r$
Frobenius approximation, with known $r\geq\operatorname{rank}(A_*)$,
the same statement holds with $\kappa$ replaced by $4\kappa$ and $\nu$
by $4\nu$. That sufficient contraction condition is
$n>4(c_d+2d)$.
\end{corollary}

## phase5/manuscript/theory.tex:328
\begin{theorem}[T4: false growth at the optimum]
\label{thm:false-growth}
Assume $\sigma=0$ and $A_*\ne0$. From any $n\geq1$ fresh observations
form $S_n$ in \eqref{eq:empirical-moment-operator}, and consider the exact
fit $B=A_*$. Put $D=S_n-A_*$ and let $(\lambda,v)$ be a top-absolute-value
unit eigenpair of $D$. Consider the signed neuron update
$B'=A_*+\lambda vv^\top$. Its true risk increase and its improvement in
the surrogate $\widetilde R_{S_n}(B)=2\|B-S_n\|_F^2$ coincide:
\begin{equation}
 R(B')-R(A_*)
 =\widetilde R_{S_n}(A_*)-\widetilde R_{S_n}(B')
 =2\lambda^2.
 \label{eq:false-growth-gain}
\end{equation}
This quantity is strictly positive almost surely. With
$V=c_d\|A_*\|_F^2+2\operatorname{tr}(A_*)^2$,
\begin{equation}
 \frac{2V}{dn}
 \leq\mathbb E[R(B')-R(A_*)]
 \leq\frac{2V}{n}.
 \label{eq:false-growth-expectation}
\end{equation}
In contrast, the actual empirical residual moment at $A_*$ is exactly
zero on every sample.
\end{theorem}

## phase5/manuscript/theory.tex:392
\begin{theorem}[Hard-threshold oracle inequality]
\label{thm:threshold-oracle}
Let $A_*,S$ be arbitrary symmetric matrices and let $b\geq0$ satisfy
$\|S-A_*\|_{\mathrm{op}}\leq b$. Let $s_1(A_*)\geq\cdots\geq s_d(A_*)$
denote the singular values of $A_*$, and let $\widehat A$ retain exactly
the eigencomponents of $S$ with absolute eigenvalue strictly greater
than $2b$. Then
\begin{align}
 \operatorname{rank}(\widehat A)
 &\leq\#\{j:s_j(A_*)>b\},
 \label{eq:threshold-rank}\\
 \|\widehat A-A_*\|_F^2
 &\leq\min_{0\leq r\leq d}
 \left\{3\sum_{j>r}s_j(A_*)^2+16b^2r\right\}.
 \label{eq:threshold-risk}
\end{align}
The corresponding excess prediction risk under
\eqref{eq:quadratic-model} is twice the bound in
\eqref{eq:threshold-risk}.
\end{theorem}

## phase6/manuscript/theory.tex:30
\begin{proposition}[Exact risk including the intercept]
\label{prop:p6-risk}
For every symmetric $B$ and scalar $c$,
\begin{equation}
 R(B,c):=\mathbb E[(Y-f_{B,c}(X))^2]
 =\sigma^2+2\|B-A_*\|_F^2+(c-c_*)^2.
 \label{eq:p6-risk}
\end{equation}
Consequently, the excess risk used in the experiments is
$\mathcal E(B,c)=2\|B-A_*\|_F^2+c^2$.
The same formula holds conditionally on a realized training history and
teacher, provided the test example is independent of that history.
\end{proposition}

## phase7/manuscript/finite.tex:31
\begin{theorem}[A fixed smooth generator with an equal-mass obstruction]
\label{thm:equal-mass-smooth}
There exists a single symmetric function $\phi\in C^\infty([0,1])$
with $0\leq\phi''\leq1$, $\phi''>0$ on $(0,1)$, and finite endpoint
derivatives, for which the following holds.  For every integer $j\geq16$
there is a full-support four-state binary-target law with
$p_A=p_C=p_D=p_B=1/4$ such that
\[
 \rho_{\phi,\mathrm{det},j}
   =\frac{j^2-j+8}{2j+4}
   =\frac j2-\frac32+\frac7{j+2},\qquad
 \rho_{\phi,\mathrm{stoch},j}\sim\frac j4.
 \tag{F1}\label{eq:equal-mass-prices}
\]
The generator is strictly convex, while all its derivatives of order at
least two vanish at zero and one.  Its associated strictly proper binary
losses can be smooth and bounded in $[0,1]$.
\end{theorem}

## phase7/manuscript/finite.tex:81
\begin{lemma}[Exact gadget costs and deterministic optimum]
\label{lem:equal-mass-costs}
Let $a,b,r,q,t,u$ denote, respectively, a near pair $AC$ or $DB$, a
far pair $AD$ or $CB$, the middle pair $CD$, the outer pair $AB$, a
triple with one outer point, and a triple with both outer points.
Their Jensen costs for (F2) are
\[
\begin{array}{lll}
 a=\varepsilon/4+\varepsilon^2/2,&
 r=\varepsilon^2/2,&
 b=t=(1-\varepsilon)/4+2\varepsilon^2,\\[2pt]
 q=(1-\varepsilon)/2+9\varepsilon^2/2,&
 u=(1-\varepsilon)/2+14\varepsilon^2/3.&
\end{array}
\tag{F3}\label{eq:gadget-six-costs}
\]
The unique flat optima are $AC\mid DB$ and $A\mid CD\mid B$, with
costs $2a$ and $r$.  The deterministic price is
\[
 \min\{\alpha,\beta\}=\beta,
 \quad \alpha=\frac ar=\frac1{2\varepsilon}+1,\quad
 \beta=\frac t{2a}
       =\frac{1-\varepsilon+8\varepsilon^2}
              {2\varepsilon+4\varepsilon^2}.
 \tag{F4}\label{eq:gadget-price}
\]
Every deterministic risk-ratio vector is coordinatewise at least one
of $(1,\alpha)$ and $(\beta,1)$, and both vectors are attained.
\end{lemma}

## phase7/manuscript/finite.tex:160
\begin{lemma}[A sharp leading stochastic price]
\label{lem:equal-mass-stochastic}
For the gadget (F2), under the same two output budgets,
\[
 1+\frac{(\alpha-1)(\beta-1)}{\alpha+\beta-2}
 \leq\rho_{\varepsilon,\mathrm{stoch}}
 \leq\frac1{4\varepsilon}+\frac43.
 \tag{F5}\label{eq:gadget-stochastic-bracket}
\]
In particular $\rho_{\varepsilon,\mathrm{stoch}}
\sim1/(4\varepsilon)$.
\end{lemma}

## phase7/manuscript/information.tex:29
\begin{proposition}[Information gain includes a possible forgetting term]
\label{prop:p7-log-forgetting}
For finite $Y$, logarithmic loss gives $B_{\log}(Z)=H(Y\mid Z)$.
For any pair of representations on a common probability space,
\[
 B_{\log}(Z)-B_{\log}(Z')
 =I(Y;Z'\mid Z)-I(Y;Z\mid Z').
\]
For a refinement, the second term vanishes, and the Bayes improvement is
exactly $I(Y;Z'\mid Z)$.
\end{proposition}

## phase7/manuscript/information.tex:54
\begin{proposition}[Squared and classification risk under refinement]
\label{prop:p7-basic-bounds}
Suppose $Y-Z'-Z$ is Markov. If $Y$ is real with
$\mathbb E Y^2<\infty$, put $m=\mathbb E[Y\mid Z]$ and
$m'=\mathbb E[Y\mid Z']$. Then
\[
 \Delta_{\mathrm{sq}}:=B_{\mathrm{sq}}(Z)-B_{\mathrm{sq}}(Z')
 =\mathbb E(m'-m)^2.
\]
If additionally $Y\in[a,b]$ almost surely and
$J=I(Y;Z'\mid Z)$, then
\[
 0\le\Delta_{\mathrm{sq}}\le\tfrac12(b-a)^2 J.
\]
For finite-label classification with zero--one loss,
\[
 0\le\Delta_{01}:=B_{01}(Z)-B_{01}(Z')\le\sqrt{J/2}.
\]
For $Y\in\{0,1\}$, both constants are asymptotically sharp among
refinements. Here the Brier loss means $(Y-p)^2$, not the sum over both
class coordinates. If the binary coarse posterior satisfies
$m\in[\alpha,1-\alpha]$ almost surely, $0<\alpha\le1/2$, then also
\[
 J\le\frac{\Delta_{\mathrm{sq}}}{\alpha(1-\alpha)}.
\]
The last bound is a convenient reverse bound, not a sharp constant claim.
\end{proposition}

## phase7/manuscript/information.tex:116
\begin{proposition}[Function preservation and representation preservation differ]
\label{prop:p7-birth}
If $Z'=F(Z)$ and $Z=G(Z')$ almost surely for measurable $F,G$, then
the two representations generate the same sigma field and
$I(Y;Z')=I(Y;Z)$, $I(Y;Z'\mid Z)=0$.
Exact neuron duplication before symmetry-breaking perturbations has
this property for the complete hidden representation.

Nevertheless, a function-preserving neural birth can have strictly
positive representation information gain. Fix $0<\delta<1/2$,
let $X$ be uniform on $\{-1,1\}$, and set
\[
 \mathbb P(Y=1\mid X=1)=1-\delta,\qquad
 \mathbb P(Y=1\mid X=-1)=\delta.
\]
Start with constant representation $Z=1$ and prediction $f=1/2$.
Append the ReLU feature $r(X)=\max\{X,0\}$ with output coefficient
zero. The new representation is $Z'=(1,r(X))$, while the new prediction
is still $f'=1/2+0r(X)=1/2$. Then
\[
 I(Y;Z'\mid Z)=\log2-h(\delta)>0,
 \qquad \Delta_{\mathrm{sq}}=(1/2-\delta)^2.
\]
The actual prediction risk at birth is unchanged for every loss for
which it is defined. In particular its squared risk is $1/4$, its log
risk is $\log2$, and its classification error under the same fixed
tie rule is $1/2$, both before and after birth.
\end{proposition}

## phase7/manuscript/information.tex:162
\begin{proposition}[Four explicit failures of information-only criteria]
\label{prop:p7-counterexamples}
The following claims hold, each under a deterministic refinement.
\begin{enumerate}
\item Activation entropy can be arbitrarily large while task information
and every Bayes-risk improvement are zero. Let $U$ be uniform on
$\{1,\ldots,M\}$, independent of $Y\sim\mathrm{Ber}(1/2)$.
Take $Z=1$ and $Z'=\mathrm{ReLU}(U)=U$. Then
$H(Z')=\log M$, $I(Y;Z'\mid Z)=0$, and the conditional target law
is unchanged.
\item Positive label information need not improve classification. Let
$Z=1$, and let $Z'$ be equiprobable with binary label posteriors
$1/10$ and $3/10$. Strict concavity gives
$J=h(1/5)-\{h(1/10)+h(3/10)\}/2>0$, but both Bayes classification
errors are $1/5$, since the Bayes action stays zero. This rules out
a universally positive classification-gain lower bound at every
positive information level; it does not rule out all bounds at larger
information levels.
\item Without restricting the response or the decision loss, even a
fixed positive information gain need not reduce squared Bayes risk.
Let $U\sim\mathrm{Ber}(1/2)$ and independent $S$ be uniform on
$\{-1,1\}$. Set $Y=S(1+U)$, $Z=1$, and $Z'=U$.
Then $U=|Y|-1$, so $J=\log2$, but both conditional means are zero
and both squared Bayes risks equal $\mathbb E Y^2=5/2$.
\item Fixed structural information cost does not imply useful risk
reduction. For independent equiprobable $S\in\{-1,1\}$ and uniform
$U\in\{1,\ldots,M\}$, let $X=(S,U)$, $Z=1$, $Z'=X$, and
$Y\mid X\sim\mathrm{Ber}(1/2+\epsilon S)$ with
$0<\epsilon<1/2$. Then
\[
 I(X;Z'\mid Z)=\log(2M),\quad
 J=\log2-h(1/2+\epsilon),\quad
 \Delta_{\mathrm{sq}}=\epsilon^2,\quad\Delta_{01}=\epsilon.
\]
All three Bayes gains tend to zero as $\epsilon\downarrow0$ while
the structural information cost is fixed and can be arbitrarily large.
\end{enumerate}
\end{proposition}

## phase7/manuscript/information.tex:217
\begin{proposition}[The exact gap between Bayes value and fitted risk]
\label{prop:p7-fitting-gaps}
For $t\in\{0,1\}$, fix representation $Z_t$, an admissible decoder
class $\mathcal G_t$, and its fitted member $g_t$. Assume all risks and
infima below are finite. Let $R_t(g)=\mathbb E\ell(Y,g(Z_t))$,
$B_t=B_\ell(Z_t)$, and define
\[
 A_t=\inf_{g\in\mathcal G_t}R_t(g)-B_t\ge0,\qquad
 F_t=R_t(g_t)-\inf_{g\in\mathcal G_t}R_t(g)\ge0.
\]
Then
\[
 R_0(g_0)-R_1(g_1)
 =(B_0-B_1)+(A_0-A_1)+(F_0-F_1).
\]
If $\widehat R_t$ is an empirical criterion, an exact further split is
\[
 F_t=O_t+E_t,
 \quad O_t=\widehat R_t(g_t)-\inf_{g\in\mathcal G_t}\widehat R_t(g)\ge0,
\]
\[
 E_t=R_t(g_t)-\widehat R_t(g_t)
       +\inf_{g\in\mathcal G_t}\widehat R_t(g)
       -\inf_{g\in\mathcal G_t}R_t(g).
\]
Here $E_t$ can have either sign. If
$U_t=\sup_{g\in\mathcal G_t}|R_t(g)-\widehat R_t(g)|<\infty$,
then $|E_t|\le2U_t$.
\end{proposition}

## phase7/manuscript/information.tex:261
\begin{proposition}[A total information budget requires nested retention]
\label{prop:p7-chain-budget}
Let $Z_0,\ldots,Z_T$ be deterministic successive refinements of $X$.
Then
\[
 \sum_{t=1}^T I(Y;Z_t\mid Z_{t-1})
 = I(Y;Z_T\mid Z_0)
 = B_{\log}(Z_0)-B_{\log}(Z_T)
 \le I(Y;X\mid Z_0).
\]
If all information quantities are finite and
$C=\sum_{t=1}^T I(X;Z_t\mid Z_{t-1})$, then also
\[
 C=I(X;Z_T\mid Z_0),\qquad
 B_{\log}(Z_0)-B_{\log}(Z_T)\le C.
\]
Write $M=\min\{I(Y;X\mid Z_0),C\}$. For bounded real
$Y\in[a,b]$, the endpoint squared Bayes improvement is at most
$(b-a)^2M/2$. The corresponding finite-label classification bound is
$\sqrt{M/2}$.
\end{proposition}

## phase7/manuscript/memory.tex:52
\begin{theorem}[Canonical query information]
\label{thm:memory-canonical}
For any two datasets $z,z'$ of the same known size, the following are
equivalent:
\begin{enumerate}
 \item $G_z(B,c)=G_{z'}(B,c)$ for every symmetric $B$ and every $c$;
 \item $(S_y,\overline H,T)_z=(S_y,\overline H,T)_{z'}$, where
 $\overline H=\langle H\rangle$ and
 $T(B)=\tfrac12\langle\langle B,H\rangle H\rangle$;
 \item $M(z)=M(z')$.
\end{enumerate}
Consequently $M$ answers every query, and every sufficient summary
permits recovery of $M$. This is minimality for a deterministic
query family, not a statement of statistical sufficiency for an unknown
parameter.
\end{theorem}

## phase7/manuscript/memory.tex:128
\begin{lemma}[A full-dimensional unweighted moment image]
\label{lem:memory-fullrank}
For every fixed $n\ge D_0$, there is a dataset $z_0$ at which the
polynomial moment map $F_n:(\R^{d+1})^n\to\R^D$ has differential of
rank $D$. Consequently its image contains a nonempty open subset of
$\R^D$, and there is a continuous local section $s:U\to(\R^{d+1})^n$
on some nonempty open $U\subset\R^D$ such that $F_n(s(u))=u$.
\end{lemma}

## phase7/manuscript/memory.tex:172
\begin{theorem}[Tight continuous dimension for sufficiently many samples]
\label{thm:memory-dimension}
Fix $n\ge D_0$. Any continuous universally query-sufficient summary
$S_n:(\R^{d+1})^n\to\R^m$ must have $m\ge D$. This bound is attained
by $M$. If $S_y$ is supplied separately and an additional continuous
summary $A_n$ has values in $\R^m$, exact universal decoding from
$(S_y,A_n)$ requires and permits $m\ge D_0$.
\end{theorem}

## phase7/manuscript/memory.tex:230
\begin{proposition}[Exact linear-measurement criterion]
\label{prop:memory-linear}
For a target function $f$, the scalar $\int f\,d\mu$ is determined
by $L(\mu)$ for every finitely supported probability measure if and
only if
\[
 f\in\operatorname{span}_{\R}\{1,\phi_1,\ldots,\phi_m\}.
 \tag{M5}
\]
Therefore universal exact quadratic residual queries require
$m\ge D$ in this measurement model, regardless of decoder regularity.
The canonical measurements attain equality.
\end{proposition}

## phase7/manuscript/memory.tex:308
\begin{lemma}[Stable recovery from the finite query family]
\label{lem:memory-stability}
If $e_z\le\varepsilon$, the formulas in the first theorem reconstruct
a vector $\widehat M$ satisfying
$\|\widehat M-M(z)\|_\infty\le12\varepsilon$.
\end{lemma}

## phase7/manuscript/memory.tex:325
\begin{theorem}[Local worst-case bit bound]
\label{thm:memory-bits}
Fix $d\ge1$ and $n\ge D_0$. There exist a moment vector $m_0$,
$r>0$, and a continuous section $s$ on a neighborhood of
$C=m_0+[-r,r]^D$, with $F_n(s(m))=m$. Fix the compact family of
size-$n$ unweighted datasets
\[
 \mathcal K=s(C).
\]
Any summary with at most $2^b$ states and any decoder satisfying
(M6) with $e_z\le\varepsilon$ for every $z\in\mathcal K$ must obey,
for $\varepsilon>0$,
\[
 b\ \ge\ D\log_2\left(1+\left\lfloor
                   \frac{2r}{25\varepsilon}\right\rfloor\right).
 \tag{M7}
\]
If $S_y$ is supplied exactly as uncharged side information, the
number of additional bits has the same lower bound with $D_0$
replacing $D$. No finite number of states can be exact on all of
$\mathcal K$. These claims require correctness only on this compact
family, not on all real-valued datasets.
\end{theorem}

## phase7/manuscript/sketch.tex:23
\begin{proposition}[Uniform deterministic query transfer]
\label{prop:sketch-transfer}
For every $R\ge0$, simultaneously for every $\|B\|_F\le R$ and
$c\in\mathbb R$,
\[
 \|G(B,c)-\widehat G(B,c)\|_F\le\frac{R\eta}{2n}.
\]
The guarantee therefore remains true for queries chosen adaptively from the
summary or the entire data, without an independence assumption.
\end{proposition}

## phase8/research_20261007_v2/manuscript/all_capacity_bound.tex:22
\begin{lemma}[Polynomial curvature-coordinate comparison]
\label{lem:poly-h-new}
For every $x,y\in[0,1]$ and both orders of the arguments,
\begin{equation}
 \frac{1}{K_r}|h(x)-h(y)|^2
 \le B_\varphi(x,y)
 \le 8r^2|h(x)-h(y)|^2.
 \label{eq:poly-h-new}
\end{equation}
The constants are uniform over the polynomial coefficients and over the
location and length of the interval between $x$ and $y$.
\end{lemma}

## phase8/research_20261007_v2/manuscript/all_capacity_bound.tex:104
\begin{theorem}[Polynomial all-capacity hierarchy bound]
\label{thm:poly-allcap-new}
Let $x_1,\ldots,x_N\in[0,1]$ have arbitrary positive weights
$p_1,\ldots,p_N$, and let $\varphi$ satisfy the preceding assumptions.
For a partition $P$ of $\{1,\ldots,N\}$ define
\[
 p_C=\sum_{i\in C}p_i,\qquad
 m_C=\frac{1}{p_C}\sum_{i\in C}p_ix_i,\qquad
 D_\varphi(P)=\sum_{C\in P}\sum_{i\in C}
          p_i\bigl(\varphi(x_i)-\varphi(m_C)\bigr).
\]
Let $\operatorname{OPT}_{\varphi,k}$ be the minimum of this cost over
partitions with at most $k$ cells. There is one deterministic hierarchy
$(H_k)_{k=1}^N$, with $H_{k+1}$ refining $H_k$ and $|H_k|\le k$, such that
\begin{equation}
 D_\varphi(H_k)
 \le 256r^2\left(2\log(64r^2)+\frac14\right)
           \operatorname{OPT}_{\varphi,k}
 \quad\text{for every }k\in\{1,\ldots,N\}.
 \label{eq:poly-allcap-new}
\end{equation}
In particular the all-capacity factor is
$O(r^2\log(r+2))$, uniformly in source size, positive weights, and posterior
locations. The statement includes capacities with zero flat optimum.
For normalized weights and the usual channel interpretation of distortion,
the same bound holds for stochastic all-capacity hierarchy price.

If $r=0$, positive constant curvature gives an all-capacity factor at most
$32$.
\end{theorem}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:121
\begin{lemma}[Integral and centroid identities]
\label{lem:identities}
For $u<v$,
\begin{align}
\B(v,u)&=\int_u^v(v-t)g(t)\rd t,&
\B(u,v)&=\int_u^v(t-u)g(t)\rd t,\label{eq:integrals}\\
S_\ph(u,v)&:=\B(u,v)+\B(v,u)=(v-u)\int_u^v g(t)\rd t.\label{eq:symmetric}
\end{align}
For every cell $C$ and center $q\in[0,1]$,
\begin{equation}
\sum_{i\in C}p_i\B(x_i,q)=\D(C)+p_C\B(m_C,q).
\label{eq:centroid}
\end{equation}
In particular, the ordinary weighted arithmetic mean $m_C$ minimizes the left side.
\end{lemma}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:140
\begin{lemma}[Stochastic flat optima]
\label{lem:flat}
For every output budget $k$, the infimum of \eqref{eq:channel} over all channels with at most $k$ outputs equals $\OPT_k$.
\end{lemma}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:154
\begin{theorem}[Polynomial degree regimes]
\label{thm:main}
Let the nonnegative nonzero polynomial curvature have degree at most $r$.
\begin{enumerate}[label=(\roman*),leftmargin=*]
\item For four equal masses, the deterministic and stochastic two-/three-output worst-case prices are $\Theta(r/\log r)$ as $r\to\infty$, uniformly over posterior locations.
\item For four arbitrary positive masses, there are absolute constants $c>0$ and $r_0$ such that their envelopes satisfy
\[
c\frac{r^2}{(\log r)^2}\le\widehat C_r^{\stp}
\le\widehat C_r^{\detp}\le1+128r^2\qquad(r\ge r_0).
\]
\item For arbitrary finite source counts and positive weights, a single deterministic hierarchy has factor at most $256r^2K_r$ at every capacity, where $K_r=2\log(64r^2)+1/4$ for $r\ge1$. The same upper bound holds stochastically. The worst-case all-capacity prices in both models are at least $cr^2/(\log r)^2$ for large $r$. Constant curvature admits factor $32$.
\end{enumerate}
All degree envelopes allow the generator to vary. In (ii) and the all-capacity lower bound, weights and posterior gaps may also vary. No sharp order is asserted for these broader regimes.
\end{theorem}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:178
\begin{theorem}[Classical augmentation principle]
\label{thm:augmentation}
Suppose a refinement-monotone clustering cost has the following property: for each partition $P$ and each smaller desired capacity $k$, a coarsening $P'$ with at most $k$ cells satisfies
\begin{equation}
D(P')\le\gamma D(P)+\delta\OPT_k,\qquad \gamma,\delta\ge1.
\label{eq:augment}
\end{equation}
Then there exists a hierarchy at all capacities with approximation factor at most $4\gamma\delta$.
\end{theorem}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:189
\begin{lemma}[Weighted Hilbert-space transfer]
\label{lem:hilbert}
For any finite collection of points in a real Hilbert space, with arbitrary positive weights, an all-capacity squared-distance hierarchy exists with factor at most $32$.
\end{lemma}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:210
\begin{proposition}[An oriented three-point sufficient condition]
\label{prop:qt}
Suppose that, for some $Q\ge1$ and every $x,u,v\in[0,1]$,
\begin{equation}
\B(u,v)\le Q\{\B(x,u)+\B(x,v)\}.
\label{eq:qt}
\end{equation}
Then all capacities admit a deterministic hierarchy of factor at most $4Q(1+Q)$. For any two capacities $k<\ell$, a hierarchy exists with price at most $1+2Q$, for arbitrary finite positive source weights. These are also stochastic upper bounds.
\end{proposition}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:238
\begin{theorem}[Finite-order curvature comparison]
\label{thm:finiteorder}
Assume $g\ge0$ is continuous on $[0,1]$, is positive except at finitely many points $z$, and at each zero satisfies
\begin{equation}
c_z|t-z|^{m_z}\le g(t)\le C_z|t-z|^{m_z}
\label{eq:finiteorder}
\end{equation}
on a sufficiently small available one-sided or two-sided neighborhood, where $0<c_z\le C_z<\infty$ and $m_z\ge0$. Put
\[
h(x)=\int_0^x\sqrt{g(t)}\rd t.
\]
There are constants $0<c_\ph\le C_\ph<\infty$, depending on this fixed generator, such that
\begin{equation}
c_\ph|h(x)-h(y)|^2\le\B(x,y)\le C_\ph|h(x)-h(y)|^2
\label{eq:hcompare}
\end{equation}
for every $x,y\in[0,1]$. Every finite source with arbitrary positive weights admits an all-capacity deterministic hierarchy of factor at most $32C_\ph/c_\ph$. The same bound holds for stochastic price.
\end{theorem}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:277
\begin{corollary}[Analyticity on a neighborhood of the closed interval]
\label{cor:analytic}
If $\ph$ is strictly convex on $[0,1]$ and real analytic on an open neighborhood of $[0,1]$, the conclusion of Theorem~\ref{thm:finiteorder} holds.
\end{corollary}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:292
\begin{theorem}[Adjacent-interval comparison]
\label{thm:doubling}
Suppose adjacent equal-length intervals contained in $[0,1]$ satisfy
\begin{equation}
A^{-1}\le\frac{\mu([a,a+s])}{\mu([a+s,a+2s])}\le A
\label{eq:adjacent}
\end{equation}
for some fixed $A\ge1$ and every $s>0$ with $[a,a+2s]\subset[0,1]$. Then \eqref{eq:qt} holds with $Q=4(A+1)^2$. All capacities admit hierarchy price at most $4Q(1+Q)$, independently of the number of source states and their positive weights.
\end{theorem}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:321
\begin{theorem}[A minimum-mass bound]
\label{thm:monotone}
Suppose $g\ge0$ is continuous and monotone on the posterior interval. If every source mass satisfies $p_i\ge\alpha>0$, there is an all-capacity hierarchy of factor at most $32/\alpha$. The same conclusion holds if $g$ is a sum of a nonnegative increasing continuous function and a nonnegative decreasing continuous function. In particular, it holds when $g$ first decreases to one minimum and then increases.
\end{theorem}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:361
\begin{proposition}[An infinitely flat non-doubling example]
\label{prop:nondoubling}
Set $g(0)=0$ and $g(x)=e^{-1/x}$ for $x>0$, and obtain $\ph$ by integrating twice. Its curvature is smooth, strictly positive in the interior, increasing, and infinitely flat at zero. Its curvature measure fails \eqref{eq:adjacent}, but its four-equal-mass all-capacity hierarchy price is at most $128$.
\end{proposition}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:378
\begin{theorem}[Eventual endpoint monotonicity]
\label{thm:endpoints}
Let $\ph\in C^2[0,1]$ satisfy $g=\ph''>0$ on $(0,1)$. Suppose $g$ is monotone on a neighborhood of zero and on a neighborhood of one, with either direction allowed at either endpoint. The supremum of the deterministic two- and three-output hierarchy price over four equally weighted posterior locations, with positive flat denominators, is finite. The stochastic supremum is finite as well.
\end{theorem}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:392
\begin{corollary}[A necessary endpoint condition]
\label{cor:necessary}
Suppose $\ph\in C^\infty[0,1]$ and $g=\ph''>0$ on $(0,1)$. If its four-equal-mass deterministic hierarchy price is unbounded, then there is an endpoint $e\in\{0,1\}$ such that
\[
g(e)=g'(e)=g''(e)=\cdots=0,
\]
and $g$ is nonmonotone on every one-sided neighborhood of $e$. The same necessary condition holds if the stochastic price is unbounded.
\end{corollary}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:419
\begin{lemma}[A Markov mass estimate]
\label{lem:markov}
Let $I=[u,v]$, $L=v-u>0$, $M=\max_I g$, and $\mu=\int_I g$. Then
\begin{equation}
M\le\frac{8r^2\mu}{L},\qquad
\int_I|t-a|g(t)\rd t\ge\frac{L\mu}{64r^2}\quad(a\in I).
\label{eq:markovmass}
\end{equation}
\end{lemma}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:434
\begin{theorem}[A degree-dependent two-level bound]
\label{thm:polyupper}
For nonnegative nonzero polynomial curvature of degree at most $r\ge1$, \eqref{eq:qt} holds with $Q=64r^2$. Every finite source with arbitrary positive weights admits a deterministic hierarchy for any two prescribed capacities with price at most $1+128r^2$. The same argument gives the coarse all-capacity factor $4Q(1+Q)=O(r^4)$, which is superseded in degree order by Theorem~\ref{thm:poly-allcap-new}. These bounds also hold for stochastic hierarchy price.
\end{theorem}

## phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:709
\begin{theorem}[Polynomial lower family]
\label{thm:lower}
There exists a sequence of symmetric polynomial generators $\ph_n$ with curvature degree exactly $r=4n$, $0<\ph_n''\le1$, and bounded smooth strictly proper binary losses, such that at the four equally weighted fixed posteriors \eqref{eq:fixedposteriors},
\begin{equation}
\rho_{\ph_n,\detp}\sim\frac{r}{128\log r},\qquad
\rho_{\ph_n,\stp}\sim\frac{r}{256\log r}.
\label{eq:lowerfinal}
\end{equation}
Consequently $C_r^{\detp}$ and $C_r^{\stp}$, as well as the corresponding fixed-quartet envelopes, are $\Omega(r/\log r)$ for all sufficiently large degree limits $r$.
\end{theorem}

## phase8/research_20261007_v2/manuscript/fixed_quartet.tex:5
\begin{theorem}[Four-state linear degree bound]
\label{thm:linearupper}
Let $g=\ph''$ be a nonnegative nonzero polynomial of degree at most $r\ge1$ on $[0,1]$. For any four equally weighted posterior locations with positive flat two- and three-cell distortions,
\begin{equation}
\rho_{\ph,\stp}\le\rho_{\ph,\detp}\le192(2r+9)=384r+1728.
\label{eq:linearupper}
\end{equation}
Thus the degree envelopes in \eqref{eq:envelope} satisfy the same bound. This theorem does not assert a linear-degree bound for arbitrary source weights or source counts.
\end{theorem}

## phase8/research_20261007_v2/manuscript/fixed_quartet.tex:95
\begin{corollary}[Equal spacing]
\label{cor:equalspacing}
If the four equally weighted posteriors are equally spaced, the upper bound in \eqref{eq:linearupper} improves to $96(2r+9)=192r+864$.
\end{corollary}

## phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex:44
\begin{lemma}[Two-level deterministic comparison]
\label{lem:ext-rounding}
For any finite source, strictly convex generator, and two output capacities
with positive flat distortions,
\[
 \tfrac12\rho_{\ph,\detp}\le\rho_{\ph,\stp}
 \le\rho_{\ph,\detp}.
\]
\end{lemma}

## phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex:229
\begin{theorem}[Failure of a weight-uniform four-state logarithmic bound]
\label{thm:ext-weightdegenerate}
Let $\widehat C_r^{\detp}$ and $\widehat C_r^{\stp}$ denote the two/three-output
four-state degree envelopes in which all positive source weights are allowed.
There is an absolute $c>0$ such that, for all sufficiently large $r$,
\[
 \widehat C_r^{\detp}\ge\widehat C_r^{\stp}
 \ge c\frac{r^2}{(\log r)^2}.
\]
Consequently no absolute-constant $O(r/\log r)$ bound holds in this weighted
four-state setting. The witnesses can have all posteriors in $[1/4,3/4]$
and polynomial generators inducing smooth strictly proper losses bounded
in $[0,1/2]$.
\end{theorem}

## phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex:291
\begin{corollary}[Embedding the weighted obstruction at all capacities]
\label{cor:ext-allcap}
The worst-case all-capacity deterministic and stochastic degree envelopes
over arbitrary finite sources and positive weights are both
$\Omega(r^2/(\log r)^2)$.
\end{corollary}

## phase8/research_20261007_v2/manuscript/uniform_log_upper.tex:8
\begin{theorem}[Sharp degree order for four equal masses]
\label{thm:logupper}
There is an absolute constant $C$ such that, for every $r\ge1$, every nonnegative nonzero polynomial curvature $g=\ph''$ of degree at most $r$, and every four distinct equally weighted posterior locations,
\[
\rho_{\ph,\stp}\le\rho_{\ph,\detp}
\le C\frac{r+1}{\log(r+2)}.
\]
Consequently, together with the fixed-quartet lower construction in Theorem~\ref{thm:lower},
\[
C_r^{\detp}=\Theta(r/\log r),\qquad
C_r^{\stp}=\Theta(r/\log r)\qquad(r\to\infty).
\]
The upper bound allows arbitrary posterior spacing; the lower bound already holds for one fixed equally spaced quartet. This is an asymptotic-order result, with no claim of optimal leading constants or historical novelty.
\end{theorem}

## phase9/research_20261007/manuscript/coordinate_obstructions.tex:10
\begin{lemma}[Polynomial curvature-coordinate comparison]
\label{lem:poly-h-new}
For every $x,y\in[0,1]$ and both orders of the arguments,
\begin{equation}
 \frac{1}{K_r}|h(x)-h(y)|^2
 \le B_\varphi(x,y)
 \le 8r^2|h(x)-h(y)|^2.
 \label{eq:poly-h-new}
\end{equation}
The constants are uniform over the polynomial coefficients and over the
location and length of the interval between $x$ and $y$.
\end{lemma}

## phase9/research_20261007/manuscript/coordinate_obstructions.tex:126
\begin{proposition}[The inverse logarithm cannot be removed]
For every integer $m\geq2$, there is strictly positive polynomial curvature
of degree $2m-2$ for which
\[
 \frac{A^2}{B_-}=\frac{H_m^2}{2H_m-H_{2m}}\sim\log m,
 \qquad H_m=\sum_{j=1}^m\frac1j.
\]
Consequently $L_r=\Theta(\log(r+2))$ by Lemma~\ref{lem:poly-h-new}. In particular no absolute $C$ can give
$|h(u)-h(v)|^2\leq C B_\varphi(u,v)$ for all polynomial degrees.
\end{proposition}

## phase9/research_20261007/manuscript/coordinate_obstructions.tex:156
\begin{proposition}[The forward quadratic loss cannot gain a logarithm]
For every integer $m\geq2$, there is nonnegative nonzero polynomial
curvature of degree $4m-4$ such that
\[
 \frac{B_+}{A^2}\geq\frac{m^2}{32768}.
\]
Consequently $U_r=\Theta((r+1)^2)$ by Lemma~\ref{lem:poly-h-new}. In particular an absolute bound
$B_\varphi(u,v)\leq C r^2\,|h(u)-h(v)|^2/\log(r+2)$ is false.
The same asymptotic obstruction holds if curvature is required to be
strictly positive.
\end{proposition}

## phase9/research_20261007/manuscript/coordinate_obstructions.tex:211
\begin{proposition}[Both losses occur for one generator and one source]
\label{prop:coordinate-same-source}
There are strictly positive polynomial curvatures of degree $r=4m-4$
for which the product of the best two comparison constants in the
coordinate $h=\int\sqrt g$ is $\Omega(r^2\log r)$. This remains true
for the best two-sided partition-cost comparison constants chosen for a
single three-point source. Nevertheless that source has deterministic
and stochastic all-capacity hierarchy price exactly one.
\end{proposition}

## phase9/research_20261007/manuscript/endpoint_lower.tex:168
\begin{theorem}[Matching arbitrary-weight four-state lower bound]
\label{thm:ext-weightdegenerate}
Let $\widehat C_r^{\detp}$ and $\widehat C_r^{\stp}$ denote the two/three-output
four-state degree envelopes in which all positive source weights are allowed.
There is an absolute $c>0$ such that, for all sufficiently large $r$,
\[
 \widehat C_r^{\detp}\ge\widehat C_r^{\stp}
 \ge c\frac{r^2}{(\log r)^2}.
\]
Consequently no absolute-constant $O(r/\log r)$ bound holds in this weighted
four-state setting. The witnesses can have all posteriors in $[1/4,3/4]$
and polynomial generators inducing smooth strictly proper losses bounded
in $[0,1/2]$.
\end{theorem}

## phase9/research_20261007/manuscript/exact_polynomial_asymmetry.tex:24
\begin{theorem}[Exact endpoint moment]
For every $m\ge0$,
\begin{equation}
 \lambda_{2m}=\frac{1+\xi_{m+1}^{(0,0)}}2,
 \qquad
 \lambda_{2m+1}=\frac{1+\xi_{m+1}^{(1,0)}}2.
 \label{eq:p9-exact-lambda}
\end{equation}
The infima are attained. In particular,
$\lambda_r=\Theta((r+1)^{-2})$.
\end{theorem}

## phase9/research_20261007/manuscript/exact_polynomial_asymmetry.tex:76
\begin{theorem}[Sharp oriented polynomial asymmetry]
Let $\varphi''=g$ be a nonnegative nonzero polynomial of degree at most
$r$ on an interval $[u,v]$, $u<v$. Then
\begin{equation}
 \max\left\{\frac{B_\varphi(v,u)}{B_\varphi(u,v)},
             \frac{B_\varphi(u,v)}{B_\varphi(v,u)}\right\}
 \le\frac{1-\lambda_r}{\lambda_r}.
 \label{eq:p9-exact-asymmetry}
\end{equation}
The bound is attained within nonnegative polynomial curvature, is the
supremum if curvature is required to be strictly positive everywhere on
the interval, and is $\Theta((r+1)^2)$.
\end{theorem}

## phase9/research_20261007/manuscript/finite_indicator_bridge.tex:48
\begin{theorem}[Exact oracle equivalence for indicator splitting]
\label{thm:p9-bridge}
For every finite population just specified, the following statements hold.
For every partition $P$ and every report vector $q$,
\begin{equation}
 R(P,q)-R^*=D_\varphi(P)+
       \sum_{C\in P}p_CB_\varphi(m_C,q_C).
 \label{eq:p9-risk-decomposition}
\end{equation}
Thus the unique population-optimal reports are $q_C=m_C$, and the resulting
excess risk is $D_\varphi(P)$.

Splitting a cell $C=C_0\sqcup C_1$ into two nonempty children and copying
its report into both children preserves the current predictor on every
admissible input. If arbitrary such subset splits are permitted, and exact
population report minimization follows each birth, the smallest simultaneous
risk factor of a one-leaf-to-$N$-leaf growth path is exactly
\begin{equation}
 \rho_{\rm ind}
 =\min_{\substack{H_{k+1}\text{ refines }H_k\\|H_k|\le k}}
 \inf\{c\ge0:D_\varphi(H_k)\le c\operatorname{OPT}_k
                       \text{ for every }1\le k\le N\}.
 \label{eq:p9-price-equivalence}
\end{equation}
Here the growth-path factor uses $R_k-R^*$ in place of $D_\varphi(H_k)$.
The cost-inequality convention includes capacities with zero flat optimum.
The minimum is over complete schedules selected with knowledge of the
population; it does not assert a greedy or sample-based selection rule.
\end{theorem}

## phase9/research_20261007/manuscript/finite_indicator_bridge.tex:121
\begin{proposition}[Neuron count and birth alone do not transfer the result]
\label{prop:p9-nontransfer}
On the same finite input domain and population law, removing the indicator
constraint on hidden weights allows the Bayes predictor to be represented
by a single ReLU unit. Also, even in the restricted indicator model,
function-preserving birth alone need not achieve any finite factor relative
to the flat optimum at the new capacity.
\end{proposition}

## phase9/research_20261007/manuscript/phase9_weighted_quartet.tex:195
\begin{lemma}[Centroids and curvature kernels]
\label{lem:identities}
For every cell $C$ and report $q\in[0,1]$,
\begin{equation}
 \sum_{i\in C}p_iB_\varphi(x_i,q)
 =D_\varphi(C)+p_CB_\varphi(m_C,q).
 \label{eq:centroid}
\end{equation}
For $u<v$ the two orientations are
\[
 B_\varphi(v,u)=\int_u^v(v-t)g(t)\,dt,
 \qquad B_\varphi(u,v)=\int_u^v(t-u)g(t)\,dt.
\]
Moreover $D_\varphi(C)=\int_0^1 K_C(t)g(t)\,dt$, where
\begin{equation}
 K_C(t)=\sum_{i\in C}p_i(x_i-t)_+-p_C(m_C-t)_+\ge0.
 \label{eq:kernel}
\end{equation}
\end{lemma}

## phase9/research_20261007/manuscript/phase9_weighted_quartet.tex:243
\begin{lemma}[The stochastic and deterministic flat optima coincide]
\label{lem:flat}
The infimum of $D_\varphi(Z)$ over channels with at most $k$ outputs is
$\OPT_k$.
\end{lemma}

## phase9/research_20261007/manuscript/random_table_rounding.tex:1
\begin{lemma}[Two-level deterministic comparison]
\label{lem:ext-rounding}
For any finite source, strictly convex generator, and two output capacities
with positive flat distortions,
\[
 \tfrac12\rho_{\ph,\detp}\le\rho_{\ph,\stp}
 \le\rho_{\ph,\detp}.
\]
\end{lemma}

## phase9/research_20261007/manuscript/weighted_four_state_upper.tex:14
\begin{theorem}[Weighted four-state degree bound]
\label{thm:weighted-sharp}
Let $g=\varphi''$ be a nonzero polynomial of degree at most $r$, nonnegative
on $[0,1]$. Let four source states have arbitrary positive probabilities
and posterior locations in $[0,1]$, and suppose that both flat distortions
$\operatorname{OPT}_2$ and $\operatorname{OPT}_3$ are positive. Write
$R=\rho_{\varphi,\mathrm{det}}$ for the optimal deterministic hierarchy
price at output budgets two and three.
If $r\ge1$ and $R\ge128$, then
\begin{equation}
 R^2\le16r^2\exp\left(\frac{20r}{\sqrt R}\right).
 \label{eq:weighted-implicit}
\end{equation}
In particular, if $R\ge256$ then
\begin{equation}
 R(\log R)^2\le1936r^2.
 \label{eq:weighted-Rlog}
\end{equation}
For every integer $r\ge2$ this gives the explicit uniform bound
\begin{equation}
 \rho_{\varphi,\mathrm{stoch}}
 \le\rho_{\varphi,\mathrm{det}}
 \le1936\frac{r^2}{(\log r)^2}.
 \label{eq:weighted-sharp-upper}
\end{equation}
Consequently, in the four-state degree envelopes permitting all positive
weights and all posterior locations, both prices have sharp order
\[
 \widehat C_r^{\mathrm{det}}
 =\Theta\!\left(\frac{r^2}{(\log r)^2}\right),\qquad
 \widehat C_r^{\mathrm{stoch}}
 =\Theta\!\left(\frac{r^2}{(\log r)^2}\right).
\]
The matching lower bounds follow from the endpoint construction, reproduced in
Theorem~\ref{thm:ext-weightdegenerate}.
\end{theorem}

## phase9/research_20261007/manuscript/weighted_triple_caution.tex:8
\begin{proposition}[The two three-point inequalities alone give no bound]
Let $q=P_{BC}$, $S=P_{AB}+P_{BC}$, and $T=T_{ABC}$. There is no finite
degree-only bound on a parameter $R$ from the inequalities
\[
 q\leq T/R^2,\qquad S\leq2T/R
\]
for arbitrary positive triple weights, even if the curvature is the
constant polynomial $g\equiv1$ and the locations are fixed.
\end{proposition}

## phase10/research_20261007/manuscript/anchor_embedding.tex:11
\begin{theorem}[Uniform-in-$N$ matching lower witnesses]
\label{thm:embedding}

There are absolute constants $c>0$ and $r_0$ such that, for every integer
$N\ge4$ and every integer $r\ge r_0$, there is a source with exactly
$N$ distinct posteriors in $[1/4,3/4]$, all source weights positive,
and a polynomial generator with positive curvature of degree at most
$r$, whose induced smooth strictly proper losses are bounded in
$[0,1/2]$ on the full report interval $[0,1]$, for which
\[
 \rho_{\mathrm{det}}^{(N-2,N-1)}
 \ge\rho_{\mathrm{stoch}}^{(N-2,N-1)}
 \ge c\frac{r^2}{(\log r)^2}.
\]
For example, $c=1/9216$ suffices with a suitably large absolute $r_0$.
The masses, generator, and posterior locations may depend on both $N$
and $r$; no minimum posterior gap is asserted.


The construction also preserves the original quartet deterministic price
exactly; no exact stochastic price equality is asserted.
\end{theorem}

## phase10/research_20261007/manuscript/degree_upper.tex:4
\begin{theorem}[Uniform degree bound at the top two capacities]
\label{thm:degree}
Let $N\ge3$, let $x_1<\cdots<x_N$ lie in $[0,1]$ with arbitrary positive
weights, and suppose $g=\varphi''$ is a nonzero polynomial of degree at
most $r$, nonnegative on $[0,1]$. For the deterministic price $R_N$ at
capacities $(N-2,N-1)$:
\begin{align*}
 R_N\ge128,\ r\ge1
 &\quad\Longrightarrow\quad
 R_N^2\le16r^2\exp\left(\frac{20r}{\sqrt{R_N}}\right),\\
 R_N\ge256,\ r\ge1
 &\quad\Longrightarrow\quad
 R_N(\log R_N)^2\le1936r^2.
\end{align*}
For every integer $r\ge2$,
\[
 \boxed{\displaystyle R_N\le1936\frac{r^2}{(\log r)^2}.}
\]
The constant is independent of the source count, all positive weights,
and all positive posterior gaps. The inherited Phase~9 matching quartet
lower construction makes the supremum over all $N\ge3$ have sharp order
$\Theta(r^2/(\log r)^2)$.
\end{theorem}

## phase10/research_20261007/manuscript/degree_upper.tex:47
\begin{remark}[Stochastic consequence of the restriction proof]
Every deterministic hierarchy is an admissible stochastic hierarchy,
with the same flat denominators. Thus the same uniform upper bound
holds for the stochastic hierarchy price. The restriction proof itself
is a deterministic argument: it does not establish an equality between
the all-size stochastic envelope and the stochastic quartet envelope.
The inherited stochastic quartet lower witnesses still establish the
matching all-size stochastic degree order.
\end{remark}

## phase10/research_20261007/manuscript/endpoint_lower.tex:169
\begin{theorem}[Matching arbitrary-weight four-state lower bound]
\label{thm:ext-weightdegenerate}
Let $\widehat C_r^{\detp}$ and $\widehat C_r^{\stp}$ denote the two/three-output
four-state degree envelopes in which all positive source weights are allowed.
There is an absolute $c>0$ such that, for all sufficiently large $r$,
\[
 \widehat C_r^{\detp}\ge\widehat C_r^{\stp}
 \ge c\frac{r^2}{(\log r)^2}.
\]
Consequently no absolute-constant $O(r/\log r)$ bound holds in this weighted
four-state setting. The witnesses can have all posteriors in $[1/4,3/4]$
and polynomial generators inducing smooth strictly proper losses bounded
in $[0,1/2]$.
\end{theorem}

## phase10/research_20261007/manuscript/model.tex:35
\begin{lemma}[Contiguous flat optima and deficit forms]
\label{lem:flat}
A contiguous flat optimum exists for every $k\le N$, and every flat
optimum fills its budget when $k<N$. In particular, a contiguous optimum
at capacity $N-1$ consists of one adjacent pair and all remaining
singletons. A contiguous optimum at capacity $N-2$ consists of either
one consecutive triple or two disjoint adjacent pairs, with all remaining
states singletons. Therefore
\[
 q:=\OPT_{N-1}=\min_{1\le i<N}D(\{i,i+1\}).
\]
\end{lemma}

## phase10/research_20261007/manuscript/model.tex:75
\begin{lemma}[Two adjacent costs inside a triple]
\label{lem:triple}
For three ordered states $A<B<C$, with their original positive weights,
\[
 D(ABC)\ge D(AB)+D(BC).
\]
\end{lemma}

## phase10/research_20261007/manuscript/quartet_analytic_upper.tex:12
\begin{proposition}[Phase 9 weighted quartet estimate]
\label{prop:inherited}
For four distinct weighted states and nonnegative nonzero polynomial
curvature of degree at most $r\ge1$, let $R$ be the unrestricted
deterministic hierarchy price at capacities $(2,3)$. If $R\ge128$, then
\[
 R^2\le16r^2e^{20r/\sqrt R}.
\]
If $R\ge256$, then $R(\log R)^2\le1936r^2$. In particular, for $r\ge2$,
$R\le1936r^2/(\log r)^2$.
\end{proposition}

## phase10/research_20261007/manuscript/quartet_reduction.tex:4
\begin{theorem}[Consecutive quartet domination]
\label{thm:reduction}
Choose any cheapest adjacent pair $e$ of cost $q=\OPT_{N-1}$ and any
contiguous flat optimum $P$ at capacity $N-2$, of cost $F=\OPT_{N-2}$.
One of the following conclusions holds.
\begin{enumerate}[label=\textup{(\roman*)}]
\item There is a hierarchy with both levels flat optimal, so $R_N=1$.
\item The only nonsingleton cells of $P$ are two pairs $AB$ and $CD$ on
four consecutive original states $A<B<C<D$, and $e=BC$. For the source
restricted to $S=\{A,B,C,D\}$, keeping its original weights, its flat
values satisfy
\[
 \OPT_3(S)=q,\qquad \OPT_2(S)=F=D(AB)+D(CD),
\]
and its unrestricted deterministic $(2,3)$ hierarchy price satisfies
\[
 R_N\le R_4(S).
\]
\end{enumerate}
In particular, if $R_N>1$, conclusion \textup{(ii)} holds for every such
choice of $e$ and $P$. When $N=3$, necessarily $R_N=1$.
\end{theorem}

## phase10/research_20261007/manuscript/quartet_reduction.tex:85
\begin{corollary}[Equality of the all-size and quartet envelopes]
\label{cor:envelope}
For a fixed $C^2$ strictly convex generator $\varphi$ on $I$, let
$\mathcal C_N(\varphi)$ be the supremum of $R_N$ over $N$ distinct
locations in $I$ and positive weights. Then
\[
 \mathcal C_N(\varphi)\le\mathcal C_4(\varphi)\quad(N\ge3),
 \qquad
 \sup_{N\ge3}\mathcal C_N(\varphi)=\mathcal C_4(\varphi).
\]
The same equality holds after taking a supremum over any class of such
generators, in particular nonnegative nonzero polynomial curvatures of
degree at most $r$ on $[0,1]$.
\end{corollary}

## phase10/research_20261007/manuscript/quartet_reduction.tex:110
\begin{remark}[Meaning and limits of ``exact'']
The reduction has no multiplicative loss and preserves both flat
denominators exactly before any common weight normalization. It asserts
domination by a restriction, not equality of an individual source price
with the selected quartet price. The lifted quartet hierarchies form
only a subset of the global feasible hierarchies. The corollary asserts
equality of the supremum over all finite source counts with the quartet
supremum; it does not prove equality separately for every fixed $N>4$ and fixed
generator. Section~\ref{sec:embedding} instead constructs special polynomial
witnesses with exact deterministic price preservation.
\end{remark}

## phase10/research_20261007/manuscript/stochastic_comparison.tex:17
\begin{lemma}[Inherited two-level deterministic comparison]
\label{lem:ext-rounding}
For this finite-source problem,
\[
 \tfrac12 R_N\le R_N^{\stp}\le R_N.
\]
\end{lemma}

## phase10/research_20261007/manuscript/stochastic_comparison.tex:39
\begin{lemma}[Filling both hierarchy budgets]
\label{lem:exact-budgets}
Any hierarchy with at most $N-1$ fine cells and at most $N-2$ coarse
cells can be refined to those exact cardinalities without increasing
either distortion.
\end{lemma}

## theory_line_20261011/manuscript/structural_recourse.tex:79
\begin{lemma}[Risk and conditioning of every mixed set]
\label{lem:risk}
For a resident set containing $a$ old and $p$ new features, the refitted risk is
\begin{equation}
 L(a,p)=\frac{m(m-a)(n-p)}{mn-ap},
 \label{eq:risk}
\end{equation}
except at $(a,p)=(m,n)$, where it is zero by definition. Equivalently, after deleting $q=m-a$ old features,
\begin{equation}
 \ell(q,p)=\frac{mq(n-p)}{m(n-p)+pq}\quad(p<n),
 \qquad \ell(q,n)=0.
 \label{eq:delete-risk}
\end{equation}
For $a,p>0$ the mixed Gram matrix has eigenvalues $1\pm\sqrt{ap/(mn)}$, and its other eigenvalues, if any, equal one. Pure-family Gram matrices are identity matrices.
\end{lemma}

## theory_line_20261011/manuscript/structural_recourse.tex:120
\begin{theorem}[Sharp local trap and the smaller global optimum]
\label{thm:exchange}
For $0\le b<n$ set
\begin{equation}
 \theta_b=\frac{m(n-b)}{n(m-b)}.
 \label{eq:theta}
\end{equation}
For $0<\lambda<\theta_b$, every nonempty admissible move strictly increases $F_\lambda$ from $O$. At $\lambda=\theta_b$, the move deleting all $m$ old features and adding $b$ new features ties; for $\lambda>\theta_b$ it improves. For $b=0$ all pure deletions tie when $\lambda=1$.

For every $0<\lambda<m/n$, the unique globally optimal resident set in $D$ is $G$. In particular, throughout the strict-trap regime,
\[
 \frac{|O|}{|G|}=\frac{F_\lambda(O)}{F_\lambda(G)}=\frac mn.
\]
Every one-old-feature deletion has refitted risk cost one, whereas every pure addition to $O$ has task-risk improvement zero.
\end{theorem}

## theory_line_20261011/manuscript/structural_recourse.tex:155
\begin{corollary}[Well-conditioned local tests can miss unbounded width ratios]
\label{cor:condition}
All nonempty sets with at most $b<n$ new features, including every old-plus-proposal union, obey
\begin{equation}
 \lambda_{\min}(\operatorname{Gram})\ge1-\sqrt{b/n},\qquad
 \operatorname{cond}_2(\operatorname{Gram})
 \le\frac{1+\sqrt{b/n}}{1-\sqrt{b/n}}.
\end{equation}
Take $b\ge1$, $n=2b$ and fixed $0<\lambda<1/2$. The strict trap holds for every $m>n$, its width ratio is unbounded as $m$ grows, and all admissible matrices have condition number at most $3+2\sqrt2$.
\end{corollary}

## theory_line_20261011/manuscript/structural_recourse.tex:171
\begin{proposition}[Uniform gap and stability]
\label{prop:stability}
For $1\le b<n$ and $0<\lambda<\theta_b$, the minimum nonempty admissible objective increment is exactly
\begin{equation}
 \delta=\min\left\{\lambda,\;1-\lambda,\;
 m(1-b/n)-\lambda(m-b)\right\}>0.
 \label{eq:gap}
\end{equation}
For $b=0$ and $0<\lambda<1$ it is $1-\lambda$. If the target changes to $y+e$ with $\norm e\le\eta$, every admissible move remains strictly unfavorable whenever
\begin{equation}
 2\eta\sqrt m+\eta^2<\delta.
 \label{eq:robust}
\end{equation}
The narrower set still beats the old set if $\eta^2<\lambda(m-n)$.
\end{proposition}

## theory_line_20261011/manuscript/structural_recourse.tex:218
\begin{theorem}[Exact atomic-path barrier]
\label{thm:path}
For $m\le w<m+n$,
\begin{align}
 B_w&=\max_{a=w-n,\ldots,m-1} L(a,w-1-a)\label{eq:barrier}\\
 &=\frac{m}{\displaystyle\min_{q\in\{1,\ldots,d\}}
      \left\{m/q+n/(d+1-q)-1\right\}},
 \qquad d=m+n-w.\label{eq:closed}
\end{align}
For $w\ge m+n$, $B_w=0$. In particular $B_{m+n-1}=m/(m+n-1)>0$, and the smallest peak width of any zero-risk atomic path is exactly $m+n$.
\end{theorem}

## theory_line_20261011/manuscript/structural_recourse.tex:321
\begin{proposition}[Conditional paired Hoeffding audit]
\label{prop:audit}
With probability at least $1-\delta$, simultaneously for every round and candidate,
\[
 |\widehat D_{t,j}-[R(f_{t,j})-R(f_{t,0})]|\le h_t.
\]
On this event, accepting only candidates satisfying
\begin{equation}
 \widehat D_{t,j}+h_t+\lambda(k_{t,j}-k_{t,0})\le-\tau
 \label{eq:audit-gate}
\end{equation}
certifies at least $\tau>0$ improvement in the risk-plus-width objective relative to that round's continuation candidate. Accepting a deletion when $\widehat D_{t,j}+h_t\le\rho_t$ certifies a risk increase at most $\rho_t$ relative to the same baseline.
\end{proposition}

## theory_line_20261011/round2/manuscript/finite_adam_deletion.tex:47
\begin{theorem}[Coordinate reachability and rejection condition]\label{thm:bound}
Fix $K\ge0$, finite initial coordinates, nonnegative integer ages $a_i$, $\nu_{i,0}\ge0$, and $\nu_{i,0}=0\Rightarrow m_{i,0}=0$. Run the above Adam rule at constant $\eta>0$ on any gradient sequence clipped to norm at most $G$. Set
\[
 r=\frac{\beta_1^2}{\beta_2},\quad c_* =\frac{(1-\beta_1)^2}{1-\beta_2},\quad
 Q_{i,0}=\begin{cases}m_{i,0}^2/\nu_{i,0}&\nu_{i,0}>0,\\0&\nu_{i,0}=0,\end{cases}
 \quad Q_{i,t}=rQ_{i,t-1}+c_*.
\]
For $1\le t\le K$ define
\begin{align*}
 A_{i,t}&=\eta\frac{\sqrt{(1-\beta_2^{a_i+t})Q_{i,t}}}{1-\beta_1^{a_i+t}},\\
 B_{i,t}&=\eta\frac{\beta_1^t|m_{i,0}|+G(1-\beta_1^t)}
 {(1-\beta_1^{a_i+t})\left(\sqrt{\beta_2^t\nu_{i,0}/(1-\beta_2^{a_i+t})}+\epsilon\right)},
 \qquad \rho_i(K)=\sum_{t=1}^K\min(A_{i,t},B_{i,t}).
\end{align*}
Then $|\theta_{i,K}-\theta_{i,0}|\le\rho_i(K)$ for every coordinate. Propagate these boxes through the network as below to obtain per-example loss bounds $L_n\le\ell_n\le U_n$. If $C_K=R_U(T_K(S))$ is the realized continuation loss and
\begin{equation}
 |U|^{-1}\sum_n L_n-C_K>\tau_q,                           \label{eq:reject}
\end{equation}
then this deletion cannot be selected over continuation by the real-arithmetic rule.
\end{theorem}

## theory_line_20261011/round2/manuscript/finite_adam_deletion.tex:104
\begin{proposition}[A 42-step state-pair obstruction]\label{prop:state}
There exist two initialized states of the same tanh/CE/Adam learner, with one input, five hidden units, two classes, and the same future 42 fit batches, such that their current parameters, coordinate ages, second moments, predictions, every immediate ablation loss, and all current parameter derivatives on fixed data coincide. They differ only in the sign of the first moment of a deletable hidden bias. Deleting that unit leaves width four. For state signs $s\in\{-1,+1\}$,
\[
 \D_{42}(-1)>.0115,\qquad \D_{42}(+1)<-.0117.
\]
Their initial moments are realizable by norm-bounded input streams to Adam. Reachability of the full states from training this CE network is not established. No predictor using only the common observations can always make the exact non-abstaining sign or $.002$-eligibility decision on this domain.
\end{proposition}