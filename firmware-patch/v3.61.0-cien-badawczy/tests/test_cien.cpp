#include "../src/CienTrend.h"
#include <cassert>
#include <cmath>
#include <limits>
int main(){
 using namespace cien_trend;
 Ensemble ensemble; Batch b;
 for(int i=0;i<5;i++){b=ensemble.update(i*60000u,50+i*.1f,.7f,52,.08f,.08f/30,.0375f,1);for(unsigned j=0;j<COUNT;j++)assert(!b.result[j].prediction);}
 b=ensemble.update(300000,50.5f,.7f,52,.08f,.08f/30,.0375f,1);
 for(int j=0;j<3;j++)assert(b.result[j].prediction&&!b.result[j].step);
 for(int i=6;i<10;i++)b=ensemble.update(i*60000u,50+i*.1f,.7f,52,.08f,.08f/30,.0375f,1);
 b=ensemble.update(600000,51,.7f,52,.08f,.08f/30,.0375f,1);
 for(unsigned j=0;j<COUNT;j++){assert(b.result[j].prediction);assert(fabs(b.result[j].slope-6)<.001);}
 assert(fabs(b.result[0].pred-51.3f)<.001);assert(fabs(b.result[1].pred-51.5f)<.001);assert(fabs(b.result[2].pred-51.8f)<.001);
 assert(!b.result[3].step);
 b=ensemble.update(660000,51.1f,.7f,52,.08f,.08f/30,.0375f,1);
 for(unsigned j=0;j<COUNT;j++)assert(b.result[j].step&&b.result[j].air>=.0375&&b.result[j].air<=1);
 b=ensemble.update(900000,51,.7f,52,.08f,.08f/30,.0375f,1);for(unsigned j=0;j<COUNT;j++)assert(!b.result[j].prediction);
 b=ensemble.update(960000,std::numeric_limits<float>::quiet_NaN(),.7f,52,.08f,.08f/30,.0375f,1);for(unsigned j=0;j<COUNT;j++)assert(!b.result[j].prediction);
 for(int i=0;i<11;i++)b=ensemble.update(1020000u+i*60000u,40.f+i,.7f,52,.08f,.08f/30,.0375f,1);
 for(unsigned j=0;j<COUNT;j++)assert(b.result[j].prediction&&fabs(b.result[j].pred-52.f)<.001);
 Ensemble overflow;for(int i=0;i<12;i++)b=overflow.update(0xffff0000u+(uint32_t)i*60000u,50,.7f,52,.08f,.08f/30,.0375f,1);
 for(unsigned j=0;j<COUNT;j++)assert(b.result[j].prediction&&b.result[j].step);
 return 0;
}
