/// @file
#include "pitch_analyzer.h"
#include <algorithm>
#include <cmath>
#include <ffft/FFTReal.h>
using namespace std;
namespace upc {
PitchAnalyzer::PitchAnalyzer(unsigned int length, unsigned int rate, Window type,
                             float min_f0, float max_f0, float threshold)
  : frameLen(length), samplingFreq(rate), rmaxnorm_threshold_(threshold) {
  set_f0_range(min_f0, max_f0);
  set_window(type);
}
void PitchAnalyzer::set_window(Window type) {
  window.assign(frameLen, 1);
  if (type == HAMMING && frameLen > 1)
    for (unsigned int i=0; i<frameLen; ++i)
      window[i] = .54F - .46F*cosf(2*3.14159265358979323846F*i/(frameLen-1));
}
void PitchAnalyzer::set_f0_range(float min_f0, float max_f0) {
  npitch_min = max(2U, (unsigned int)(samplingFreq/max_f0));
  npitch_max = min(frameLen/2, 1+(unsigned int)(samplingFreq/min_f0));
}
void PitchAnalyzer::set_voicing(float power, float r1, float zcr) {
  power_threshold=power; r1_threshold=r1; zcr_threshold=zcr;
}
void PitchAnalyzer::set_method(const string &name, bool use_fft, float clip, bool interpolate, float refine_ms) {
  method=name; fft=use_fft; clipping=clip; parabola=interpolate; refinement=refine_ms;
}
void PitchAnalyzer::autocorrelation(const vector<float> &x, vector<float> &r) const {
  if(fft) {
    unsigned int n=1; while(n<2*x.size()) n*=2;
    ffft::FFTReal<float> transform(n);
    vector<float> time(n,0), freq(n,0);
    copy(x.begin(),x.end(),time.begin());
    transform.do_fft(freq.data(),time.data());
    freq[0]*=freq[0]; freq[n/2]*=freq[n/2];
    for(unsigned int k=1; k<n/2; ++k) {
      freq[k]=freq[k]*freq[k]+freq[n/2+k]*freq[n/2+k]; freq[n/2+k]=0;
    }
    transform.do_ifft(freq.data(),time.data()); transform.rescale(time.data());
    copy(time.begin(),time.begin()+r.size(),r.begin());
  } else {
    for (unsigned int lag=0; lag<r.size(); ++lag) {
      r[lag]=0;
      for (unsigned int n=0; n<x.size()-lag; ++n) r[lag] += x[n]*x[n+lag];
    }
  }
  r[0]=max(r[0],1e-10F);
}
PitchFeatures PitchAnalyzer::analyze(const vector<float> &input) const {
  PitchFeatures f;
  if (input.size()!=frameLen || npitch_max<=npitch_min || frameLen<3) return f;
  for (unsigned int i=1; i<frameLen; ++i)
    if ((input[i]<0)!=(input[i-1]<0)) f.zcr += 1;
  f.zcr /= frameLen-1;
  vector<float> x(input), r(npitch_max);
  for (unsigned int i=0; i<frameLen; ++i) x[i] *= window[i];
  autocorrelation(x,r);
  vector<float> signal(x), score(r);
  if(clipping>0) {
    float peak=0; for(float value:signal) peak=max(peak,abs(value));
    float cut=clipping*peak;
    for(float &value:signal) value=value>cut?value-cut:(value<-cut?value+cut:0);
    autocorrelation(signal,score);
  }
  if(method=="amdf") {
    for(unsigned int lag=npitch_min; lag<score.size(); ++lag) {
      double difference=0;
      for(unsigned int i=0; i+lag<signal.size(); ++i) difference+=abs(signal[i]-signal[i+lag]);
      score[lag]=-difference/(signal.size()-lag);
    }
  } else if(method=="cepstrum") {
    unsigned int n=1; while(n<2*signal.size()) n*=2;
    ffft::FFTReal<float> transform(n);
    vector<float> time(n,0), freq(n,0);
    copy(signal.begin(),signal.end(),time.begin());
    transform.do_fft(freq.data(),time.data());
    freq[0]=log(max(abs(freq[0]),1e-10F)); freq[n/2]=log(max(abs(freq[n/2]),1e-10F));
    for(unsigned int k=1; k<n/2; ++k) {
      freq[k]=.5F*log(freq[k]*freq[k]+freq[n/2+k]*freq[n/2+k]+1e-20F); freq[n/2+k]=0;
    }
    transform.do_ifft(freq.data(),time.data()); transform.rescale(time.data());
    copy(time.begin(),time.begin()+score.size(),score.begin());
  }
  f.lag = max_element(score.begin()+npitch_min,score.end())-score.begin();
  f.pot=10*log10(r[0]); f.r1=r[1]/r[0]; f.rmax=r[f.lag]/r[0];
  double aa=0,bb=0,ab=0;
  for (unsigned int i=0; i+f.lag<frameLen; ++i) {
    aa+=double(x[i])*x[i]; bb+=double(x[i+f.lag])*x[i+f.lag]; ab+=double(x[i])*x[i+f.lag];
  }
  f.nccf=ab/sqrt(aa*bb+1e-30);
  float period=f.lag;
  if(parabola && f.lag>npitch_min && f.lag+1<score.size()) {
    float den=score[f.lag-1]-2*score[f.lag]+score[f.lag+1];
    if(abs(den)>1e-20) period+=max(-.5F,min(.5F,.5F*(score[f.lag-1]-score[f.lag+1])/den));
  }
  if(refinement>0) period=refine_period(input,period,refinement);
  f.f0=r[0]<=1e-10F?0:float(samplingFreq)/period;
  return f;
}
float PitchAnalyzer::refine_period(const vector<float> &input, float period, float ms) const {
    // Refem la cerca prop del període amb correlació normalitzada.
    unsigned int lo=max(npitch_min,(unsigned int)(period*.95F));
    unsigned int hi=min(npitch_max-1,(unsigned int)ceil(period*1.05F));
    unsigned int length=min(frameLen-hi,(unsigned int)(samplingFreq*ms/1000));
    unsigned int start=(frameLen-hi-length)/2;
    vector<float> local(hi-lo+1);
    for(unsigned int lag=lo; lag<=hi; ++lag) {
      double a=0,b=0,c=0;
      for(unsigned int j=start; j<start+length; ++j) {
        a+=double(input[j])*input[j]; b+=double(input[j+lag])*input[j+lag]; c+=double(input[j])*input[j+lag];
      }
      local[lag-lo]=c/sqrt(a*b+1e-30);
    }
    unsigned int k=max_element(local.begin(),local.end())-local.begin(); period=lo+k;
    if(k>0 && k+1<local.size()) {
      float den=local[k-1]-2*local[k]+local[k+1];
      if(abs(den)>1e-20) period+=max(-.5F,min(.5F,.5F*(local[k-1]-local[k+1])/den));
    }
  return period;
}
bool PitchAnalyzer::unvoiced(const PitchFeatures &f) const {
  return f.lag==0 || f.pot<power_threshold || f.r1<r1_threshold ||
         f.rmax<=rmaxnorm_threshold_ || f.zcr>zcr_threshold;
}
float PitchAnalyzer::operator()(const std::vector<float> &x) const {
  if (x.size()!=frameLen) return -1;
  PitchFeatures f=analyze(x);
  return unvoiced(f)?0:f.f0;
}
float PitchAnalyzer::operator()(const float *x,unsigned int n) const {
  if(n!=frameLen) return -1;
  return operator()(vector<float>(x,x+n));
}
float PitchAnalyzer::operator()(std::vector<float>::const_iterator a,std::vector<float>::const_iterator b) const {
  if(b-a!=frameLen) return -1;
  return operator()(vector<float>(a,b));
}
}
