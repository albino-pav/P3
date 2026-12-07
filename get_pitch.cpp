/// @file

#include <iostream>
#include <fstream>
#include <algorithm>
#include <cmath>
#include <string.h>
#include <errno.h>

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
    -m, --rmaxnorm FLOAT   Llindar per a decisió/sord [default: 0.46]
    -h, --help  Show this screen
    --version   Show the version of the project

Arguments:
    input-wav   Wave file with the audio signal
    output-txt  Output file: ASCII file with the result of the estimation:
                    - One line per frame with the estimated f0
                    - If considered unvoiced, f0 must be set to f0 = 0
)";

int main(int argc, const char *argv[]) {
	/// \TODO 
	///  Modify the program syntax and the call to **docopt()** in order to
	///  add options and arguments to the program.
  /// \DONE
    std::map<std::string, docopt::value> args = docopt::docopt(USAGE,
        {argv + 1, argv + argc},	// array of arguments, without the program name
        true,    // show help if requested
        "2.0");  // version string

	std::string input_wav = args["<input-wav>"].asString();
	std::string output_txt = args["<output-txt>"].asString();
  float rmaxnorm_threshold = stof(args["--rmaxnorm"].asString()); //nos lo devuelve como cadena de texto

  // Read input sound file
  unsigned int rate;
  vector<float> x;
  if (readwav_mono(input_wav, rate, x) != 0) {
    cerr << "Error reading input file " << input_wav << " (" << strerror(errno) << ")\n";
    return -2;
  }

  int n_len = rate * FRAME_LEN;
  int n_shift = rate * FRAME_SHIFT;

  // Define analyzer
  PitchAnalyzer analyzer(n_len, rate, PitchAnalyzer::RECT, 50, 350, rmaxnorm_threshold);

  /// \TODO
  /// Preprocess the input signal in order to ease pitch estimation. For instance,
  /// central-clipping or low pass filtering may be used.
  
  /// \DONE
  /// Preprocés del senyal: eliminació de valor mig (DC) i center clipping suau per atenuar els formants.
  float mean = 0.0F;
  for (size_t i = 0; i < x.size(); ++i)
    mean += x[i];
  if (!x.empty()) {
    mean /= x.size();
    for (size_t i = 0; i < x.size(); ++i)
      x[i] -= mean;
  }
 
  // Normalizacion RMS a ~-31.4 dBFS para robustez a cambios de volumen.
  // El objetivo se aplica a nivel de archivo; se mantiene el criterio de energia por trama.
  // Evitamos amplificar ruido digital casi nulo y limitamos la ganancia maxima.
  if (!x.empty()) {
    double en = 0.0;
    for (float sample : x) en += double(sample) * sample;
    double rms = sqrt(en / x.size());
    const double target_rms = 0.027;
    if (rms > 0.0001) {
      double gain = std::min(20.0, target_rms / rms);
      for (float &sample : x) sample = float(sample * gain);
    }
  }

  // Iterate for each frame and save values in f0 vector
  vector<float>::iterator iX;
  vector<float> f0;
  for (iX = x.begin(); iX + n_len < x.end(); iX = iX + n_shift) {
    float f = analyzer(iX, iX + n_len);
    f0.push_back(f);
  }

  /// \TODO
  /// Postprocess the estimation in order to supress errors. For instance, a median filter
  /// or time-warping may be used.

  /// \DONE
  /// \DONE
  /// Postprocés: ompliment de micro-talls d'1 trama i correcció de salts d'octava.
  /// \DONE
/// Postprocés: eliminació de pics aïllats i correcció d'octava (sense filtre de mediana).
if (f0.size() >= 5) {
  // 1. Eliminar pics sonors aïllats d'1 trama i micro-talls d'1 trama
  vector<float> f0_clean = f0;
  for (size_t i = 1; i + 1 < f0.size(); ++i) {
    if (f0[i] > 0.0F && f0[i - 1] == 0.0F && f0[i + 1] == 0.0F) {
      f0_clean[i] = 0.0F;
    } else if (f0[i] == 0.0F && f0[i - 1] > 0.0F && f0[i + 1] > 0.0F) {
      f0_clean[i] = 0.5F * (f0[i - 1] + f0[i + 1]);
    }
  }
  f0 = f0_clean;

  // 2. Correcció de salts d'octava (2*f0 o f0/2) al mig i a les vores de segments sonors
  for (size_t i = 1; i + 1 < f0.size(); ++i) {
    if (f0[i] > 0.0F) {
      float ref = 0.0F;
      if (f0[i - 1] > 0.0F && f0[i + 1] > 0.0F)
        ref = 0.5F * (f0[i - 1] + f0[i + 1]);
      else if (f0[i - 1] > 0.0F)
        ref = f0[i - 1];
      else if (f0[i + 1] > 0.0F)
        ref = f0[i + 1];

      if (ref > 0.0F) {
        if (f0[i] > 1.75F * ref)
          f0[i] *= 0.5F;
        else if (f0[i] < 0.60F * ref)
          f0[i] *= 2.0F;
      }
    }
  }

  // L'assaig comparatiu mostra que la mediana de 3/5 trames
  // augmenta l'error fi per al nostre conjunt: es conserva la
  // correccio d'octava i l'eliminacio/ompliment de pics aillats,
  // pero no es filtra la frequencia amb una mediana.

}

  // Write f0 contour into the output file
  ofstream os(output_txt);
  if (!os.good()) {
    cerr << "Error reading output file " << output_txt << " (" << strerror(errno) << ")\n";
    return -3;
  }

  os << 0 << '\n'; //pitch at t=0
  for (iX = f0.begin(); iX != f0.end(); ++iX) 
    os << *iX << '\n';
  os << 0 << '\n';//pitch at t=Dur

  return 0;
}
