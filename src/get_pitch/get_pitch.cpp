/// @file

#include <iostream>
#include <fstream>
#include <string.h>
#include <errno.h>
#include <algorithm>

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
    -m, --rmaxnorm FLOAT  Llindar per a decisió sord/sonor [default: 0.47]
    -h, --help  Show this screen
    --median N           Longitud del filtro de mediana [default: 0]
    -w, --window TYPE     Tipo de ventana: rect o hamming [default: rect]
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
    std::map<std::string, docopt::value> args = docopt::docopt(USAGE,
        {argv + 1, argv + argc},	// array of arguments, without the program name
        true,    // show help if requested
        "2.0");  // version string

	std::string input_wav = args["<input-wav>"].asString();
	std::string output_txt = args["<output-txt>"].asString();
  float rmaxnorm = stof(args["--rmaxnorm"].asString());
  // Obtener el tipo de ventana seleccionado
  std::string window_type = args["--window"].asString();
  // Obtener la longitud del filtro de mediana
  int median_len = stoi(args["--median"].asString());

  // Solo permitimos desactivarlo (0) o usar 3 tramas
  if (median_len != 0 && median_len != 3) {
      cerr << "Error: --median debe ser 0 o 3.\n";
      return 1;
  }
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
  // Seleccionar la ventana según el argumento recibido
PitchAnalyzer::Window ventana;

if (window_type == "rect") {
    ventana = PitchAnalyzer::RECT;
} else if (window_type == "hamming") {
    ventana = PitchAnalyzer::HAMMING;
} else {
    cerr << "Error: tipo de ventana no valido. Usa rect o hamming.\n";
    return 1;
}

// Crear el estimador con la ventana seleccionada
PitchAnalyzer analyzer(n_len, rate, ventana, 50, 500, rmaxnorm);

  /// \TODO
  /// Preprocess the input signal in order to ease pitch estimation. For instance,
  /// central-clipping or low pass filtering may be used.
// // Preprocesado: central clipping
// float max_amplitud = 0.0f;

// // Buscar la amplitud máxima de la señal
// for (float muestra : x) {
//     if (fabs(muestra) > max_amplitud) {
//         max_amplitud = fabs(muestra);
//     }
// }

// // Umbral del 30% de la amplitud máxima
// float umbral = 0.3f * max_amplitud;

// // Aplicar central clipping
// for (float &muestra : x) {
//     if (muestra > umbral) {
//         muestra -= umbral;
//     }
//     else if (muestra < -umbral) {
//         muestra += umbral;
//     }
//     else {
//         muestra = 0.0f;
//     }
// }

  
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

  /// Filtro de mediana de 3 tramas
   if (median_len == 3) {
    vector<float> f0_filtrado = f0;
  
    for (size_t i = 1; i + 1 < f0.size(); ++i) {
          float a = f0[i - 1];
        float b = f0[i];
        float c = f0[i + 1];

        // Aplicar únicamente si las tres tramas son sonoras
        if (a > 0.0f && b > 0.0f && c > 0.0f) {
              // Mediana de tres valores
             f0_filtrado[i] = a + b + c
                         - min(a, min(b, c))
                         - max(a, max(b, c));
    }
    }
    f0 = f0_filtrado;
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
