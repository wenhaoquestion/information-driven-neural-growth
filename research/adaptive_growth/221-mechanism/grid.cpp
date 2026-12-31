// Full-grid control. No subtree pooling or shared axis implementation.
#include <cmath>
#include <limits>
#include <vector>

extern "C" void grid(int n, double p, int ask, const double *ref, double *out) {
    std::vector<double> high(n),low(n),first(n);
    double last = 0, small = 0, density = 1;
    for(int i=0; i<n; ++i) {
        double x = i+1==n ? std::numeric_limits<double>::infinity() : (i+1)*8./n;
        double a = std::erf(x/std::sqrt(3.)), b = std::erf(x), d = std::exp(-x*x/3);
        high[i] = a-last;
        low[i] = b-small;
        first[i] = (density-d)*2/std::sqrt(3*std::acos(-1.));
        last = a; small = b; density = d;
    }
    long double t[48]{};
    for(int hint=0; hint<=ask; ++hint) {
        double r = p*(ask ? (hint ? .72 : .28) : 1);
        double s = (1-p)*(ask ? (hint ? .28 : .72) : 1);
        for(int i=0; i<n; ++i) for(int j=0; j<n; ++j) {
            double P=r*high[i]*low[j], Q=s*low[i]*high[j];
            if(P+Q==0) continue;
            double U=r*first[i]*low[j], V=s*low[i]*first[j];
            double best = 1.e6;
            int winner=0, k=0;
            for(int a=1; a<=5; a+=2) for(int b=-a; b<=a; b+=2,++k) {
                double fit = (a*a+b*b)*(P+Q)/25-.4*(a*(U+V)+b*(U-V));
                double value = fit+P*ref[2*k]+Q*ref[2*k+1];
                if(value<best) { best = value; winner = 4*k; }
            }
            t[winner]+=P;
            t[winner+1]+=Q;
            t[winner+2]+=U;
            t[winner+3]+=V;
        }
    }
    for(int i=0; i<48; ++i) out[i]=t[i];
}
