// A second reference, conditional on the signs of both calibration axes.
// Allow a fresh chord per ordered pair in every sector.
#include "../185-mechanism/price.cpp"

extern "C" long long sector(int n, int coarse, const double* tab,
                            const double* ref, const int* cut, const double* L,
                            int banned, double* result) {
    assert(n>=coarse && n%coarse==0 && banned>=-1 && banned<36);
    constexpr double prior=.86;
    Old code;
    code.setup(ref);
    Integral g{n,tab,16./(3*n)};
    std::vector<real> totals(cut[12]*36);
    int step=n/coarse;
    for(int x=0;x<n;x+=step) for(int y=0;y<n;y+=step) {
        Region r=g.region(x,y,step,prior);
        if(!r.P && !r.Q) continue;
        // Remove the actual ordered entry from both price formation and
        // the available actions, leaving other orientations admissible.
        double first=100,second=100;
        int i=-1,j=-1;
        for(int k=0;k<36;k++) if(k!=banned) {
            double v=code.line[k].eval(r.P,r.Q,r.U,r.V);
            if(v<first) {
                j=i; second=first; i=k; first=v;
            } else if(v<second) {
                j=k; second=v;
            }
        }
        assert(i>=0 && j>=0);
        Affine a=code.line[i],b=code.line[j];
        Affine z={(a.p+b.p)*.5,(a.q+b.q)*.5,(a.x+b.x)*.5,(a.y+b.y)*.5};
        code.bill+=(first+second)*.5;
        for(int k=0;k<36;k++) if(k!=banned) {
            Affine diff=z-code.fit[k];
            Active box=g.active(r,diff);
            if(max(box.L,box.R)<-.61) continue;
            int h=code.orbit[k];
            for(int t=cut[h];t<cut[h+1];t++) {
                totals[k*cut[12]+t]+=g.positive(box,diff,prior,L[2*t],L[2*t+1],1);
            }
        }
    }
    result[0]=code.bill;
    for(int k=0;k<36;k++) {
        int h=code.orbit[k];
        auto begin=totals.begin()+k*cut[12];
        result[k+1]=*std::max_element(begin+cut[h],begin+cut[h+1]);
    }
    return g.leaves;
}
