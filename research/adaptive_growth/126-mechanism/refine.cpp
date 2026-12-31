// Native bills and the maximum discount from using the opposite code.
// All three routines work in the same folded square.
#include <algorithm>
#include <cmath>
using namespace std;

namespace {
constexpr double k=2./3, pad=2e-12;
struct Tile {
    int i,j,t;
    double l,h,p,q; // ranges for d and signed smaller magnitude times k
};
struct Integral {
    double r;
    const double *x,*e,*w,*z;
    double *out;
    double a,b,c,m;
    int count=0;

    Tile box(int i,int j,int t) const {
        double ax=r*e[i],ay=(1-r)*e[j],bx=r*e[i+t],by=(1-r)*e[j+t];
        double u=k*x[i]*ax/(ax+by),U=k*x[i+t]*bx/(bx+ay);
        double v=k*x[j]*ay/(bx+ay),V=k*x[j+t]*by/(ax+by);
        return {i,j,t,k*(u+v-k)-pad,k*(U+V-k)+pad,k*(u-V)-pad,k*(U-v)+pad};
    }
    struct Moments { double p,d,s; };
    Moments mass(Tile t) const {
        auto diff=[=](const double *v,int i,int h=0) {
            return v[3*(i+t.t)+h]-v[3*i+h];
        };
        double f=r*diff(z,t.j), g=(1-r)*diff(z,t.i);
        double p=f*diff(w,t.i)+g*diff(w,t.j);
        double u=k*f*diff(w,t.i,1), v=k*g*diff(w,t.j,1);
        return {p,k*(u+v-k*p),k*(u-v)};
    }
    template<int mode>
    void split(Tile t) {
        int i=t.i,j=t.j,n=t.t/2;
        visit<mode>(box(i,j,n)); visit<mode>(box(i+n,j,n));
        visit<mode>(box(i,j+n,n)); visit<mode>(box(i+n,j+n,n));
    }
    // A signed group. Allow any menu on the opposite code.
    void histogram(Tile t) {
        double l=max(0.,t.l),p=max(0.,t.p);
        // Always charge a full outer tile. d has step 1/64, s has step 1/256.
        int left=int(64*l),right=int(64*t.h),col=int(256*p);
        if (t.t>1 && (right>left+1 || t.q-p>1./256)) {
            split<2>(t);
            return;
        }
        ++count;
        double weight=max(0.,mass(t).p);
        if (left>=201 || right>left+1 || col>=115) out[201*115]+=4*weight;
        else out[left*115+col]+=weight;
    }
    // Choose 2d, 2a or intercept+slope*d only when winner is uniform.
    static int choice(double dl,double dh,double al,double ah,double alpha,double beta) {
        if (2*dh<min(2*al,alpha+beta*dl)-pad) return 1;
        if (2*ah<min(2*dl,alpha+beta*dl)-pad) return 2;
        if (alpha+beta*dh<min(2*dl,2*al)-pad) return 3;
        return 0;
    }
    template<int mode>
    void visit(Tile t) {
        if (t.h<0 || t.p>k*k+pad || t.q<(mode==0 ? -k*k-pad : 0)) return;
        if constexpr(mode==2) { histogram(t); return; }
        // mode zero bounds the reference, including both signs. One integrates
        // a single sign's loss difference against the reference.
        double l=t.l,h=t.h,sl=t.p,sh=t.q;
        bool pos=sl>=0,neg=sh<=0;
        double al=k*k-max(sh,mode==0 ? -sl : 0.)-pad;
        double ah=k*k-max({0.,sl,mode==0 ? -sh : 0.})+pad;
        bool inner=l>0 && al>0 && (mode==0 || pos);
        int j=choice(l,h,al,ah,a,b);
        int z=mode==0 ? j : choice(l,h,al,ah,c,m);
        if (mode==1 && ((j==z && (j==1 || j==2)) || 2*h<min(a+b*l,c+m*l)-pad)) return;
        bool fixed=inner && j && z && ((pos||neg)||(j!=2 && z!=2));
        if (!fixed && t.t>1) {split<mode>(t);return;}
        count++;
        auto [p,d,s]=mass(t);
        if (fixed) {
            auto cost=[&](int j,double alpha,double beta) {
                if (j==1) return 2*d;
                if (j==2) return 2*(k*k*p-(pos ? s : -s));
                return alpha*p+beta*d;
            };
            if (mode==0) {
                double v=cost(j,a,b);
                out[0]+=v; out[1]+=v;
            } else out[0]+=cost(z,c,m)-cost(j,a,b);
        } else {
            auto risk=[](double d,double f,double x,double y) {
                return max(0.,min({2*d,2*f,x+y*d}));
            };
            if (mode==0) {
                out[0]+=p*risk(l,al,a,b); out[1]+=p*risk(h,ah,a,b);
            } else {
                double floor=max(risk(l,al,c,m)-risk(h,ah,a,b),
                                 min({0.,c-a+(m-b)*l,c-a+(m-b)*h}));
                out[0]+=p*(inner ? floor : min(0.,floor));
            }
        }
    }
};
}
extern "C" int refine(int mode,int n,double r,const double *x,const double *e,
                      const double *w,const double *z,double *out,
                      double a,double b,double c,double m) {
    Integral obj{r,x,e,w,z,out,a,b,c,m};
    Tile t=obj.box(0,0,n);
    if (mode==0) obj.visit<0>(t);
    if (mode==1) obj.visit<1>(t);
    if (mode==2) obj.visit<2>(t);
    return obj.count;
}
