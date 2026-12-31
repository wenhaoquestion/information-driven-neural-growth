// For fixed y every boundary is a cut in x. Enclose it on whole y strips.
#include <algorithm>
#include <cmath>
#include <cassert>
#include <vector>
using namespace std;

namespace {
constexpr double k=2./3;
struct Cut { int l,h; };
Cut larger(Cut a,Cut b) { return {max(a.l,b.l),max(a.h,b.h)}; }
Cut smaller(Cut a,Cut b) { return {min(a.l,b.l),min(a.h,b.h)}; }

struct Field {
    int n;
    double r;
    const double *x,*e,*wide,*thin;
    // U+c V > z. With L=3z/2, compare r exp(2x²/3)(x-L)
    // against (1-r) exp(2y²/3)(L-c y). Allow a range of L.
    Cut cut(int j, double c, double lo, double hi) const {
        assert(0<=lo && lo<=hi && hi<1.5);
        double a=lo-max(c*x[j],c*x[j+1])-2e-13;
        double b=hi-min(c*x[j],c*x[j+1])+2e-13;
        double low=(1-r)*a*(a<0 ? e[j+1] : e[j]);
        double high=(1-r)*b*(b<0 ? e[j] : e[j+1]);
        auto find_x=[&](double z, double t) {
            int l=-1,h=n+1;
            while (h-l>1) {
                int i=(l+h)/2;
                if (r*e[i]*(x[i]-z)<t) l=i;
                else h=i;
            }
            return h;
        };
        return {max(0,find_x(lo-2e-13,low)-1), min(n,find_x(hi+2e-13,high))};
    }

    void add(int j, Cut left, Cut right, double *out) const {
        auto put=[&](int l,int h,bool inner) {
            if (l>=h) return;
            double a=r*(thin[3*j+3]-thin[3*j]);
            double b=(1-r)*(thin[3*h]-thin[3*l]);
            double p=a*(wide[3*h]-wide[3*l])+b*(wide[3*j+3]-wide[3*j]);
            double u=k*a*(wide[3*h+1]-wide[3*l+1]);
            double v=k*b*(wide[3*j+4]-wide[3*j+1]);
            double q=p/3+k*k*(a*(wide[3*h+2]-wide[3*l+2])+b*(wide[3*j+5]-wide[3*j+2]));
            double z[]={p,u,v,q,k*(u+v-k*p),k*(k*p-u+v)};
            for (int t=0;t<6;t++) {
                if (inner) out[2*t]+=z[t];
                out[2*t+1]+=z[t];
            }
        };
        int l=left.l,h=right.h;
        if (l>=h) return;
        int a=min(h,left.h),b=max(a,right.l);
        put(a,b,true);
        // For damage on partial strips use corner bounds, since the
        // unconditioned affine expression can be negative outside the cell.
        auto extra=[&](int l,int h) {
            if (l>=h) return;
            double p=out[1],s=out[9],t=out[11];
            put(l,h,false);
            p=out[1]-p;
            double a=r*e[l],b=r*e[h],c=(1-r)*e[j],d=(1-r)*e[j+1];
            double umax=k*x[h]*b/(b+c),umin=k*x[l]*a/(a+d),vmax=k*x[j+1]*d/(a+d);
            out[9]=s+p*k*max(0.,umax+vmax-k+1e-12);
            out[11]=t+p*k*max(0.,k-umin+vmax+1e-12);
        };
        extra(l,a); extra(b,h);
    }
};
}

extern "C" void pool(int n, double r, const double *x,const double *e,
                     const double *w,const double *z,int count,const double *table,double *out) {
    Field f{n,r,x,e,w,z};
    for (int j=0;j<n;j++) {
        Cut left=larger(f.cut(j,1,1,1),f.cut(j,-1,0,0));
        Cut right=f.cut(j,-1,1,1);
        if (left.l>=right.h) continue;
        for (int i=0;i<count;i++) {
            const double *p=table+3*i;
            Cut md=f.cut(j,p[0],p[1],p[2]);
            f.add(j,left,smaller(right,md),out+24*i);
            f.add(j,larger(left,md),right,out+24*i+12);
        }
    }
}
