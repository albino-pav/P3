/// @file

#ifndef PITCH_ANALYZER_H
#define PITCH_ANALYZER_H

#include <vector>
#include <algorithm>

namespace upc {
  const float MIN_F0 = 20.0F;    ///< Minimum value of pitch in Hertzs
  const float MAX_F0 = 10000.0F; ///< Maximum value of pitch in Hertzs

  ///
  /// PitchAnalyzer: class that computes the pitch (in Hz) from a signal frame.
  /// Supports autocorrelation, AMDF (hybrid with autocorrelation for voiced/unvoiced),
  /// cepstrum, Hamming/Rect windows, and per-frame normalized center clipping.
  ///
  class PitchAnalyzer {
  public:
    /// Window type
    enum Window {
      RECT,    ///< Rectangular window
      HAMMING  ///< Hamming window
    };

    void set_window(Window type); ///< pre-compute window

  private:
    std::vector<float> window; ///< precomputed window
    unsigned int frameLen,     ///< length of frame (in samples)
      samplingFreq,            ///< sampling rate (in samples per second)
      npitch_min,              ///< minimum value of pitch period, in samples
      npitch_max;              ///< maximum value of pitch period, in samples

    float pot_threshold;       ///< power threshold (dB) for voiced/unvoiced decision
    float r1norm_threshold;    ///< r[1]/r[0] threshold for voiced/unvoiced decision
    float rmaxnorm_threshold;  ///< r[lag]/r[0] threshold for voiced/unvoiced decision
    float zcr_threshold;       ///< ZCR threshold for voiced/unvoiced decision
    float clip_factor;         ///< per-frame normalized center clipping factor (0 = disabled)
    bool use_cepstrum;         ///< use cepstrum-guided lag search
    bool use_amdf;             ///< use AMDF for lag search (hybrid with autocorr for V/UV)
    bool dump_features;        ///< print per-frame features to stdout

    /// Computes correlation from lag=0 to r.size()-1
    void autocorrelation(const std::vector<float> &x, std::vector<float> &r) const;

    /// Computes Average Magnitude Difference Function (AMDF) from lag=0 to amdf.size()-1
    void compute_amdf(const std::vector<float> &x, std::vector<float> &amdf) const;

    /// Computes real cepstrum c[0..c.size()-1]
    void cepstrum(const std::vector<float> &x, std::vector<float> &c) const;

    /// Returns the pitch (in Hz) of input frame x
    float compute_pitch(std::vector<float> &x) const;

    /// Returns true if the frame is unvoiced
    bool unvoiced(float pot, float r1norm, float rmaxnorm, float zcr) const;

  public:
    PitchAnalyzer(unsigned int fLen,
                  unsigned int sFreq,
                  Window w = PitchAnalyzer::HAMMING,
                  float min_F0 = MIN_F0,
                  float max_F0 = MAX_F0,
                  float pot_th = -48.0F,
                  float r1_th = 0.25F,
                  float rmax_th = 0.33F,
                  float zcr_th = 0.15F,
                  float clip = 0.0F,
                  bool cepstrum_mode = false,
                  bool amdf_mode = false,
                  bool dump = false)
    {
      frameLen = fLen;
      samplingFreq = sFreq;
      pot_threshold = pot_th;
      r1norm_threshold = r1_th;
      rmaxnorm_threshold = rmax_th;
      zcr_threshold = zcr_th;
      clip_factor = clip;
      use_cepstrum = cepstrum_mode;
      use_amdf = amdf_mode;
      dump_features = dump;
      set_f0_range(min_F0, max_F0);
      set_window(w);
    }

    /// Operator (): computes the pitch for the given vector x
    float operator()(const std::vector<float> &_x) const {
      if (_x.size() != frameLen)
        return -1.0F;

      std::vector<float> x(_x);
      return compute_pitch(x);
    }

    /// Operator (): computes the pitch for the given "C" vector (float *)
    float operator()(const float *pt, unsigned int N) const {
      if (N != frameLen)
        return -1.0F;

      std::vector<float> x(N);
      std::copy(pt, pt + N, x.begin());
      return compute_pitch(x);
    }

    /// Operator (): computes the pitch for the given vector, expressed by begin and end iterators
    float operator()(std::vector<float>::const_iterator begin,
                     std::vector<float>::const_iterator end) const {
      if (static_cast<unsigned int>(end - begin) != frameLen)
        return -1.0F;

      std::vector<float> x(end - begin);
      std::copy(begin, end, x.begin());
      return compute_pitch(x);
    }

    /// Sets pitch range: takes min_F0 and max_F0 in Hz, sets npitch_min and npitch_max in samples
    void set_f0_range(float min_F0, float max_F0);
  };
}
#endif
