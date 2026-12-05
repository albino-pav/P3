/// @file

#ifndef PITCH_ANALYZER_H
#define PITCH_ANALYZER_H

#include <algorithm>
#include <vector>

namespace upc {

const float MIN_F0 = 20.0F;
const float MAX_F0 = 10000.0F;

class PitchAnalyzer {
public:
  enum Window {
    RECT,
    HAMMING
  };

  PitchAnalyzer(
      unsigned int fLen,
      unsigned int sFreq,
      Window w = PitchAnalyzer::HAMMING,
      float min_F0 = MIN_F0,
      float max_F0 = MAX_F0) {

    frameLen = fLen;
    samplingFreq = sFreq;
    minRmax = 0.42F;

    set_f0_range(min_F0, max_F0);
    set_window(w);
  }

  void set_window(Window type);

  void set_f0_range(float min_F0, float max_F0);

  void set_rmaxnorm(float threshold) {
    minRmax = threshold;
  }

  float operator()(const std::vector<float> &input) const {
    if (input.size() != frameLen)
      return -1.0F;

    std::vector<float> x(input);
    return compute_pitch(x);
  }

  float operator()(const float *pt, unsigned int N) const {
    if (N != frameLen)
      return -1.0F;

    std::vector<float> x(N);
    std::copy(pt, pt + N, x.begin());

    return compute_pitch(x);
  }

  float operator()(
      std::vector<float>::const_iterator begin,
      std::vector<float>::const_iterator end) const {

    if (end - begin != frameLen)
      return -1.0F;

    std::vector<float> x(begin, end);
    return compute_pitch(x);
  }

private:
  std::vector<float> window;

  unsigned int frameLen;
  unsigned int samplingFreq;
  unsigned int npitch_min;
  unsigned int npitch_max;

  float minRmax;

  void autocorrelation(
      const std::vector<float> &x,
      std::vector<float> &r) const;

  float compute_pitch(std::vector<float> &x) const;

  bool unvoiced(
      float pot,
      float r1norm,
      float rmaxnorm) const;
};

} // namespace upc

#endif