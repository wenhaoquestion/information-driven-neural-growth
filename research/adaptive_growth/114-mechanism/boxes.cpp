// Integrate on a dyadic partition of folded calibration space.
// Tables supplied by the checked moment routines of study 90.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>

namespace {
using std::max;
using std::min;
constexpr double k=2./3, pad=1e-12;
struct Mass { double p,u,v,q; };

struct Tiles {
    int n, m;
    double r;
    const double *x, *e, *w, *z;
    double *lower, *upper;
    int count=0;

    // Folded normal CDF and first two incomplete moments are consecutive.
    Mass moments(int i, int j, int t) const {
        auto diff = [=](const double *p, int l, int h=0) {
            return p[3*(l+t)+h]-p[3*l+h];
        };
        double a=r*diff(z,j), b=(1-r)*diff(z,i);
        double p=a*diff(w,i)+b*diff(w,j);
        return {p, k*a*diff(w,i,1), k*b*diff(w,j,1),
                p/3+k*k*(a*diff(w,i,2)+b*diff(w,j,2))};
    }

    void visit(int i, int j, int t) {
        double a=r*e[i], b=(1-r)*e[j], c=r*e[i+t], f=(1-r)*e[j+t];
        double u=k*x[i]*a/(a+f)-pad, U=k*x[i+t]*c/(c+b)+pad;
        double v=k*x[j]*b/(c+b)-pad, V=k*x[j+t]*f/(a+f)+pad;
        if (U+V<k-pad || u-V>k+pad || U-v<-pad) return;
        bool inside=u+v>k+pad && u-V>pad && U-v<k-pad;
        const double range=k*((U-u)+(V-v));
        if (t>1 && (!inside || range>1./m)) {
            int h=t/2;
            visit(i,j,h); visit(i+h,j,h); visit(i,j+h,h); visit(i+h,j+h,h);
            return;
        }
        ++count;
        auto [p,mu,mv,q]=moments(i,j,t);
        double d=k*(mu+mv-k*p), s=k*(k*p-mu+mv);
        if (p<=0) return;
        auto bin=[&](double a){return std::clamp(int(m*a),0,m/2);};
        int width=m/2+1;
        // Upper integral. Group outer tiles by center of mass, then for
        // each bin commit to either one of the two plans throughout.
        int h=bin(d/p)*width+bin(s/p);
        upper[3*h]+=p;
        upper[3*h+1]+=inside ? max(0.,d) : p*max(0.,k*(U+V-k)+pad);
        upper[3*h+2]+=inside ? max(0.,s) : p*max(0.,k*(k-u+V)+pad);
        if (!inside) return;
        // Lower integral. Round outward then spread each mean between
        // opposite endpoints of the rectangle in damage coordinates.
        int l=bin(k*(u+v-k)-pad), b0=bin(k*(k-U+v)-pad);
        int L=bin(k*(U+V-k)+pad)+1, B=bin(k*(k-u+V)+pad)+1;
        double high1=std::clamp((m*d-l*p)/(L-l),0.,p);
        double high2=std::clamp((m*s-b0*p)/(B-b0),0.,p);
        L=min(L,width-1); B=min(B,width-1);
        double both=max(0.,high1+high2-p);
        lower[L*width+B]+=both;
        lower[L*width+b0]+=high1-both;
        lower[l*width+B]+=high2-both;
        lower[l*width+b0]+=max(0.,p-high1-high2);
    }
};
}

extern "C" int grid(int n, int m, double r, const double *x, const double *e,
                    const double *w, const double *z, double *lower, double *upper) {
    Tiles t{n,m,r,x,e,w,z,lower,upper};
    t.visit(0,0,n);
    return t.count;
}
