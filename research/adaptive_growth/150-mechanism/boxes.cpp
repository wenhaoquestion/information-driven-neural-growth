// Adaptive integration of the pair risk and one tent per magnitude cell.
// At each split the prior and the exact code grid stay fixed.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
using std::min;
using std::max;
using real=long double;
constexpr double eps=2e-12;
constexpr int K=5;
struct Sum {
    real lo=0, hi=0;
    void add(real a,real b){lo+=a;hi+=b;}
    void exact(real x){add(x,x);}
};
struct Line {
    double l,h;
    int axis; // 0 constant, 1 larger, 2 smaller
    double slope, intercept;
    bool single;
};
struct Job {
    // axis rows store a folded CDF, first moment, second CDF and exp.
    const double *tab, *caps;
    int n;
    double r,s;
    bool first;
    Sum value, mass[3], cost[3][K], above[3][K], sing[3][K];
    uint64_t leaves=0;
    static int cell(double t){return (t>.4)+(t>.8);}
    static double coordinate(double t){
        double z=.2+.4*cell(t);
        return .5*z*z-z*t;
    }
    void visit(int i,int j,int h){
        const double *x=tab+4*i, *y=tab+4*j, *X=x+4*h, *Y=y+4*h;
        double p=r*x[3]/(r*x[3]+s*Y[3]), q=r*X[3]/(r*X[3]+s*y[3]);
        double step=16./(3*n);
        double ul=step*i*p-eps, uh=step*(i+h)*q+eps;
        double vl=step*j*(1-q)-eps, vh=step*(j+h)*(1-p)+eps;
        double bl=ul+vl, bh=uh+vh;
        double fl=max({0.,ul-vh,vl-uh}), fh=max(uh-vl,vh-ul);
        int B=cell(bl), F=cell(fl);
        bool stable=B==cell(bh)&&F==cell(fh);
        auto split=[&](){
            int k=h/2;
            visit(i,j,k);visit(i+k,j,k);visit(i,j+k,k);visit(i+k,j+k,k);
        };
        if(h>1 && (!stable || (!first && fl==0))){split();return;}
        auto measure=[&](){
            return real(r)*(real(X[0])-x[0])*(real(Y[2])-y[2])
                  +real(s)*(real(X[2])-x[2])*(real(Y[0])-y[0]);
        };
        // A last unresolved cell can touch several tents. Bound each
        // separately. Every tent is zero at its support boundary.
        if(!stable){
            ++leaves;
            real w=measure();
            if(!first) value.add(w*(coordinate(bh)+coordinate(fh)),
                                 w*(coordinate(bl)+coordinate(fl)));
            for(int a=cell(bl);a<=cell(bh);++a)
            for(int b=cell(fl);b<=min(a,cell(fh));++b){
                if((a==b)!=first) continue;
                int t=first?a:3-a-b;
                mass[t].add(0,w);
                double d=(first?.8:.4)*max(bh-bl,fh-fl);
                for(int k=0;k<K;++k){
                    const double *c=caps+2*(K*t+k);
                    cost[t][k].add(0,w*min(c[1],d+eps));
                    if(d+eps>c[0]) above[t][k].add(0,w);
                    if(!first && t!=1 && c[1]>0) sing[t][k].add(0,w);
                }
            }
            return;
        }
        bool active=((B==F)==first);
        if(!active && first){++leaves;return;}
        int t=first?B:3-B-F;
        Line lines[3];
        int count=0, win=0;
        bool clear=true;
        double dl=1e9,dh=1e9;
        if(active){
            auto push=[&](int axis,double slope,double edge,bool isSingle=false){
                double l=axis==1?bl:fl, u=axis==1?bh:fh;
                if(slope<0) std::swap(l,u);
                lines[count++]={slope*(l-edge)-eps,slope*(u-edge)+eps,
                                axis,slope,-slope*edge,isSingle};
            };
            if(first){
                if(t<2) push(1,-.8,.4+.4*t);
                if(t>0) push(2,.8,.4*t);
            }else{
                if(t==0){push(1,.4,.8,true);push(2,-.4,.8,true);push(2,.4,.4);}
                if(t==1){push(1,.4,.8);push(2,-.4,.4);}
                if(t==2){push(1,.4,.4,true);push(1,-.4,.8);push(2,-.4,.4,true);}
            }
            for(int m=0;m<count;++m){
                dl=min(dl,lines[m].l);
                if(lines[m].h<dh){win=m;dh=lines[m].h;}
            }
            for(int m=0;m<count;++m) if(m!=win && lines[m].l<=dh) clear=false;
            bool need=!clear;
            for(int k=0;k<2*K;++k){
                double c=caps[2*K*t+k];
                if(dl<=c && c<=dh) need=true;
            }
            if(h>1 && need){split();return;}
        }
        ++leaves;
        real w=measure();
        real u=real(r)*(real(X[1])-x[1])*(real(Y[2])-y[2])*2/3;
        real v=real(s)*(real(X[2])-x[2])*(real(Y[1])-y[1])*2/3;
        real big=u+v, small=std::abs(u-v);
        if(!first){
            real a=(1+2*B)/5.L,b=(1+2*F)/5.L;
            real fixed=w*(a*a+b*b)/2-a*big;
            value.add(fixed-b*(fl>0?small:w*fh),fixed-b*small);
        }
        if(!active) return;
        mass[t].exact(w);
        auto line=lines[win];
        real center=w*line.intercept+line.slope*(line.axis==1?big:small);
        real low=clear&&(fl>0||line.axis==1)?center:w*max(0.,dl);
        real high=clear&&(fl>0||line.axis==1)?center:w*dh;
        for(int k=0;k<K;++k){
            const double *c=caps+2*(K*t+k);
            cost[t][k].add(dl>=c[0]?w*c[0]:(dh<c[0]?low:w*max(0.,dl)),
                           min(high,w*c[1]));
            above[t][k].add(dl>c[1]?w:0,dh>c[0]?w:0);
            if(!first && t!=1 && c[1]>0){
                bool sure=clear&&line.single;
                bool possible=!clear||line.single;
                sing[t][k].add(sure&&dh<=c[0]?w:0,possible&&dl<=c[1]?w:0);
            }
        }
    }
};
extern "C" long integrate(int n,const double* table,double r,const double* caps,
                           int first,double* output){
    Job j{};
    j.n=n;j.tab=table;j.r=r;j.s=1-r;j.first=first;j.caps=caps;
    j.visit(0,0,n);
    auto send=[&](Sum x){*output++=double(x.lo); *output++=double(x.hi);};
    send(j.value);
    for(auto &m:j.mass) send(m);
    for(auto rows:{j.cost,j.above,j.sing}) for(int t=0;t<3;++t)
        for(auto &m:rows[t]) send(m);
    return j.leaves;
}
