// Independent numerical audit. Condition on the absolute half-sum x.
// Split the other axis at decision cuts. Score all nine magnitude pairs
// by their integrated costs on the resulting segments.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;

static double root(double target, double c, double scale=1) {
    double lo=0,hi=9;
    if(target<=c) return 0;
    for(int k=0;k<43;++k){
        double m=(lo+hi)/2;
        if((scale*m+c)*exp(2*m*m/3)<target) lo=m;
        else hi=m;
    }
    return (lo+hi)/2;
}

extern "C" void slices(double prior,int n,const double* xs,const double* ws,
                      int first,const double* premium,double* out){
    double pi=acos(-1.);
    for(int i=0;i<n;++i){
        double x=xs[i], r=prior, a=r/(1-r)*exp(2*x*x/3);
        vector<double> cuts{0.,9.,root(a*x,0.)};
        auto diagonal=[&](double level,bool big){
            double h=1.5*level;
            if(big) cuts.push_back(root(a*(h-x),-h));
            else {
                cuts.push_back(root(a*(x-h),h));
                cuts.push_back(root(a*(x+h),-h));
            }
        };
        for(double z:{.2,.4,.6,.8}){
            double h=1.5*z;
            cuts.push_back(root(a*(x-h)/h,1.,0.));
            cuts.push_back(root(a*h,-h));
            if(z==.4 || z==.8){
                diagonal(z,true); diagonal(z,false);
            }
        }
        if(first){
            for(int k=1;k<=4;++k){
                diagonal(.4-premium[3*k]/.8,true);
                diagonal(.4+premium[3*k+1]/.8,false);
                diagonal(.8-premium[3*k+1]/.8,true);
                diagonal(.8+premium[3*k+2]/.8,false);
            }
            diagonal(.6,true); diagonal(.6,false);
        }else{
            for(int k=1;k<=11;++k) {
                diagonal(k/10.,true); diagonal(k/10.,false);
            }
        }
        sort(cuts.begin(),cuts.end());
        double fw=ws[i]*r*2*exp(-x*x/3)/sqrt(3*pi);
        double fn=ws[i]*(1-r)*2*exp(-x*x)/sqrt(pi);
        double prev=0,thin=0,wide=0,temp=1;
        for(double y:cuts){
            if(y-prev<1e-13) continue;
            double t=erf(y),w=erf(y/sqrt(3.)),e=exp(-y*y/3);
            double positive=fw*(t-thin),negative=fn*(w-wide);
            double mass=positive+negative;
            double u=2*x/3*positive, v=2*fn/3*sqrt(3/pi)*(temp-e);
            prev=y;thin=t;wide=w;temp=e;
            if(mass<=1e-21) continue;
            double best=1e30, freecost=1e30, fixed[3]={1e30,1e30,1e30};
            int selected=-1, tied[3]={};
            for(int j=0;j<3;++j) for(int l=0;l<3;++l){
                double b=(2*j+1)/5., f=(2*l+1)/5.;
                double loss=mass*(b*b+f*f)/2-b*(u+v)-f*abs(u-v);
                if(loss<best){best=loss;selected=j==l?j:-1;}
                if(j!=l) freecost=min(freecost,loss);
                for(int old=0;old<3;++old){
                    bool legal=first?(j==l && j==old):(j==l || j==old || l==old);
                    if(legal && loss<fixed[old]){
                        fixed[old]=loss;
                        tied[old]=j==l;
                    }
                }
            }
            out[0]+=best;
            out[1]+=mass;
            if(selected>=0) out[2]+=mass;
            for(int k=0;k<5;++k){
                double* slot=out+3+12*k;
                if(first){
                    double pay=2*freecost;
                    int old=-1;
                    for(int j=0;j<3;++j){
                        double bill=2*fixed[j]+mass*premium[3*k+j];
                        if(bill<pay){old=j;pay=bill;}
                    }
                    slot[0]+=pay;
                    if(old>=0) slot[1+old]+=mass;
                    if(old!=selected) slot[4]+=mass;
                    slot[5]+=(old<0?freecost:fixed[old])-best;
                }else{
                    for(int j=0;j<3;++j){
                        double saving=fixed[j]-best;
                        double threshold=.04*k*mass;
                        bool buy=saving>threshold+1e-14*mass;
                        slot[j]+=min(saving,threshold);
                        if(buy) slot[3+j]+=mass;
                        if(!buy && tied[j]) slot[6+j]+=mass;
                    }
                }
            }
        }
    }
}
