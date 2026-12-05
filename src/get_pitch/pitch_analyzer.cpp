/// @file

#include <cstdlib>
#include <iostream>
#include <math.h>

#include "pitch_analyzer.h"

using namespace std;

namespace upc {

void PitchAnalyzer::autocorrelation(
    const vector<float> &x,
    vector<float> &r) const {

  for (unsigned int l = 0; l < r.size(); ++l) {
    r[l] = 0.0F;

    for (unsigned int n = 0; n + l < x.size(); ++n) {
      r[l] += x[n] * x[n + l];
    }
  }

  // Evitar log(0) y divisiones entre cero.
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

  // La trama debe incluir al menos dos periodos.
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

  // Aplicar la ventana.
  for (unsigned int i = 0; i < x.size(); ++i)
    x[i] *= window[i];

  vector<float> r(npitch_max);
  autocorrelation(x, r);

  // Buscar el máximo dentro del intervalo de retardos permitido.
  vector<float>::const_iterator iRMax = r.begin() + npitch_min;

  for (vector<float>::const_iterator iR = iRMax + 1;
       iR != r.end(); ++iR) {
    if (*iR > *iRMax)
      iRMax = iR;
  }

  unsigned int lag =
      static_cast<unsigned int>(iRMax - r.begin());

  float pot = 10.0F * log10(r[0]);
  float r1norm = r[1] / r[0];
  float rmaxnorm = r[lag] / r[0];

  // Exportación opcional, una fila por trama analizada.
  // Columnas: r[0], potencia en dB, r1norm, rmaxnorm.
  // Activar ejecutando el programa con PITCH_FEATURES=1.
  static const bool export_features = []() {
    const char *value = std::getenv("PITCH_FEATURES");
    return value != nullptr &&
           value[0] == '1' &&
           value[1] == '\0';
  }();

  if (export_features) {
    cout << r[0] << '\t'
         << pot << '\t'
         << r1norm << '\t'
         << rmaxnorm << '\n';
  }

  if (unvoiced(pot, r1norm, rmaxnorm))
    return 0.0F;

  // Interpolación parabólica para obtener un retardo fraccionario.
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