/// @file

#include <iostream>
#include <cmath>
#include "pitch_analyzer.h"
#include "ffft/FFTReal.h"

using namespace std;

/// Name space of UPC
namespace upc {

  void PitchAnalyzer::autocorrelation(const vector<float> &x, vector<float> &r) const {
    const unsigned int N = x.size();
    for (unsigned int l = 0; l < r.size(); ++l) {
      r[l] = 0.0F;
      for (unsigned int n = 0; n < N - l; ++n) {
        r[l] += x[n] * x[n + l];
      }
      r[l] /= static_cast<float>(N);
    }

    if (r[0] == 0.0F) // to avoid log() and divide by zero
      r[0] = 1e-10F;
  }

  void PitchAnalyzer::compute_amdf(const vector<float> &x, vector<float> &amdf) const {
    const unsigned int N = x.size();
    for (unsigned int l = 0; l < amdf.size(); ++l) {
      float sum = 0.0F;
      unsigned int count = N - l;
      for (unsigned int n = 0; n < count; ++n) {
        sum += fabsf(x[n] - x[n + l]);
      }
      amdf[l] = (count > 0) ? (sum / static_cast<float>(count)) : 0.0F;
    }
  }

  void PitchAnalyzer::cepstrum(const vector<float> &x, vector<float> &c) const {
    unsigned int N = 1024;
    while (N < x.size() * 2)
      N <<= 1;

    ffft::FFTReal<float> fft(N);

    // Pre-emphasis and zero-padding
    vector<float> buf(N, 0.0F);
    buf[0] = x[0];
    for (unsigned int i = 1; i < x.size(); ++i) {
      buf[i] = x[i] - 0.97F * x[i - 1];
    }

    // FFT
    vector<float> spec(N, 0.0F);
    fft.do_fft(spec.data(), buf.data());

    // Log-magnitude spectrum (packed format of FFTReal)
    vector<float> logmag(N / 2 + 1, 0.0F);
    for (unsigned int k = 0; k <= N / 2; ++k) {
      float re = spec[k];
      float im = (k == 0 || k == N / 2) ? 0.0F : spec[N / 2 + k];
      logmag[k] = logf(sqrtf(re * re + im * im) + 1e-10F);
    }

    // Real part = logmag, imag = 0
    fill(spec.begin(), spec.end(), 0.0F);
    copy(logmag.begin(), logmag.end(), spec.begin());

    // IFFT -> real cepstrum
    fft.do_ifft(spec.data(), buf.data());
    fft.rescale(buf.data());

    for (unsigned int i = 0; i < c.size(); ++i) {
      c[i] = buf[i];
    }
  }

  void PitchAnalyzer::set_window(Window win_type) {
    if (frameLen == 0)
      return;

    window.resize(frameLen);

    switch (win_type) {
    case HAMMING:
      if (frameLen == 1) {
        window[0] = 1.0F;
      } else {
        for (unsigned int n = 0; n < frameLen; ++n) {
          window[n] = 0.54F - 0.46F * cosf(2.0F * static_cast<float>(M_PI) * n / (frameLen - 1));
        }
      }
      break;
    case RECT:
    default:
      window.assign(frameLen, 1.0F);
    }
  }

  void PitchAnalyzer::set_f0_range(float min_F0, float max_F0) {
    npitch_min = static_cast<unsigned int>(samplingFreq / max_F0);
    if (npitch_min < 2)
      npitch_min = 2; // samplingFreq/2

    npitch_max = 1 + static_cast<unsigned int>(samplingFreq / min_F0);

    // frameLen should include at least 2*T0
    if (npitch_max > frameLen / 2)
      npitch_max = frameLen / 2;
  }

  bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm, float zcr) const {
    if (pot < pot_threshold)
      return true;
    if (r1norm < r1norm_threshold || rmaxnorm < rmaxnorm_threshold)
      return true;
    if (zcr > zcr_threshold)
      return true;
    return false;
  }

  float PitchAnalyzer::compute_pitch(vector<float> &x) const {
    if (x.size() != frameLen)
      return -1.0F;

    // 1. Compute ZCR on raw unwindowed frame
    unsigned int zero_crossings = 0;
    for (unsigned int i = 1; i < x.size(); ++i) {
      if ((x[i] >= 0.0F && x[i - 1] < 0.0F) || (x[i] < 0.0F && x[i - 1] >= 0.0F))
        zero_crossings++;
    }
    float zcr = static_cast<float>(zero_crossings) / static_cast<float>(x.size() - 1);

    // 2. Window original frame and compute autocorrelation for voiced/unvoiced features
    vector<float> x_win(x.size());
    for (unsigned int i = 0; i < x.size(); ++i)
      x_win[i] = x[i] * window[i];

    vector<float> r(npitch_max);
    autocorrelation(x_win, r);

    // 3. Optional per-frame normalized center clipping ONLY for lag estimation
    //    (preserves original frame power & voiced/unvoiced energy)
    vector<float> x_lag = x;
    if (clip_factor > 0.0F) {
      float max_abs = 0.0F;
      for (unsigned int i = 0; i < x_lag.size(); ++i) {
        float a = fabsf(x_lag[i]);
        if (a > max_abs)
          max_abs = a;
      }
      if (max_abs > 0.0F) {
        float cl = clip_factor; // normalized to [0, 1] relative to frame max
        for (unsigned int i = 0; i < x_lag.size(); ++i) {
          float xn = x_lag[i] / max_abs;
          if (xn > cl)
            x_lag[i] = xn - cl;
          else if (xn < -cl)
            x_lag[i] = xn + cl;
          else
            x_lag[i] = 0.0F;
        }
      }
    }

    unsigned int lag = npitch_min;
    if (use_amdf) {
      // Hybrid AMDF + Autocorrelation:
      // Use AMDF minimum to find pitch period candidate, and autocorrelation for V/UV
      vector<float> amdf(npitch_max);
      compute_amdf(x_lag, amdf);
      vector<float>::const_iterator iMin = min_element(amdf.begin() + npitch_min, amdf.begin() + npitch_max);
      lag = static_cast<unsigned int>(iMin - amdf.begin());
    } else if (use_cepstrum) {
      vector<float> c(npitch_max);
      cepstrum(x_win, c);
      vector<float>::const_iterator iCMax = max_element(c.begin() + npitch_min, c.begin() + npitch_max);
      lag = static_cast<unsigned int>(iCMax - c.begin());
    } else {
      // Standard autocorrelation lag search (on clipped signal if clip_factor > 0)
      vector<float> r_lag = r;
      if (clip_factor > 0.0F) {
        for (unsigned int i = 0; i < x_lag.size(); ++i)
          x_lag[i] *= window[i];
        autocorrelation(x_lag, r_lag);
      }
      unsigned int start_lag = npitch_min;
      for (unsigned int i = 1; i < npitch_max; ++i) {
        if (r_lag[i] < 0.0F) {
          if (i > start_lag)
            start_lag = i;
          break;
        }
      }
      if (start_lag >= npitch_max)
        start_lag = npitch_min;

      vector<float>::const_iterator iRMax = max_element(r_lag.begin() + start_lag, r_lag.begin() + npitch_max);
      lag = static_cast<unsigned int>(iRMax - r_lag.begin());
    }

    float pot = 10.0F * log10f(r[0]);
    float r1norm = r[1] / r[0];
    float rmaxnorm = r[lag] / r[0];

    if (use_cepstrum || use_amdf) {
      // Local autocorrelation peak around the AMDF/cepstrum lag for robust V/UV decision
      float best_r = r[lag];
      int search_range = 2;
      for (int k = -search_range; k <= search_range; ++k) {
        int cur = static_cast<int>(lag) + k;
        if (cur >= static_cast<int>(npitch_min) && cur < static_cast<int>(npitch_max)) {
          if (r[cur] > best_r)
            best_r = r[cur];
        }
      }
      rmaxnorm = best_r / r[0];
    }

    if (dump_features) {
      cout << pot << '\t' << r1norm << '\t' << rmaxnorm << '\t' << zcr << '\n';
    }

    if (unvoiced(pot, r1norm, rmaxnorm, zcr))
      return 0.0F;
    else
      return static_cast<float>(samplingFreq) / static_cast<float>(lag);
  }
}
