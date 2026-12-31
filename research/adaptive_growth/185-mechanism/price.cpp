// A reference price per old observation. Integrate code-wise surpluses
// against it, keeping every orientation in the lower comparison.
#include <array>
#include <algorithm>
#include <cmath>
#include <cassert>
#include <vector>
using std::min;
using std::max;
using real=long double;
constexpr double eps=3e-12;
struct Affine{
    double p,q,x,y;
    Affine operator-(Affine b) const {return {p-b.p,q-b.q,x-b.x,y-b.y};}
    double eval(double P,double Q,double U,double V) const {
        return p*P+q*Q+x*U+y*V;
    }
};
struct Region{
    int i,j,h;
    double a,b;
    double P,Q,U,V;
};
struct Active {
    int i,j,h;
    double a,b;
    double P,Q;  // integrated masses
    double integral;
    double l,L,r,R;
};
struct Item{
    double prob,weight;
    Affine f;
    Active box;
};
struct Integral{
    int n;
    const double *tab;
    double unit;
    long long leaves=0;
    Region region(int i,int j,int h,double r) const {
        auto x=tab+4*i, y=tab+4*j, X=x+4*h, Y=y+4*h;
        double a=max(0.,r*x[3]/(r*x[3]+(1-r)*Y[3])-eps);
        double b=min(1.,r*X[3]/(r*X[3]+(1-r)*y[3])+eps);
        return {i,j,h,a,b,
                r*(X[0]-x[0])*(Y[2]-y[2]),(1-r)*(Y[0]-y[0])*(X[2]-x[2]),
                (2./3)*r*(X[1]-x[1])*(Y[2]-y[2]),
                (2./3)*(1-r)*(Y[1]-y[1])*(X[2]-x[2])};
    }
    Active active(const Region &d,Affine f) const {
        // At fixed posterior the extrema are at coordinate endpoints.
        double A=f.p+unit*f.x*d.i, B=f.q+unit*f.y*d.j;
        double X=unit*f.x*d.h, Y=unit*f.y*d.h;
        double l=A+min(0.,X),L=A+max(0.,X),r=B+min(0.,Y),R=B+max(0.,Y);
        return {d.i,d.j,d.h,d.a,d.b,d.P,d.Q,f.eval(d.P,d.Q,d.U,d.V),
                d.a*l+(1-d.a)*r-eps,d.a*L+(1-d.a)*R+eps,
                d.b*l+(1-d.b)*r-eps,d.b*L+(1-d.b)*R+eps};
    }
    double positive(const Active &d,Affine f,double prior,double p,double q,int limit){
        double e=d.a*p+(1-d.a)*q, E=d.b*p+(1-d.b)*q;
        double hi=max(d.L-e,d.R-E);
        if(hi<=0)return 0;
        double lo=min(d.l-e,d.r-E);
        double value=d.integral-p*d.P-q*d.Q;
        if(lo>=0)return max(0.,value);
        if(d.h<=limit){
            ++leaves;
            // Chord upper bound for the positive part.
            return hi*std::clamp((value-lo*(d.P+d.Q))/(hi-lo),0.,d.P+d.Q);
        }
        int k=d.h/2;
        double ans=0;
        for(int i:{d.i,d.i+k})for(int j:{d.j,d.j+k}){
            Region next=region(i,j,k,prior);
            ans+=positive(active(next,f),f,prior,p,q,limit);
        }
        return ans;
    }
};
constexpr int orbits=12;
struct Old{
    Affine fit[36],line[36];
    int orbit[36];
    std::vector<Item> work[orbits];
    real bill=0;
    void setup(const double *ref){
        int k=0;
        for(int i=-5;i<=5;i+=2)for(int j=-5;j<=5;j+=2){
            int b=max(std::abs(i),std::abs(j));
            int f=(i*j<0?-1:1)*min(std::abs(i),std::abs(j));
            int t=((b-1)/2)*((b+1)/2)+(f+b)/2;
            assert(t>=0 && t<orbits);
            orbit[k]=t;
            double d=(i*i+j*j)/25.;
            fit[k]={d,d,-.4*(i+j),-.4*(i-j)};
            line[k]=fit[k];
            line[k].p+=ref[2*t];
            line[k].q+=ref[2*t+1];
            ++k;
        }
    }
    void add(Integral &g,double prob,double w,int coarse){
        int h=g.n/coarse;
        for(int i=0;i<g.n;i+=h)for(int j=0;j<g.n;j+=h){
            Region r=g.region(i,j,h,prob);
            if(!r.P && !r.Q)continue;
            double top=100,next=100;
            int a=-1,b=-1;
            for(int k=0;k<36;k++){
                double l=line[k].eval(r.P,r.Q,r.U,r.V);
                if(l<next){
                    if(l<top){next=top;b=a;top=l;a=k;}
                    else{next=l;b=k;}
                }
            }
            Affine u={.5*(line[a].p+line[b].p),.5*(line[a].q+line[b].q),
                      .5*(line[a].x+line[b].x),.5*(line[a].y+line[b].y)};
            bill+=w*.5*(top+next);
            for(int k=0;k<36;k++){
                auto f=u-fit[k];
                Active d=g.active(r,f);
                if(max(d.L,d.R)<-.61)continue;
                // Keep unweighted box on items. A single orbit surplus
                // must pool the two possible replies before maximizing.
                work[orbit[k]].push_back({prob,w,f,d});
            }
        }
    }
};
extern "C" long long dual(int n,int coarse,const double *tab,double prior,int query,
                           const double *ref,const int *where,const double *lines,double *out){
    Integral g{n,tab,16./(3*n)};
    Old old;
    old.setup(ref);
    if(query){
        double w=.28+.44*prior;
        old.add(g,.72*prior/w,w,coarse);
        old.add(g,.28*prior/(1-w),1-w,coarse);
    }else old.add(g,prior,1,coarse);
    out[0]=old.bill;
    for(int k=0;k<orbits;k++){
        for(int j=where[k];j<where[k+1];j++){
            double p=lines[2*j],q=lines[2*j+1];
            assert(min(p,q)>-.61);
            real total=0;
            for(auto &t:old.work[k]){
                total+=t.weight*g.positive(t.box,t.f,t.prob,p,q,1);
            }
            out[1+j]=total;
        }
    }
    return g.leaves;
}
