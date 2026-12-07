/// @file

#include <cstdlib>
#include <iostream>
#include <math.h>

#include "pitch_analyzer.h"

using namespace std;

namespace upc {

namespace {

bool option_enabled(const char *name) {
  const char *value = std::getenv(name);

  return value != nullptr &&
         value[0] == '1' &&
         value[1] == '\0';
}

} // namespace

void PitchAnalyzer::autocorrelation(
    const vector<float> &x,
    vector<float> &r) const {

  for (unsigned int l = 0; l < r.size(); ++l) {
    r[l] = 0.0F;

    for (unsigned int n = 0; n + l < x.size(); ++n)
      r[l] += x[n] * x[n + l];
  }

  if (!r.empty() && r[0] == 0.0F)
    r[0] = 1e-10F;
}

void PitchAnalyzer::set_window(Window win_type) {
  if (frameLen == 0)
    return;

  window.resize(frameLen);

  switch (win_type) {
  case HAMMING: {
    const double pi = acos(-1.0);

    if (frameLen == 1) {
      window[0] = 1.0F;
    } else {
      for (unsigned int n = 0; n < frameLen; ++n) {
        window[n] = 0.54 - 0.46 *
            cos(2.0 * pi * n / (frameLen - 1));
      }
    }

    break;
  }

  case RECT:
  default:
    window.assign(frameLen, 1.0F);
  }
}

void PitchAnalyzer::set_f0_range(float min_F0, float max_F0) {
  npitch_min = static_cast<unsigned int>(samplingFreq / max_F0);

  if (npitch_min < 2)
    npitch_min = 2;

  npitch_max = 1 + static_cast<unsigned int>(samplingFreq / min_F0);

  if (npitch_max > frameLen / 2)
    npitch_max = frameLen / 2;
}

bool PitchAnalyzer::unvoiced(
    float pot,
    float r1norm,
    float rmaxnorm) const {

  const float minPot = -40.0F;
  const float minR1 = 0.30F;

  return pot < minPot ||
         r1norm < minR1 ||
         rmaxnorm < minRmax;
}

float PitchAnalyzer::compute_pitch(vector<float> &x) const {
  if (x.size() != frameLen || window.size() != frameLen)
    return -1.0F;

  if (npitch_max <= npitch_min || npitch_max < 2)
    return 0.0F;

  for (unsigned int i = 0; i < x.size(); ++i)
    x[i] *= window[i];

  vector<float> r(npitch_max);
  autocorrelation(x, r);

  static const bool first_peak =
      option_enabled("PITCH_FIRST_PEAK");

  static const bool export_features =
      option_enabled("PITCH_FEATURES");

  unsigned int lag = npitch_min;
  bool candidate_found = true;

  if (first_peak) {
    // Salir del lóbulo central buscando el primer valor no positivo.
    unsigned int start = 1;

    while (start < r.size() && r[start] > 0.0F)
      ++start;

    if (start < npitch_min)
      start = npitch_min;

    candidate_found = false;

    // Primer máximo local positivo dentro del rango.
    // Se requieren vecinos a ambos lados para reconocer el pico.
    for (unsigned int l = start; l + 1 < r.size(); ++l) {
      if (r[l] > 0.0F &&
          r[l] > r[l - 1] &&
          r[l] >= r[l + 1]) {

        lag = l;
        candidate_found = true;
        break;
      }
    }
  } else {
    // Método de referencia: mayor valor del intervalo permitido.
    for (unsigned int l = npitch_min + 1; l < r.size(); ++l) {
      if (r[l] > r[lag])
        lag = l;
    }
  }

  float pot = 10.0F * log10(r[0]);
  float r1norm = r[1] / r[0];
  float rmaxnorm = candidate_found ? r[lag] / r[0] : 0.0F;

  if (export_features) {
    cout << r[0] << '\t'
         << pot << '\t'
         << r1norm << '\t'
         << rmaxnorm << '\n';
  }

  if (!candidate_found || unvoiced(pot, r1norm, rmaxnorm))
    return 0.0F;

  // Interpolación parabólica, igual para los dos métodos.
  float retardo_estimado = static_cast<float>(lag);

  if (lag > 0 && lag + 1 < r.size()) {
    const float denominador =
        r[lag - 1] - 2.0F * r[lag] + r[lag + 1];

    if (fabs(denominador) > 1e-10F) {
      float desplazamiento =
          0.5F * (r[lag - 1] - r[lag + 1]) / denominador;

      if (desplazamiento < -0.5F)
        desplazamiento = -0.5F;
      else if (desplazamiento > 0.5F)
        desplazamiento = 0.5F;

      retardo_estimado += desplazamiento;
    }
  }

  return static_cast<float>(samplingFreq) / retardo_estimado;
}

} // namespace upc