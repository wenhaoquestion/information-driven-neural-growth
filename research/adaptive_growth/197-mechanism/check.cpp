#include "envelope.cpp"
extern "C" double inspect(double b,double f,int sign) {
    if(b<std::abs(f) && sign==1) return best(b,f);
    if(b<std::abs(f)) return best(b,-f);
    Choice z=pick(b,f,sign);
    return cost(z.x,b)+cost(z.y,f);
}
