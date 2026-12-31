// A lower bound on the integrated difference between two encoders.
// Refine only where the mixed cell or an active bit can change.
#include <algorithm>
#include <cmath>
#include <cassert>
using namespace std;

namespace {
constexpr double k=2./3, eps=2e-13;
struct Form {
    double a,b,c; // a + b U + c V
    Form operator-(Form t) const { return {a-t.a,b-t.b,c-t.c}; }
    Form operator+(Form t) const { return {a+t.a,b+t.b,c+t.c}; }
    Form operator*(double t) const { return {a*t,b*t,c*t}; }
    double low(double u,double U,double v,double V) const {
        return a+b*(b>0?u:U)+c*(c>0?v:V)-eps;
    }
};

// Probability and positive-part mean for l + Uniform[0,m] + Uniform[0,n].
struct Plane {
    double l,m,n,error;
    double prob(double t) const {
        if (t>=0) return 1;
        if (t+m+n<=0) return 0;
        if (t+n>=0) return 1-(-t/m)*(-t/n)/2;
        if (t+m>=0) return (t+m+n/2)/m;
        double z=t+m+n;
        return (z/m)*(z/n)/2;
    }
    double positive() const {
        if (l>=0) return l+(m+n)/2;
        if (l+m+n<=0) return 0;
        if (l+n>=0) return l+(m+n)/2-l*(-l/m)*(-l/n)/6;
        if (l+m>=0) {
            double x=l+m;
            return (x*x+x*n+n*n/3)/(2*m);
        }
        double z=l+m+n;
        return z*(z/m)*(z/n)/6;
    }
};

struct Bound {
    double r;
    const double *x,*e,*w,*z;
    Form lo,hi,d,s;
    int count=0;
    double sum=0;
    void visit(int i,int j,int t) {
        double a=r*e[i], b=(1-r)*e[j], A=r*e[i+t], B=(1-r)*e[j+t];
        double u=k*x[i]*a/(a+B)-eps, U=k*x[i+t]*A/(A+b)+eps;
        double v=k*x[j]*b/(A+b)-eps, V=k*x[j+t]*B/(a+B)+eps;
        if (U+V<k-eps || u-V>k+eps || U-v<-eps) return;
        bool in=u+v>k+eps && u-V>eps && U-v<k-eps;
        // min(lo+d,s) - min(hi,0). Where both choose D use d directly.
        Form zero{0,0,0}, change=lo+d-s;
        auto positive=[&](Form p){return p.low(u,U,v,V)>0;};
        auto negative=[&](Form p){return positive(zero-p);};
        bool refD=negative(hi), refA=positive(lo);
        bool newD=negative(hi+d-s), newA=positive(change);
        bool fixed=(refD||refA)&&(newD||newA);
        if (t>1 && (!in || !fixed)) {
            int h=t/2;
            visit(i,j,h); visit(i+h,j,h); visit(i,j+h,h); visit(i+h,j+h,h);
            return;
        }
        count++;
        double c=r*(z[3*(j+t)]-z[3*j]),f=(1-r)*(z[3*(i+t)]-z[3*i]);
        double p=c*(w[3*(i+t)]-w[3*i])+f*(w[3*(j+t)]-w[3*j]);
        Form val=refD ? (newD ? d : s-hi) : (newD ? lo+d : s);
        auto exact=[&](Form q) {
            return q.a*p+k*(q.b*c*(w[3*(i+t)+1]-w[3*i+1])
                           +q.c*f*(w[3*(j+t)+1]-w[3*j+1]));
        };
        if (fixed && in) { sum+=exact(val); return; }
        double h=x[t], X=x[i+t], Y=x[j+t];
        // Linear interpolation of the numerator after dividing by A+B.
        auto plane=[&](Form q) {
            auto err=[&](double x,double b) {
                return ((4./3+16./9*x*x)*(abs(q.a)+k*abs(b)*x)
                        +8./3*x*k*abs(b))*h*h/8;
            };
            double ax=a*(q.a+k*q.b*x[i]), bx=A*(q.a+k*q.b*X);
            double ay=b*(q.a+k*q.c*x[j]), by=B*(q.a+k*q.c*Y);
            double m=abs(ax-bx)/(A+B), n=abs(ay-by)/(A+B);
            return Plane{(min(ax,bx)+min(ay,by))/(A+B),max(m,n),min(m,n),
                         (A*err(X,q.b)+B*err(Y,q.c))/(A+B)+1.e-12};
        };
        // Ratio of maximum to minimum folded narrow density on the tile.
        double R=1/(1-2*h*(X+Y))+1.e-12, Q=(A+B)/(a+b)+1.e-12;
        if (in) {
            auto hinge=[&](Form g,bool upper){
                Plane m=plane(g);
                if (upper) return (m.positive()+m.error)*R*Q;
                return max(0.,m.positive()-m.error)/R;
            };
            sum+=exact(s)+p*(hinge(zero-hi,false)-hinge(zero-change,true));
        } else {
            double l=1,hp=1;
            for (Form g : {Form{-k,1,1},Form{0,1,-1},Form{k,-1,1}}) {
                Plane m=plane(g);
                l+=m.prob(m.l-m.error)-1;
                hp=min(hp,m.prob(m.l+m.error));
            }
            // Use lower and upper mass fractions and a pointwise gap floor.
            double floor=fixed ? val.low(u,U,v,V) :
                         min(d.low(u,U,v,V),s.low(u,U,v,V));
            sum+=p*floor*(floor>0 ? max(0.,l-1e-9)/(R*Q) : min(1.,(hp+1e-9)*R*Q));
        }
    }
};
}

extern "C" int gap(int n, double r, const double *x,const double *e,const double *w,
                   const double *z,const double *table,double *out) {
    auto get=[&](int i){return Form{table[3*i],table[3*i+1],table[3*i+2]};};
    Bound obj{r,x,e,w,z,get(0),get(1),get(2),get(3)};
    obj.visit(0,0,n);
    *out=obj.sum;
    return obj.count;
}
