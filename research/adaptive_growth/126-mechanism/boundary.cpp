// Same geometry as refine.cpp. Reuse the exact rectangle moments.
#include "refine.cpp"

namespace {
struct Upper : Integral {
    // Upper bound on the mixed positive-sign integral of (a + b*d - c*s)+.
    void charge(Tile z) {
        if (z.h<0 || z.q<0 || z.p>k*k+pad) return;
        double high=a+max(b*z.l,b*z.h)-c*max(0.,z.p)+pad;
        if (high<0) return;
        if (z.p>0 && z.h>=z.l && z.l>0 && z.q<k*k-pad
                && a+min(b*z.l,b*z.h)-c*z.q>pad) {
            ++count;
            auto [p,d,s]=mass(z);
            out[0]+=a*p+b*d-c*s;
        } else if (z.t==1) {
            ++count;
            out[0]+=high*mass(z).p;
        } else {
            int i=z.i,j=z.j,h=z.t/2;
            charge(box(i,j,h)); charge(box(i+h,j,h));
            charge(box(i,j+h,h)); charge(box(i+h,j+h,h));
        }
    }
};
}

extern "C" int wedge(int n, double r,const double *x,const double *e,const double *w,
                     const double *z,double *out,double a,double b,double c) {
    Upper obj{{r,x,e,w,z,out,a,b,c,0}};
    obj.charge(obj.box(0,0,n));
    return obj.count;
}
