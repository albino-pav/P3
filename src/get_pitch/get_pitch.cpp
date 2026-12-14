/// @file

#include <iostream>
#include <fstream>
#include <string.h>
#include <errno.h>
#include <cmath>
#include <exception>
#include <stdexcept>
#include <string>
#include <algorithm>
#include <numeric>
#include <array>
#include "sonoritat_model.h"

#include "wavfile_mono.h"
#include "pitch_analyzer.h"

#include "docopt.h"

#define FRAME_LEN   0.030 /* 30 ms. */
#define FRAME_SHIFT 0.015 /* 15 ms. */

using namespace std;
using namespace upc;

static const char USAGE[] = R"(
get_pitch - Pitch Estimator 

Usage:
    get_pitch [options] <input-wav> <output-txt>
    get_pitch (-h | --help)
    get_pitch --version

Options:
    --preset=TYPE        base (classe) o final (millor versió) [default: final]
    --voicing=TYPE       rule o model; final fa servir model
    --direct             Autocorrelació directa
    --integer            No interpola el període
    -m, --rmaxnorm=FLOAT  Llindar del màxim normalitzat
    --power=FLOAT        Potència mínima, 10 log10(sum x²)
    --r1=FLOAT           Correlació mínima de retard 1
    --zcr=FLOAT          Fracció màxima de canvis de signe
    --window=TYPE        rect o hamming [default: rect]
    --min-f0=FLOAT       Límit inferior en Hz
    --max-f0=FLOAT       Límit superior en Hz
    --method=TYPE        acf, amdf o cepstrum [default: acf]
    --fft                Autocorrelació amb FFT (ja activa a final)
    --parabola           Interpola el pic (ja activa a final)
    --refine=MS          Afinament local normalitzat
    --refine-source=TYPE  raw o filtered [default: filtered]
    --dc                 Treu la mitjana de la gravació
    --normalize          Ajusta RMS a 0.03, guany màxim 20
    --lowpass=HZ         Filtre FIR simètric, 0 el desactiva
    --downsample=N       Factor de delmat amb filtre antialiàsing
    --clip=FLOAT         Center clipping relatiu al pic
    --median=N           Mediana senar, 1 el desactiva
    --median-tolerance=FLOAT  Conserva canvis petits de pitch, 0 els filtra tots
    --octaves            Corregeix un salt d'octava aïllat
    --gaps               Omple un buit d'un sol bloc
    --features=FILE      Desa els indicadors en un TSV
    -h, --help  Show this screen
    --version   Show the version of the project

Arguments:
    input-wav   Wave file with the audio signal
    output-txt  Output file: ASCII file with the result of the estimation:
                    - One line per frame with the estimated f0
                    - If considered unvoiced, f0 must be set to f0 = 0
)";

int main(int argc, const char *argv[]) {
    std::map<std::string, docopt::value> args = docopt::docopt(USAGE,
        {argv + 1, argv + argc},	// array of arguments, without the program name
        true,    // show help if requested
        "2.0");  // version string

	std::string input_wav = args["<input-wav>"].asString();
	std::string output_txt = args["<output-txt>"].asString();

  float threshold, power, r1, zcr, min_f0, max_f0, lowpass, clip, refine, tolerance;
  int median, downsample;
  string refine_source=args["--refine-source"].asString();
  string method=args["--method"].asString();
  string window_type=args["--window"].asString();
  string preset=args["--preset"].asString();
  bool final=preset=="final";
  map<string,float> defaults={{"--rmaxnorm",.4F},{"--power",-1000},{"--r1",-1},{"--zcr",1},
    {"--min-f0",50},{"--max-f0",500},{"--lowpass",final?MODEL_CUTOFF:0},
    {"--clip",final?MODEL_CLIP:0},{"--refine",final?10.F:0},{"--median",final?float(MODEL_MEDIAN):1}, {"--downsample",1},{"--median-tolerance",final?MODEL_TOLERANCE:0}};
  string voicing=args["--voicing"]?args["--voicing"].asString():(final?"model":"rule");
  bool use_fft=(final || args["--fft"].asBool()) && !args["--direct"].asBool();
  bool interpolate=(final || args["--parabola"].asBool()) && !args["--integer"].asBool();
  auto number = [&](const string &name, float lo, float hi) {
    if(!args[name]) return defaults.at(name);
    string value=args[name].asString(); size_t end;
    float f=stof(value,&end);
    if(end!=value.size() || !isfinite(f) || f<lo || f>hi)
      throw invalid_argument(name);
    return f;
  };
  try {
    if(preset!="base" && preset!="final") throw invalid_argument("preset");
    if(voicing!="model" && voicing!="rule") throw invalid_argument("voicing");
    threshold=number("--rmaxnorm",0,1); power=number("--power",-1000,1000);
    r1=number("--r1",-1,1); zcr=number("--zcr",0,1);
    min_f0=number("--min-f0",20,2000); max_f0=number("--max-f0",20,10000);
    lowpass=number("--lowpass",0,10000); clip=number("--clip",0,.95);
    refine=number("--refine",0,25);
    tolerance=number("--median-tolerance",0,1);
    float m=number("--median",1,15), d=number("--downsample",1,8);
    median=m; downsample=d;
    if(refine_source!="raw" && refine_source!="filtered") throw invalid_argument("refine-source");
    if(m!=median || median%2==0 || d!=downsample ||
       (method!="acf" && method!="amdf" && method!="cepstrum")) throw invalid_argument("mètode o mida");
    if(min_f0>=max_f0 || (window_type!="rect" && window_type!="hamming"))
      throw invalid_argument("rang o finestra");
  } catch (const exception &e) {
    cerr << "Paràmetres incorrectes: " << e.what() << '\n'; return 1;
  }

  // Read input sound file
  unsigned int rate;
  vector<float> x;
  if (readwav_mono(input_wav, rate, x) != 0) {
    cerr << "Error reading input file " << input_wav << " (" << strerror(errno) << ")\n";
    return -2;
  }

  if(rate<1000 || max_f0>=rate/2. || (lowpass>0 && lowpass>=rate/2.)) {
    cerr << "Rang incompatible amb la freqüència de mostreig.\n"; return 2;
  }
  for(float value:x) if(!isfinite(value)) { cerr << "Mostres no finites.\n"; return 2; }
  if(args["--dc"].asBool()) {
    double mean=accumulate(x.begin(),x.end(),0.)/max(size_t(1),x.size());
    for(float &value:x) value-=mean;
  }
  if(args["--normalize"].asBool()) {
    double energy=0; for(float value:x) energy+=double(value)*value;
    double gain=min(20.,.03/sqrt(energy/max(size_t(1),x.size())+1e-20));
    for(float &value:x) value*=gain;
  }
  vector<float> raw=x;
  float cutoff=lowpass;
  if(downsample>1) {
    if(rate%downsample || rate/downsample<1000 || max_f0>=rate/downsample/2.) {
      cerr << "Factor de delmat incompatible amb el rang.\n"; return 2;
    }
    float anti=.45F*rate/downsample; cutoff=cutoff>0?min(cutoff,anti):anti;
  }
  if(cutoff>0) {
    int half=max(4,int(rate*.002)); vector<double> h(2*half+1);
    double sum=0, fc=cutoff/rate;
    for(int k=-half; k<=half; ++k) {
      double sinc=k==0?2*fc:sin(2*M_PI*fc*k)/(M_PI*k);
      h[k+half]=sinc*(.54+.46*cos(M_PI*k/half)); sum+=h[k+half];
    }
    for(double &value:h) value/=sum;
    for(size_t i=0; i<x.size(); ++i) {
      double value=0;
      for(int k=-half; k<=half; ++k) {
        long j=max(0L,min(long(raw.size())-1,long(i)+k)); value+=raw[j]*h[k+half];
      }
      x[i]=value;
    }
  }
  if(downsample>1) {
    vector<float> a,b;
    for(size_t i=0; i<x.size(); i+=downsample) { a.push_back(x[i]); b.push_back(raw[i]); }
    x.swap(a); raw.swap(b); rate/=downsample;
  }
  int n_len=rate*FRAME_LEN, n_shift=rate*FRAME_SHIFT;
  if(n_len<4 || n_shift<1 || x.size()<=size_t(n_len)) {
    cerr << "L'àudio ha de tenir més de 30 ms.\n"; return 2;
  }
  PitchAnalyzer analyzer(n_len,rate,window_type=="rect"?PitchAnalyzer::RECT:PitchAnalyzer::HAMMING,
                         min_f0,max_f0,threshold);
  analyzer.set_voicing(power,r1,zcr);
  analyzer.set_method(method,use_fft,clip,interpolate,refine_source=="filtered"?refine:0);
  PitchAnalyzer raw_analyzer(n_len,rate,PitchAnalyzer::RECT,min_f0,max_f0,threshold);
  raw_analyzer.set_method("acf",true,0,false,0);
  double energy=0, raw_energy=0;
  for(float v:x) energy+=double(v)*v;
  for(float v:raw) raw_energy+=double(v)*v;
  float global=10*log10(energy/x.size()*n_len+1e-20);
  float raw_global=10*log10(raw_energy/raw.size()*n_len+1e-20);
  ofstream features;
  if(args["--features"]) {
    features.open(args["--features"].asString());
    if(!features) { cerr << "No es pot escriure el TSV.\n"; return 3; }
    features.precision(9);
    features << "time\tpot\tr1\trmax\tzcr\tnccf\tf0\tlag\tpotrel\trawpotrel\trawr1\trawzcr\n";
  }
  vector<float> f0, candidates;
  vector<array<double,7>> observations;
  for(size_t start=0; start+size_t(n_len)<x.size(); start+=n_shift) {
    PitchFeatures f=analyzer.analyze(vector<float>(x.begin()+start,x.begin()+start+n_len));
    if(f.f0>0 && refine>0 && refine_source=="raw") {
      vector<float> raw_frame(raw.begin()+start,raw.begin()+start+n_len);
      f.f0=rate/analyzer.refine_period(raw_frame,rate/f.f0,refine);
    }
    f0.push_back(analyzer.unvoiced(f)?0:f.f0);
    PitchFeatures raw_f=raw_analyzer.analyze(vector<float>(raw.begin()+start,raw.begin()+start+n_len));
    observations.push_back({{f.pot-global,f.r1,f.rmax,f.nccf,raw_f.pot-raw_global,raw_f.r1,raw_f.zcr}});
    candidates.push_back(f.f0);
    if(features) features << (start+n_len/2.)/rate << '\t' << f.pot << '\t' << f.r1
      << '\t' << f.rmax << '\t' << f.zcr << '\t' << f.nccf << '\t' << f.f0 << '\t' << f.lag << '\t' << f.pot-global << '\t' << raw_f.pot-raw_global << '\t' << raw_f.r1 << '\t' << raw_f.zcr << '\n';
  }

  if(voicing=="model") for(size_t i=0;i<f0.size();++i) {
    double z=MODEL_WEIGHT[0]; int k=0;
    for(int offset=-MODEL_CONTEXT;offset<=MODEL_CONTEXT;++offset) {
      long j=max(0L,min(long(observations.size())-1,long(i)+offset));
      for(double value:observations[j]) {
        double scaled=max(-8.,min(8.,(value-MODEL_MEAN[k])/MODEL_SCALE[k]));
        z+=MODEL_WEIGHT[k+1]*scaled; ++k;
      }
    }
    f0[i]=z>=0?candidates[i]:0;
  }
  f0.insert(f0.begin(),0); f0.push_back(0);
  vector<float> before=f0;
  if(args["--octaves"].asBool()) for(size_t i=1;i+1<f0.size();++i) {
    if(min(before[i-1],min(before[i],before[i+1]))<=0 || abs(before[i-1]/before[i+1]-1)>.15) continue;
    float neighbor=(before[i-1]+before[i+1])/2;
    if(abs(before[i]/2/neighbor-1)<.15) f0[i]/=2;
    else if(abs(before[i]*2/neighbor-1)<.15) f0[i]*=2;
  }
  before=f0;
  if(args["--gaps"].asBool()) for(size_t i=1;i+1<f0.size();++i)
    if(before[i]==0 && min(before[i-1],before[i+1])>0 && abs(before[i-1]/before[i+1]-1)<.15)
      f0[i]=(before[i-1]+before[i+1])/2;
  before=f0;
  if(median>1) for(size_t i=0;i<f0.size();++i) {
    vector<float> values;
    for(int k=-median/2;k<=median/2;++k) values.push_back(before[max(0L,min(long(before.size())-1,long(i)+k))]);
    nth_element(values.begin(),values.begin()+median/2,values.end()); f0[i]=values[median/2];
    if(before[i]>0 && f0[i]>0 && abs(f0[i]/before[i]-1)<=tolerance) f0[i]=before[i];
  }
  f0.front()=f0.back()=0;

  // Write f0 contour into the output file
  ofstream os(output_txt);
  if (!os.good()) {
    cerr << "Error writing output file " << output_txt << " (" << strerror(errno) << ")\n";
    return -3;
  }

  for (float f : f0)
    os << f << '\n';

  if(!os) { cerr << "Error escrivint el pitch.\n"; return 3; }
  return 0;
}
