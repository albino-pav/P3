/// @file

#include <iostream>
#include <math.h>
#include "pitch_analyzer.h"

using namespace std;

/// Name space of UPC
namespace upc {

  void PitchAnalyzer::autocorrelation(
      const vector<float> &x, vector<float> &r) const {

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
    npitch_min = (unsigned int) (samplingFreq / max_F0);

    if (npitch_min < 2)
      npitch_min = 2;

    npitch_max = 1 + (unsigned int) (samplingFreq / min_F0);

    // La trama debe incluir al menos dos periodos.
    if (npitch_max > frameLen / 2)
      npitch_max = frameLen / 2;
  }

  bool PitchAnalyzer::unvoiced(
      float pot, float r1norm, float rmaxnorm) const {

    // Umbrales iniciales: ajustar con los audios de la práctica.
    const float minPot = -40.0F;
    const float minR1 = 0.30F;
    const float minRmax = 0.42F;

    // true: trama sorda. false: trama sonora.
    return pot < minPot ||
           r1norm < minR1 ||
           rmaxnorm < minRmax;
  }

  float PitchAnalyzer::compute_pitch(vector<float> &x) const {
    if (x.size() != frameLen || window.size() != frameLen)
      return -1.0F;

    // Comprobar que existe un intervalo de retardos válido.
    if (npitch_max <= npitch_min || npitch_max < 2)
      return 0.0F;

    // Aplicar la ventana a la trama.
    for (unsigned int i = 0; i < x.size(); ++i)
      x[i] *= window[i];

    vector<float> r(npitch_max);

    // Calcular la autocorrelación.
    autocorrelation(x, r);

    // Buscar el máximo a partir del retardo asociado a la F0 máxima.
    vector<float>::const_iterator iRMax = r.begin() + npitch_min;

    for (vector<float>::const_iterator iR = iRMax + 1;
         iR != r.end(); ++iR) {
      if (*iR > *iRMax)
        iRMax = iR;
    }

    unsigned int lag =
        static_cast<unsigned int>(iRMax - r.begin());

    float pot = 10.0F * log10(r[0]);

    // Cambiar a #if 1 para imprimir las características
    // y ajustar los umbrales de sordo/sonoro.
#if 0
    cout << pot << '\t'
         << r[1] / r[0] << '\t'
         << r[lag] / r[0] << endl;
#endif

    if (unvoiced(pot, r[1] / r[0], r[lag] / r[0]))
      return 0.0F;

    // Interpolación parabólica alrededor del máximo para estimar un
    // retardo fraccionario y reducir el error de cuantización del pitch.
    float retardo_estimado = static_cast<float>(lag);
    if (lag > 0 && lag + 1 < r.size()) {
      const float denominador = r[lag - 1] - 2.0F * r[lag] + r[lag + 1];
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

}
