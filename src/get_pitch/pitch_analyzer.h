/// @file
#ifndef PITCH_ANALYZER_H
#define PITCH_ANALYZER_H
#include <vector>
#include <string>

namespace upc {
const float MIN_F0 = 20.0F;
const float MAX_F0 = 10000.0F;

struct PitchFeatures {
  float pot = -100, r1 = 0, rmax = 0, zcr = 0, nccf = 0, f0 = 0;
  unsigned int lag = 0;
};

class PitchAnalyzer {
public:
  enum Window { RECT, HAMMING };
  PitchAnalyzer(unsigned int length, unsigned int rate, Window type = RECT,
                float min_f0 = MIN_F0, float max_f0 = MAX_F0, float threshold = .4F);
  void set_window(Window type);
  void set_f0_range(float min_f0, float max_f0);
  void set_voicing(float power, float r1, float zcr);
  void set_method(const std::string &name, bool use_fft, float clip, bool interpolate, float refine_ms);

  PitchFeatures analyze(const std::vector<float> &input) const;
  bool unvoiced(const PitchFeatures &f) const;
  float refine_period(const std::vector<float> &input, float period, float ms) const;
  float operator()(const std::vector<float> &input) const;
  float operator()(const float *input, unsigned int n) const;
  float operator()(std::vector<float>::const_iterator begin, std::vector<float>::const_iterator end) const;
private:
  void autocorrelation(const std::vector<float> &x, std::vector<float> &r) const;
  std::vector<float> window;
  std::string method = "acf";
  bool fft = false, parabola = false;
  float clipping = 0, refinement = 0;

  unsigned int frameLen, samplingFreq, npitch_min, npitch_max;
  float rmaxnorm_threshold_, power_threshold = -1000, r1_threshold = -1, zcr_threshold = 1;
};
}
#endif
