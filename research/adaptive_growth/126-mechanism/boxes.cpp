// Cover the positive mixed region with dyadic squares in folded label space.
// Store two lower distributions on a posterior lattice and an upper witness.
#include <algorithm>
#include <cmath>
using namespace std;

namespace {
constexpr double k=2./3, pad=1e-12;
struct Cover {
    int m;
    double r, intercept, rate;
    const double *x,*e,*w,*z;
    double *out;
    int count=0;
    void visit(int i,int j,int n) {
        double ax=r*e[i], ay=(1-r)*e[j], bx=r*e[i+n], by=(1-r)*e[j+n];
        double u=k*x[i]*ax/(ax+by)-pad, U=k*x[i+n]*bx/(bx+ay)+pad;
        double v=k*x[j]*ay/(bx+ay)-pad, V=k*x[j+n]*by/(ax+by)+pad;
        if (U+V<k-pad || u-V>k+pad || U-v<-pad) return;
        bool inside=u+v>k+pad && u-V>pad && U-v<k-pad;
        if (n>1 && (!inside || k*((U-u)+(V-v))>1./m)) {
            int h=n/2;
            visit(i,j,h); visit(i+h,j,h); visit(i,j+h,h); visit(i+h,j+h,h);
            return;
        }
        count++;
        auto diff=[=](const double *t,int l,int j=0) {
            return t[3*(l+n)+j]-t[3*l+j];
        };
        double l=r*diff(z,j), h=(1-r)*diff(z,i);
        double p=l*diff(w,i)+h*diff(w,j);
        if (p<=0) return;
        double mu=k*l*diff(w,i,1),mv=k*h*diff(w,j,1);
        double d=k*(mu+mv-k*p),a=k*(k*p-mu+mv);
        double d0=max(0.,k*(u+v-k)-pad),d1=max(0.,k*(U+V-k)+pad);
        double a0=max(0.,k*(k-U+v)-pad),a1=max(0.,k*(k-u+V)+pad);
        if (!inside) {
            out[0]+=p*min({2*d1,2*a1,intercept+rate*d1});
            return;
        }
        out[0]+=min({2*d,2*a,intercept*p+rate*d});
        // Enclose in a triangle with axial legs. For a concave minimum
        // of affine losses, spreading the mean to its vertices lowers cost.
        int width=m/2+8;
        int D=min(int(d0*m),m/2), A=int(a0*m);
        // d is clipped down to .5 where the whole tile exceeds that value.
        int R=d0>=.5 ? 1 : int(d1*m)-D+1;
        int T=int(a1*m)-A+1;
        if (D+2*R>=width || A+2*T>=width) return; // drop tile in lower sum
        double q=d0>=.5 ? 0 : clamp((d*m-D*p)/(2*R),0.,p/2);
        double t=clamp((a*m-A*p)/(2*T),0.,p/2);
        out[1+D*width+A]+=p-q-t;
        out[1+(D+2*R)*width+A]+=q;
        out[1+D*width+(A+2*T)]+=t;
    }
};
}

extern "C" int cover(int n,int m,double r,double intercept,double rate,
                     const double *x,const double *e,const double *w,const double *z,double *out) {
    Cover s{m,r,intercept,rate,x,e,w,z,out};
    s.visit(0,0,n);
    return s.count;
}
