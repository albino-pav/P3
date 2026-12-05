/// @file

#include <algorithm>
#include <errno.h>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string.h>
#include <vector>

#include "docopt.h"
#include "pitch_analyzer.h"
#include "wavfile_mono.h"

#define FRAME_LEN 0.030   /* 30 ms. */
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
    -h, --help              Show this screen
    --version              Show the version of the project
    -m, --rmaxnorm=<umbral>  Voicing threshold between 0 and 1 [default: 0.42]
    --hamming              Use a Hamming window instead of rectangular
    --dc                   Remove the mean of the input signal
    --median               Apply a median filter to consecutive voiced frames

Arguments:
    input-wav   Wave file with the audio signal
    output-txt  Output file: ASCII file with the result of the estimation:
                    - One line per frame with the estimated f0
                    - If considered unvoiced, f0 must be set to f0 = 0
)";

int main(int argc, const char *argv[]) {
  // Leer los argumentos.
  map<string, docopt::value> args = docopt::docopt(
      USAGE,
      {argv + 1, argv + argc},
      true,
      "2.0");

  string input_wav = args["<input-wav>"].asString();
  string output_txt = args["<output-txt>"].asString();

  bool use_hamming = args["--hamming"].asBool();
  bool use_dc = args["--dc"].asBool();
  bool use_median = args["--median"].asBool();

  // Leer y validar el umbral.
  float rmax_threshold;
  istringstream threshold_input(args["--rmaxnorm"].asString());

  if (!(threshold_input >> rmax_threshold) ||
      !(rmax_threshold >= 0.0F && rmax_threshold <= 1.0F)) {
    cerr << "Error: --rmaxnorm debe ser un numero entre 0 y 1\n";
    return 1;
  }

  threshold_input >> ws;

  if (!threshold_input.eof()) {
    cerr << "Error: valor invalido para --rmaxnorm\n";
    return 1;
  }

  // Leer el audio.
  unsigned int rate;
  vector<float> x;

  if (readwav_mono(input_wav, rate, x) != 0) {
    cerr << "Error reading input file " << input_wav
         << " (" << strerror(errno) << ")\n";
    return -2;
  }

  int n_len = rate * FRAME_LEN;
  int n_shift = rate * FRAME_SHIFT;

  if (x.empty() || n_len < 2 || n_shift < 1) {
    cerr << "Audio empty or invalid frame parameters\n";
    return -2;
  }

  // Configurar el analizador.
  PitchAnalyzer analyzer(
      n_len,
      rate,
      use_hamming ? PitchAnalyzer::HAMMING : PitchAnalyzer::RECT,
      50,
      500);

  analyzer.set_rmaxnorm(rmax_threshold);

  // Preprocesado opcional: eliminar la componente continua.
  if (use_dc) {
    double mean = 0.0;

    for (size_t i = 0; i < x.size(); ++i)
      mean += x[i];

    mean /= x.size();

    for (size_t i = 0; i < x.size(); ++i)
      x[i] -= static_cast<float>(mean);
  }

  // Estimar el pitch de cada trama.
  vector<float> f0;

  const size_t frame_len = static_cast<size_t>(n_len);
  const size_t frame_shift = static_cast<size_t>(n_shift);

  for (size_t pos = 0;
       pos < x.size() && x.size() - pos > frame_len;
       pos += frame_shift) {

    float f = analyzer(
        x.begin() + pos,
        x.begin() + pos + frame_len);

    f0.push_back(f);
  }

  // Postprocesado opcional: mediana de tres tramas sonoras.
  if (use_median && f0.size() >= 3) {
    vector<float> filtered = f0;

    for (size_t i = 1; i + 1 < f0.size(); ++i) {
      if (f0[i - 1] > 0.0F &&
          f0[i] > 0.0F &&
          f0[i + 1] > 0.0F) {

        float values[3] = {
            f0[i - 1],
            f0[i],
            f0[i + 1]};

        sort(values, values + 3);
        filtered[i] = values[1];
      }
    }

    f0.swap(filtered);
  }

  // Guardar el resultado.
  ofstream os(output_txt);

  if (!os.good()) {
    cerr << "Error opening output file " << output_txt
         << " (" << strerror(errno) << ")\n";
    return -3;
  }

  os << 0 << '\n';

  for (size_t i = 0; i < f0.size(); ++i)
    os << f0[i] << '\n';

  os << 0 << '\n';

  return 0;
}