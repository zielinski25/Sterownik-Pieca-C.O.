#pragma once
// TYLKO DIAGNOSTYKA. Nie ma dostepu do serw, sprzetu, NVS ani regulatora.
#include <stdint.h>
#include <math.h>
namespace cien_trend {
static const unsigned COUNT=6;
struct Result { bool prediction=false; bool step=false; float slope=0; float pred=0; float air=0; };
struct Batch { Result result[COUNT]; };
class Observer {
 public:
  Observer(unsigned window, float horizon):window_(window),horizon_(horizon) {}
  void reset(){ n_=0;next_=0;hasTime_=false;prevValid_=false; }
  Result update(uint32_t now,float tf,float actualU,float target,float kp,float ki,float lo,float hi) {
    Result r;
    if(!isfinite(tf)||!isfinite(actualU)||!isfinite(target)||!isfinite(kp)||!isfinite(ki)||!isfinite(lo)||!isfinite(hi)||actualU<0||actualU>1.001f||lo<0||hi>1.001f||lo>hi||kp<0||ki<0){reset();return r;}
    if(hasTime_&&((uint32_t)(now-last_)<50000u||(uint32_t)(now-last_)>75000u))reset();
    last_=now;hasTime_=true;data_[next_]=tf;next_=(next_+1)%window_;if(n_<window_)++n_;
    if(n_<window_)return r;
    float mid=(window_-1)*.5f,sum=0,denom=0;
    for(unsigned i=0;i<window_;++i){float x=(float)i-mid;sum+=x*data_[(next_+i)%window_];denom+=x*x;}
    r.slope=sum*(60.f/denom);
    const float scale=clamp(actualU/.5f,0,1);
    r.pred=tf+clamp(r.slope*horizon_*scale/60.f,-2.f,2.f);r.prediction=true;
    const float e=target-r.pred;
    if(prevValid_){float du=kp*(e-prevE_)+ki*e;
      if((actualU>=hi-.0001f&&e>0)||(actualU<=lo+.0001f&&e<0))du=kp*(e-prevE_);
      r.air=clamp(actualU+du,lo,hi);r.step=true;
    }
    prevE_=e;prevValid_=true;return r;
  }
 private:
  static float clamp(float v,float lo,float hi){return v<lo?lo:(v>hi?hi:v);}
  float data_[11]={};unsigned n_=0,next_=0;uint32_t last_=0;bool hasTime_=false,prevValid_=false;
  float prevE_=0; const unsigned window_;const float horizon_;
};
class Ensemble {
 public:
  Batch update(uint32_t now,float tf,float actualU,float target,float kp,float ki,float lo,float hi){
    Batch batch;
    for(unsigned i=0;i<COUNT;++i)batch.result[i]=observers_[i].update(now,tf,actualU,target,kp,ki,lo,hi);
    return batch;
  }
 private:
  // Kolejnosc zawsze ta sama: 5m/3, 5m/5, 5m/8, 10m/3, 10m/5, 10m/8.
  Observer observers_[COUNT]={Observer(6,3),Observer(6,5),Observer(6,8),Observer(11,3),Observer(11,5),Observer(11,8)};
};
}
