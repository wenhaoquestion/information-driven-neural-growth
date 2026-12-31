// An implementable old assignment on the two folded calibration axes.
// A uniform winner throughout a box lets us pool its moments immediately.
// At the finest resolution commit to the winner for the entire cell.
#include <algorithm>
#include <cassert>
#include <cmath>

namespace {
struct Line {
    double p, q, u, v;
    double value(double P, double Q, double U, double V) const {
        return p*P + q*Q + u*U + v*V;
    }
};

struct Rule {
    int n;
    const double *axis;
    Line lines[12]{};
    long double moments[12][4]{};
    long leaves = 0;

    bool pool(int winner, int i, int j, int h, double lo, double hi) const {
        double step = 16./(3*n);
        auto m = lines[winner];
        for(int k=0; k<12; ++k) {
            if(k == winner) continue;
            auto t = lines[k];
            double x = t.u-m.u, y = t.v-m.v;
            double a = t.p-m.p + step*x*(i+(x<0 ? h : 0));
            double b = t.q-m.q + step*y*(j+(y<0 ? h : 0));
            if(std::min(lo*a+(1-lo)*b, hi*a+(1-hi)*b) <= 1.e-12) return false;
        }
        return true;
    }

    void visit(int i, int j, int h, double pos, double neg) {
        auto x = axis+4*i, y = axis+4*j, X = x+4*h, Y = y+4*h;
        double P = pos*(X[0]-x[0])*(Y[2]-y[2]);
        double Q = neg*(Y[0]-y[0])*(X[2]-x[2]);
        double U = pos*(2./3)*(X[1]-x[1])*(Y[2]-y[2]);
        double V = neg*(2./3)*(Y[1]-y[1])*(X[2]-x[2]);
        if(P+Q == 0) return;  // default first code for zero numerical mass
        int k = 0;
        double best = lines[0].value(P,Q,U,V);
        for(int r=1; r<12; ++r) {
            double z = lines[r].value(P,Q,U,V);
            if(z < best) { best = z; k = r; }
        }
        if(h>1) {
            double lo = pos*x[3]/(pos*x[3]+neg*Y[3]);
            double hi = pos*X[3]/(pos*X[3]+neg*y[3]);
            // Last bin includes overflow. Never use a finite support test there.
            if(i+h==n || j+h==n || !pool(k,i,j,h,lo,hi)) {
                int s = h/2;
                for(int r: {i,i+s}) for(int c: {j,j+s}) visit(r,c,s,pos,neg);
                return;
            }
        }
        moments[k][0] += P;
        moments[k][1] += Q;
        moments[k][2] += U;
        moments[k][3] += V;
        ++leaves;
    }
};
}

extern "C" long tally(int n, const double *axis, double p, int ask,
                      const double *reference, double *out) {
    assert(n>0 && !(n & (n-1)));
    Rule rule{n,axis};
    int k=0;
    for(int a: {1,3,5}) for(int b=-a; b<=a; b+=2) {
        double c = (a*a+b*b)/25.;
        rule.lines[k] = {c+reference[2*k], c+reference[2*k+1], -.4*(a+b), -.4*(a-b)};
        ++k;
    }
    if(ask) {
        rule.visit(0,0,n,.72*p,.28*(1-p));
        rule.visit(0,0,n,.28*p,.72*(1-p));
    } else rule.visit(0,0,n,p,1-p);
    for(int j=0; j<12; ++j) for(int u=0; u<4; ++u)
        out[4*j+u] = rule.moments[j][u];
    return rule.leaves;
}
