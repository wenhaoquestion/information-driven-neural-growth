/* Local fixed-bank microbenchmark. Width varies only as a loop bound.
   Input arrays are prepared and checked in native_benchmark.py. */
#include <math.h>
#include <stdint.h>
#include <time.h>

static uint64_t ticks(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint64_t)t.tv_sec * 1000000000ULL + (uint64_t)t.tv_nsec;
}

static double weighted_mean(const double *logw, const double *p, int n) {
    double top=logw[0];
    for (int i=1;i<n;i++) if (logw[i]>top) top=logw[i];
    double num=0.0, den=0.0;
    for (int i=0;i<n;i++) {
        double w=exp(logw[i]-top);
        num+=w*p[i];
        den+=w;
    }
    return num/den;
}

void replay(int n, int j, int k, int profile, const int32_t *split,
            const int32_t *left, const int32_t *features, const uint8_t *bits,
            const double *base, const uint8_t *labels, double *incumbents,
            double *sides, double *choices, double *output, double *times) {
    double exp_neg[5], delta[5], shifted[5], increment[5];
    int indices[45];
    double components[46];
    for (int g=0;g<5;g++) {
        exp_neg[g]=exp(2-g);
        delta[g]=expm1(g-2);
    }
    uint64_t selection=0,prediction=0,update=0,start=0,routed=0,offered=0;
    for (int i=0;i<n;i++) {
        if (profile) start=ticks();
        const uint8_t *row=bits+i*j;
        int node=0;
        while (split[node]>=0) node=left[node]+row[split[node]];
        int leaf=-split[node]-1;
        const int32_t *ids=features+leaf*k;
        for (int c=0;c<k;c++) indices[c]=2*c+row[ids[c]];
        if (profile) routed=ticks();
        double q=base[i];
        for (int g=0;g<5;g++) shifted[g]=1/(1+((1-q)/q)*exp_neg[g]);
        double *root=incumbents+leaf*5;
        double *side=sides+leaf*k*10;
        double *choice=choices+leaf*(k+1);
        components[0]=weighted_mean(root,shifted,5);
        for (int c=0;c<k;c++) components[c+1]=weighted_mean(side+5*indices[c],shifted,5);
        output[i]=weighted_mean(choice,components,k+1);
        if (profile) offered=ticks();
        int y=labels[i];
        for (int g=0;g<5;g++) {
            increment[g]=y*(g-2)-log1p(q*delta[g]);
            root[g]+=increment[g];
        }
        for (int c=0;c<=k;c++)
            choice[c]+=y ? log(components[c]) : log1p(-components[c]);
        for (int c=0;c<k;c++)
            for (int g=0;g<5;g++) side[5*indices[c]+g]+=increment[g];
        if (profile) {
            uint64_t end=ticks();
            selection+=routed-start; prediction+=offered-routed; update+=end-offered;
        }
    }
    times[0]=selection; times[1]=prediction; times[2]=update;
}
