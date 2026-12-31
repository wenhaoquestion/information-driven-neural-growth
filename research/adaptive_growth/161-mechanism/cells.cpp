// Fold both calibration axes. Bound the bill of the full grid, its
// singleton and grouped deletions, and two attainable reference tables.
#include <cmath>
#include <array>
#include <algorithm>
#include <cassert>
using std::min;
using std::max;
using real = long double;
constexpr double eps=3.e-12;
constexpr int cols=80;
int cell(double x) {return (x>-.8)+(x>-.4)+(x>0)+(x>.4)+(x>.8);}
double z(int j) {return .4*j-1;}
double loss(int j,double x) {return z(j)*(.5*z(j)-x);}
double line(double x) {return loss(cell(x),x);}

struct Patch {
    const double *tab;
    int n;
    double r;
    real out[cols]{};
    long leaves=0;
    int nearest[16][10]{};
    // Along one side the other coordinate may use both endpoints
    // and the subset of the four interior levels specified by mask.
    void build(){
        for(int m=0;m<16;m++) for(int j=0;j<10;j++){
            double t=(j-4.5)*.2;
            for(int k=1;k<=5;k++)
                if((k==5||(m>>(k-1)&1)) && loss(k,t)<loss(nearest[m][j],t))
                    nearest[m][j]=k;
        }
    }
    int strip(double f) {return std::clamp(int((f+1)*5),0,9);}
    // Is the extra loss of removing the nearest point affine?
    bool tent(double bl,double bh,double fl,double fh,int i,int j){
        double a=bl-z(i)+.2,b=z(i)+.2-bh;
        double c=fl-z(j)+.2,d=z(j)+.2-fh;
        if(i==5)b=20;
        if(j==0)c=20;
        if(j==5)d=20;
        double l=min({a,b,c,d});
        double u=min({a+bh-bl,b+bh-bl,c+fh-fl,d+fh-fl});
        if(l>.5+eps)return true; // only the capped singleton is used
        if(u>.5-eps)return false;
        return (a+bh-bl+eps<min({b,c,d}) || b+bh-bl+eps<min({a,c,d}) ||
                c+fh-fl+eps<min({a,b,d}) || d+fh-fl+eps<min({a,b,c}));
    }
    bool side(double bl,double bh,double fl,double fh,int j){
        int v=strip(fl);
        if(v!=strip(fh))return false;
        double d=.4*(bl-.8),D=.4*(bh-.8);
        unsigned done=0;
        for(int m=0;m<16;m++){
            int k=nearest[m][v];
            if(k==j || (done>>k&1))continue;
            done |= 1u<<k;
            double a=loss(k,fl)-loss(j,fl), b=loss(k,fh)-loss(j,fh);
            if(min(D,max(a,b))>.2-eps && min(d,min(a,b))<.2+eps)return false;
            if(D+eps>=min(a,b) && d-eps<=max(a,b))return false;
        }
        return true;
    }
    void visit(int i,int j,int h){
        auto x=tab+4*i, y=tab+4*j, X=x+4*h, Y=y+4*h;
        double a=r*x[3]/(r*x[3]+(1-r)*Y[3]), A=r*X[3]/(r*X[3]+(1-r)*y[3]);
        double d=16./(3*n);
        double ul=d*i*a-eps, uh=d*(i+h)*A+eps;
        double vl=d*j*(1-A)-eps, vh=d*(j+h)*(1-a)+eps;
        double bl=ul+vl,bh=uh+vh,fl=ul-vh,fh=uh-vl;
        int I=cell(bl),J=cell(fl);
        bool round=I==cell(bh) && J==cell(fh);
        bool edge=I==5 && J!=0 && J!=5;
        bool ok=round && (edge?side(bl,bh,fl,fh,J):tent(bl,bh,fl,fh,I,J));
        if(!ok && h>1 && ((i*4<3*n && j*4<3*n) || h*256>n)){
            int k=h/2;
            visit(i,j,k);visit(i+k,j,k);visit(i,j+k,k);visit(i+k,j+k,k);
            return;
        }
        leaves++;
        double P=(X[0]-x[0])*(Y[2]-y[2]), Q=(Y[0]-y[0])*(X[2]-x[2]);
        double U=(2./3)*(X[1]-x[1])*(Y[2]-y[2]);
        double V=(2./3)*(Y[1]-y[1])*(X[2]-x[2]);
        double M=r*P+(1-r)*Q, u=r*U, v=(1-r)*V;
        if(M==0)return;
        double b=(u+v)/M,f=(u-v)/M;
        int B=cell(b),F=cell(f);
        auto charge=[&](int k,int l,int q,double fee){
            double c=.5*(z(k)*z(k)+z(l)*z(l))+fee;
            out[q]+=P*c-(z(k)+z(l))*U;
            out[q+1]+=Q*c-(z(k)-z(l))*V;
        };
        charge(B,F,0,0);
        // Upper bounds on all reference policies are conditional lines.
        for(int sign=0;sign<2;sign++){
            int k=B,l=F;
            if(B==5 && F!=0 && F!=5){
                l=nearest[sign?8:1][strip(f)];
                if(loss(l,f)-loss(F,f)>.4*(b-.8)){k=4;l=F;}
            }
            charge(k,l,2+4*sign,0);
            if(loss(k,b)+loss(l,f)-line(b)-line(f)>.2){
                charge(B,F,4+4*sign,.2);
                out[10+sign]+=M;
            }else charge(k,l,4+4*sign,0);
        }
        if(!round){
            // Each univariate full-grid cost is concave, so use a chord.
            auto gap=[](double t,double l,double h){
                return max(0.,line(t)-(line(l)*(h-t)+line(h)*(t-l))/(h-l));
            };
            out[12]+=M*(gap(b,bl,bh)+gap(f,fl,fh));
            // A rounding boundary within a side need not erase its
            // penalty. Use the center full action as a baseline below.
            if(bl<.8 || fl<-.8 || fh>.8)return;
            edge=true;
            J=F;
        }
        if(!edge){
            // Charge one signed point per orbit using a single deletion.
            int L=max(J,5-J), t=(J<3?3:0)+(I-3)*(I-2)/2+(L-3);
            if(I==5)t=6+(J<3);
            assert(t>=0 && t<8);
            double low=min({.5,bl-z(I)+.2,I==5?20:z(I)+.2-bh,
                            J==0?20:fl-z(J)+.2,J==5?20:z(J)+.2-fh});
            if(ok)low=min({.5,b-z(I)+.2,I==5?20:z(I)+.2-b,
                           J==0?20:f-z(J)+.2,J==5?20:z(J)+.2-f});
            out[13+t]+=M*.4*max(0.,low)/(I==L?2:4);
            return;
        }
        for(int m=0;m<16;m++){
            auto gap=[&](double B0,double F0){
                int k=nearest[m][strip(F0)];
                return min(.4*(B0-.8),loss(k,F0)-loss(J,F0));
            };
            double g=ok?gap(b,f):min(gap(bl,fl),gap(bl,fh));
            out[21+m]+=M*.25*max(0.,g);
            out[37+m]+=M*.25*std::clamp(g,0.,.2);
        }
    }
};
extern "C" long values(int n,const double *tab,double r,double *out){
    Patch p{tab,n,r};
    p.build();
    p.visit(0,0,n);
    for(int j=0;j<cols;j++)out[j]=p.out[j];
    return p.leaves;
}

// Old-label bins, including a final tail bin. The orbit of an ordered
// code is generated by joint negation and swapping coordinates.
constexpr int count=12;
constexpr int width=4*count;
void scan(int n,const double *tab,double prior,double w,double W,
          const double *policy,double *out){
    double a[count],b[count],c[count],d[count];
    for(int k=0;k<count;k++){
        double z0=policy[4*k], z1=policy[4*k+1];
        a[k]=z0*z0+z1*z1+policy[4*k+2];
        b[k]=z0*z0+z1*z1+policy[4*k+3];
        c[k]=-2*(z0+z1);
        d[k]=-2*(z0-z1);
    }
    real sum[width]{};
    for(int i=0;i<n;i++)for(int j=0;j<n;j++){
        const double *x=tab+3*i, *y=tab+3*j;
        double p=prior*w*x[0]*y[2], q=(1-prior)*W*y[0]*x[2];
        double u=prior*w*x[1]*y[2], v=(1-prior)*W*y[1]*x[2];
        int best=0;
        double L=1e4;
        for(int k=0;k<count;k++){
            double t=a[k]*p+b[k]*q+c[k]*u+d[k]*v;
            if(t<L){best=k;L=t;}
        }
        sum[4*best]+=p;
        sum[4*best+1]+=q;
        sum[4*best+2]+=u;
        sum[4*best+3]+=v;
    }
    for(int k=0;k<width;k++)out[k]+=sum[k];
}
extern "C" void assign(int n,const double *tab,double prior,int ask,
                       const double *policy,double *out){
    if(ask){
        scan(n,tab,prior,.72,.28,policy,out);
        scan(n,tab,prior,.28,.72,policy,out);
    }else scan(n,tab,prior,1,1,policy,out);
}

// Grant all old evidence to the new encoder for the lower comparison.
// Support intervals of the old posterior and their exact means suffice.
extern "C" double reveal(int n,const double *tab,double r,int k,
                         const double *priors,const double *costs){
    auto F=[&](double t){
        int j=std::clamp(int(std::upper_bound(priors,priors+k,t)-priors),1,k-1);
        return costs[j-1]+(costs[j]-costs[j-1])*(t-priors[j-1])/(priors[j]-priors[j-1]);
    };
    real sum=0;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++){
        const double *x=tab+4*i, *y=tab+4*j, *X=x+4, *Y=y+4;
        double a=max(0.,r*x[3]/(r*x[3]+(1-r)*Y[3])-eps);
        double A=min(1.,r*X[3]/(r*X[3]+(1-r)*y[3])+eps);
        double p=r*(X[0]-x[0])*(Y[2]-y[2]);
        double q=(1-r)*(Y[0]-y[0])*(X[2]-x[2]);
        if(p+q==0)continue;
        double t=std::clamp(p/(p+q),a,A);
        sum+=(p+q)*((t-a)*F(A)+(A-t)*F(a))/(A-a);
    }
    return sum;
}

// Box lower bounds for the improvement over a table with one
// uncovered edge or one absent corner, uniformly over a prior interval.
extern "C" void holes(int n,const double *tab,double r,double s,double *out){
    real g[4]{};
    for(int i=0;i<n;i++)for(int j=0;j<n;j++){
        const double *x=tab+4*i, *y=tab+4*j, *X=x+4, *Y=y+4;
        double a=r*x[3]/(r*x[3]+(1-r)*Y[3]), A=s*X[3]/(s*X[3]+(1-s)*y[3]);
        double d=16./(3*n);
        double ul=d*i*a-eps,uh=d*(i+1)*A+eps;
        double vl=d*j*(1-A)-eps,vh=d*(j+1)*(1-a)+eps;
        double bl=ul+vl,fl=ul-vh,fh=uh-vl;
        if(bl<1.3)continue;
        // One of four orientations. A corner has two matching orientations.
        double P=(X[0]-x[0])*(Y[2]-y[2]), Q=(Y[0]-y[0])*(X[2]-x[2]);
        double M=.25*min(r*P+(1-r)*Q,s*P+(1-s)*Q);
        for(int t=0;t<2;t++){
            double l=t?-fh:fl,h=t?-fl:fh;
            g[t]+=M*max(0.,.4*(min(bl,l)-1.3));
            // Only +.6 is available between the endpoints. Compare
            // with a feasible fresh -.2 on the smaller coordinate.
            if(l>=-.4 && h<0)
                g[t+2]+=M*max(0.,min({.4*(bl-.8),.48+.8*l,.16-.8*h})-.2);
        }
    }
    for(int i=0;i<4;i++)out[i]=g[i];
}

// A separate integral of purchase probability and savings for T+.
// Restrict to the only open purchase region established by the fit test.
struct Region {
    int n;
    const double *tab;
    double r;
    real mass_lo=0,mass_hi=0,gain_lo=0,gain_hi=0;
    void visit(int i,int j,int h){
        auto x=tab+4*i, y=tab+4*j, X=x+4*h, Y=y+4*h;
        double a=r*x[3]/(r*x[3]+(1-r)*Y[3]), A=r*X[3]/(r*X[3]+(1-r)*y[3]);
        double d=16./(3*n);
        double ul=d*i*a-eps,uh=d*(i+h)*A+eps;
        double vl=d*j*(1-A)-eps,vh=d*(j+h)*(1-a)+eps;
        double l[]={.4*(ul+vl-1.3),.8*(ul-vh+.35),.8*(-.05-uh+vl)};
        double u[]={.4*(uh+vh-1.3),.8*(uh-vl+.35),.8*(-.05-ul+vh)};
        double hi=*std::min_element(u,u+3);
        if(hi<=0)return;
        double lo=*std::min_element(l,l+3);
        int k=int(std::min_element(u,u+3)-u);
        bool stable=lo>0 && hi<min(l[(k+1)%3],l[(k+2)%3]);
        if(h>1 && !stable){
            int w=h/2;
            visit(i,j,w);visit(i+w,j,w);visit(i,j+w,w);visit(i+w,j+w,w);
            return;
        }
        double p=r*(X[0]-x[0])*(Y[2]-y[2]),q=(1-r)*(Y[0]-y[0])*(X[2]-x[2]);
        double M=p+q;
        if(M==0)return;
        mass_hi+=M;
        if(lo>0)mass_lo+=M;
        if(stable){
            double U=(2./3)*r*(X[1]-x[1])*(Y[2]-y[2]);
            double V=(2./3)*(1-r)*(Y[1]-y[1])*(X[2]-x[2]);
            hi=lo=min({.4*(U+V-1.3*M),.8*(U-V+.35*M),.8*(-.05*M-U+V)})/M;
        }
        gain_lo+=M*max(0.,lo);
        gain_hi+=M*hi;
    }
};
extern "C" void purchase(int n,const double *tab,double r,double *out){
    Region region{n,tab,r};
    region.visit(0,0,n);
    out[0]=region.mass_lo;
    out[1]=region.mass_hi;
    out[2]=region.gain_lo;
    out[3]=region.gain_hi;
}
