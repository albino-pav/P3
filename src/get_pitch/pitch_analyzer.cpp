
/// @file

#include <iostream>
#include <math.h>
#include "pitch_analyzer.h"

using namespace std;

/// Name space of UPC
namespace upc {

  void PitchAnalyzer::autocorrelation(
      const vector<float> &x,
      vector<float> &r) const {

    if (x.empty() || r.empty())
      return;

    for (unsigned int l = 0; l < r.size(); ++l) {

      /// \DONE Compute the autocorrelation r[l]
      /**
      \DONE Autocorrelación calculada
      \f[
      r[l] = \frac{1}{N} \sum_{n=l}^{N-1} x[n] \cdot x[n-l]
      \f]
      1. Inicialitzem r[l] a zero
      2. Acumulem el producte de x[n] per x[n-l]
      3. Dividim resultat per N
      */

      r[l] = 0.0F;

      for (unsigned int n = l; n < x.size(); n++) {
        r[l] += x[n] * x[n - l];
      }

      r[l] /= x.size();
    }

    // To avoid log() and division by zero
    if (r[0] == 0.0F)
      r[0] = 1e-10F;
  }


  void PitchAnalyzer::set_window(Window win_type) {

    if (frameLen == 0)
      return;

    window.resize(frameLen);

    switch (win_type) {

      case HAMMING:

        /// \DONE Implement the Hamming window

        if (frameLen == 1) {
          window[0] = 1.0F;
          break;
        }

        for (unsigned int i = 0; i < frameLen; i++) {
          window[i] = 0.53836F -
                      0.46164F * cos(
                        2.0F * M_PI * i / (frameLen - 1)
                      );
        }

        break;

      case RECT:
      default:

        window.assign(frameLen, 1);
    }
  }


  void PitchAnalyzer::set_f0_range(
      float min_F0, float max_F0) {

    npitch_min = (unsigned int) samplingFreq / max_F0;

    if (npitch_min < 2)
      npitch_min = 2;

    npitch_max = 1 + (unsigned int) (
      samplingFreq / min_F0
    );

    // frameLen should include at least 2*T0

    if (npitch_max > frameLen / 2)
      npitch_max = frameLen / 2;
  }


  bool PitchAnalyzer::unvoiced(
      float pot,
      float r1norm,
      float rmaxnorm) const {

    /// \DONE Implement a rule to decide whether
    /// the sound is voiced or not.

    if (pot < llindar_pot || rmaxnorm < 0.25F)
      return true;

    // Sonoro si hay periodicidad muy clara o se supera el umbral
    if (rmaxnorm >= llindar_rmaxnorm + 0.15F)
      return false;

    if (r1norm >= llindar_r1norm && rmaxnorm >= llindar_rmaxnorm)
      return false;

    return true;
  }


  float PitchAnalyzer::compute_pitch(
      vector<float> &x) const {

    if (x.size() != frameLen)
      return -1.0F;

    // Check vector dimensions

    if (window.size() != x.size())
      return -1.0F;

    if (npitch_max < 3 ||
        npitch_min >= npitch_max)
      return 0.0F;

    // Window input frame

    for (unsigned int i = 0; i < x.size(); ++i)
      x[i] *= window[i];

    // Autocorrelation vector

    vector<float> r(npitch_max);

    // Compute correlation

    autocorrelation(x, r);

    /// \DONE Find the lag of the maximum value
    /// of the autocorrelation away from the origin.

    unsigned int k = 1;

    // Find the first negative value

    while (k < r.size() && r[k] >= 0.0F) {
      k++;
    }

    // If no negative value is found,
    // no valid pitch candidate is available.

    if (k >= r.size()) {
    cout << 10.0F * log10(r[0]) << '\t'
         << r[1] / r[0] << '\t'
         << 0.0F << endl;

    return 0.0F;
    }

    // Establish the minimum search position

    unsigned int inicio = k;

    if (inicio < npitch_min)
      inicio = npitch_min;

    // Check that the starting position is valid

    if (inicio >= r.size())
      return 0.0F;

    // Search for the maximum

    unsigned int lag = inicio;

    for (unsigned int i = inicio; i < r.size(); i++) {

      if (r[i] > r[lag]) {
        lag = i;
      }
    }

    // Check that the selected lag is valid

    if (lag == 0 || lag >= r.size())
      return 0.0F;

    if (r[lag] <= 0.0F)
      return 0.0F;

    // Compute the features

    float pot = 10.0F * log10(r[0]);

    float r1norm = r[1] / r[0];

    float rmaxnorm = r[lag] / r[0];

    // Features for Wavesurfer

#if 1
    cout << pot << '\t'
         << r1norm << '\t'
         << rmaxnorm << endl;
#endif

    // Voiced / unvoiced decision

    if (unvoiced(pot, r1norm, rmaxnorm))
      return 0.0F;

    // Compute fundamental frequency
    return (float) samplingFreq / (float) lag;
  }
}
