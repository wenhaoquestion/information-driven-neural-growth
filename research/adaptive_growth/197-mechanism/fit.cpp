// A legal new label partition chosen once. Return its conditional bills
// under BOTH values of the new sign, without refitting at evaluation.
#include <algorithm>
#include <cmath>
#include <cassert>
using Real = long double;

struct Choice {
    int x,y;
    bool operator==(Choice v) const {return x==v.x && y==v.y;}
};
int level(double x) {
    if(x < -.8) return -5;
    if(x < -.4) return -3;
    if(x < 0) return -1;
    if(x <= .4) return 1;
    if(x <= .8) return 3;
    return 5;
}
double cost(int k,double x){return k*(.02*k-.2*x);}
Choice pick(double b,double f,int s) {
    int i=level(b), j=level(f);
    if(i!=5 || std::abs(j)==5 || j==3*s) return {i,j};
    int k=3*s;
    for(int h:{-5,5}) if(cost(h,f)<cost(k,f)) k=h;
    // If ordinary rounding is missing, compare the inner row and the edge.
    if(cost(k,f)-cost(j,f) >= .4*(b-.8)) return {3,j};
    return {5,k};
}
struct Tree {
    int n;
    const double *axis;
    double t;
    int s;
    Real pos=0,neg=0;
    long leaves=0;
    void box(int i,int j,int h){
        const double *x=axis+4*i,*y=axis+4*j,*X=x+4*h,*Y=y+4*h;
        double P=(X[0]-x[0])*(Y[2]-y[2]), Q=(Y[0]-y[0])*(X[2]-x[2]);
        if(P+Q==0) return;
        double U=(2./3)*(X[1]-x[1])*(Y[2]-y[2]);
        double V=(2./3)*(Y[1]-y[1])*(X[2]-x[2]);
        double mass=t*P+(1-t)*Q;
        Choice m=pick((t*U+(1-t)*V)/mass,(t*U-(1-t)*V)/mass,s);
        if(h>1){
            double lo=t*x[3]/(t*x[3]+(1-t)*Y[3]);
            double hi=t*X[3]/(t*X[3]+(1-t)*y[3]);
            double unit=16./(3*n);
            double u=unit*i*lo, v=unit*j*(1-hi);
            double a=unit*(i+h)*hi, b=unit*(j+h)*(1-lo);
            // Only an efficiency heuristic. Every leaf is priced with
            // its actual fixed choice, including cells crossing a boundary.
            if(!(m==pick(u+v,u-b,s) && m==pick(u+v,a-v,s) &&
                 m==pick(a+b,u-b,s) && m==pick(a+b,a-v,s))){
                int k=h/2;
                for(int r:{i,i+k}) for(int c:{j,j+k}) box(r,c,k);
                return;
            }
        }
        assert(std::abs(m.x)<5 || std::abs(m.y)==5 || m.y==3*s);
        double c=(m.x*m.x+m.y*m.y)/50.;
        pos+=P*c-.2*(m.x+m.y)*U;
        neg+=Q*c-.2*(m.x-m.y)*V;
        ++leaves;
    }
};
extern "C" long fit(int n,const double *axis,double t,int s,double *out){
    assert(t>0 && t<1 && std::abs(s)==1);
    Tree z{n,axis,t,s};
    z.box(0,0,n);
    out[0]=z.pos;
    out[1]=z.neg;
    return z.leaves;
}
