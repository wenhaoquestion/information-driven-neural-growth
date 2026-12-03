/* Independent double-precision refit for the fixed twelve-feature study.
 * Every quadratic factor is evaluated as an explicit polynomial in all 66
 * pair products; derivatives accumulate separately for both edge endpoints.
 * No learner code, forecast or learned vector is an input to this refit.
 */
#include <math.h>
#include <stdint.h>
#include <string.h>

enum { J=12, M=66, ARMS=10, WARM=384, T=12288 };
enum { SELECTED, BLIND, EXPLICIT, RANK1, RANK2, CUT, EXACT, LINEAR, FULL, BASE };

void refit(const int8_t *signs, const double *bases, const uint8_t *labels,
           const double *initial, const int32_t *births, const int32_t *pair_ids,
           const int32_t *coordinates, const int32_t *tracked,
           double *forecasts, double *coefficients) {
    int left[M], right[M];
    int index=0;
    for (int i=0;i<J;++i)
        for (int j=i+1;j<J;++j) {
            left[index]=i;
            right[index++]=j;
        }
    for (int m=0;m<ARMS;++m) {
        double main[J+1]={0}, acc=1, weights[M]={0}, explicit_acc=1;
        double f[2][J]={{0}}, fg[2][J];
        int nf = m<=CUT ? (m==RANK2 ? 2 : 1) : 0;
        int nactive=0, active[M];
        const double lr=.2*(m==FULL ? sqrt((J+1.)/(J+1+M)) : 1.);
        for (int v=0;v<2;++v)
            for (int i=0;i<J;++i) {
                f[v][i]=initial[v*J+i];
                fg[v][i]=1.;
            }
        if (m==FULL)
            for (int j=0;j<M;++j) active[nactive++]=j;
        for (int k=0;k<WARM+T;++k) {
            const int8_t *z=signs+k*J;
            const int deploy=k-WARM, visit=deploy+1;
            if (m==CUT && deploy==0) {
                memset(f[1],0,sizeof(f[1]));
                f[1][coordinates[m]]=1./sqrt(J-1.);
                nf=2;
            }
            double phi[M], gradient[2][J]={{0}};
            double logit=log(bases[k]/(1.-bases[k]))+main[0];
            for (int i=0;i<J;++i) logit+=main[i+1]*z[i];
            for (int e=0;e<M;++e) {
                int i=left[e], j=right[e];
                phi[e]=z[i]*z[j];
                for (int v=0;v<nf;++v) {
                    logit+=f[v][i]*f[v][j]*phi[e];
                    gradient[v][i]+=f[v][j]*phi[e];
                    gradient[v][j]+=f[v][i]*phi[e];
                }
            }
            for (int j=0;j<nactive;++j) {
                int e=active[j];
                logit+=weights[e]*phi[e];
            }
            double p=m==BASE ? bases[k] : 1./(1.+exp(-logit));
            if (deploy>=0) {
                forecasts[m*T+deploy]=p;
                for (int edge=0;edge<2;++edge) {
                    int e=tracked[edge];
                    double beta=weights[e];
                    for (int v=0;v<nf;++v)
                        beta+=f[v][left[e]]*f[v][right[e]];
                    coefficients[(m*2+edge)*T+deploy]=beta;
                }
            }
            if (m==BASE) continue;
            double r=labels[k]-p;
            acc+=r*r;
            double delta=lr*r/sqrt(acc);
            main[0]+=delta;
            for (int i=0;i<J;++i) main[i+1]+=delta*z[i];
            for (int v=0;v<nf;++v)
                for (int i=0;i<J;++i) {
                    double g=fmax(-2.,fmin(2.,r*gradient[v][i]-.0001*f[v][i]));
                    fg[v][i]+=g*g;
                    f[v][i]+=.1*g/sqrt(fg[v][i]);
                }
            for (int j=0;j<nactive;++j) {
                int e=active[j];
                if (m==EXPLICIT) {
                    double g=fmax(-2.,fmin(2.,r*phi[e]-.0001*weights[e]));
                    explicit_acc+=g*g;
                    weights[e]+=.1*g/sqrt(explicit_acc);
                } else weights[e]+=delta*phi[e];
            }
            if (visit<1) continue;
            for (int j=0;j<4;++j) {
                if (births[4*m+j]!=visit) continue;
                if (m==EXACT || m==EXPLICIT) active[nactive++]=pair_ids[4*m+j];
                else if (m==SELECTED || m==BLIND) {
                    memset(f[1],0,sizeof(f[1]));
                    f[1][coordinates[m]]=1./sqrt(J-1.);
                    nf=2;
                }
            }
        }
    }
}
