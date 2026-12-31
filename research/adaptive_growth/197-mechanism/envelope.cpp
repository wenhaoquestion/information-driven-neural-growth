// New-task lower bound for the pure signed menus. The score composition
// takes place after integration, before the old surplus calculation.
#include "fit.cpp"

double best(double b,double f){
    // The rectangle can extend outside b>=|f|. Bring these corners
    // back into the folded sector by swapping and joint negation.
    if(std::abs(f)>b){
        double small=f<0?-b:b;
        b=std::abs(f);
        f=small;
    }
    Choice z=pick(b,f,1);
    return cost(z.x,b)+cost(z.y,f);
}
struct Gap {
    int n;
    const double *axis;
    double t;
    Real lower=0,upper=0;
    long splits=0;
    void box(int i,int j,int h){
        const double *x=axis+4*i,*y=axis+4*j,*X=x+4*h,*Y=y+4*h;
        double P=t*(X[0]-x[0])*(Y[2]-y[2]), Q=(1-t)*(Y[0]-y[0])*(X[2]-x[2]);
        if(P+Q==0) return;
        double U=(2./3)*t*(X[1]-x[1])*(Y[2]-y[2]);
        double V=(2./3)*(1-t)*(Y[1]-y[1])*(X[2]-x[2]);
        double M=P+Q, mb=(U+V)/M, mf=(U-V)/M;
        double lo=t*x[3]/(t*x[3]+(1-t)*Y[3]);
        double hi=t*X[3]/(t*X[3]+(1-t)*y[3]);
        double unit=16./(3*n);
        double u=unit*i*lo, v=unit*j*(1-hi);
        double a=unit*(i+h)*hi, b=unit*(j+h)*(1-lo);
        double L=std::max(0.,u+v-3e-12),R=a+b+3e-12;
        double l=u-b-3e-12,r=a-v+3e-12;
        Choice z=pick(mb,mf,1);
        double bill=M*(z.x*z.x+z.y*z.y)/50.-.2*((z.x+z.y)*U+(z.x-z.y)*V);
        auto gap=[&](double x,double y){
            return cost(z.x,x)+cost(z.y,y)-best(x,y);
        };
        double maxgap=std::max({0.,gap(L,l),gap(L,r),gap(R,l),gap(R,r)});
        if(maxgap>2e-13 && h>1){
            int k=h/2;
            for(int x0:{i,i+k}) for(int y0:{j,j+k}) box(x0,y0,k);
            ++splits;
            return;
        }
        upper+=bill;
        lower+=bill-M*maxgap;
    }
};
extern "C" long pure(int n,const double *axis,double t,double *out){
    assert(t>0 && t<1);
    Gap g{n,axis,t};
    g.box(0,0,n);
    out[0]=g.lower;
    out[1]=g.upper;
    return g.splits;
}
