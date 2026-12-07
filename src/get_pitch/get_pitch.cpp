/// @file

#include <iostream>
#include <fstream>
#include <string.h>
#include <errno.h>
#include <algorithm>
#include <vector>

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
    -p, --pot FLOAT       Llindar de potencia en dB [default: -50.0]
    -1, --r1norm FLOAT    Llindar d'autocorrelacio r[1]/r[0] [default: 0.25]
    -M, --rmaxnorm FLOAT  Llindar d'autocorrelacio r[lag]/r[0] [default: 0.33]
    -z, --zcr FLOAT       Llindar maxim de taxa de creuaments per zero [default: 0.12]
    -w, --window STR      Tipus de finestra (hamming, rect) [default: hamming]
    -m, --method STR      Metode d'estimacio de lag (amdf, autocorr, cepstrum) [default: amdf]
    --clip FLOAT          Factor de center clipping normalitzat per trama [default: 0.3]
    --lpf INT             Longitud del filtre pas baix previ (0 = desactivat) [default: 9]
    --median INT          Longitud del filtre de mediana no recursiu (0 = desactivat) [default: 3]
    --dump-features       Imprimeix pot, r1norm, rmaxnorm i zcr per trama a stdout
    -h, --help            Mostra aquesta pantalla d'ajuda
    --version             Mostra la versio del projecte

Arguments:
    input-wav   Wave file with the audio signal
    output-txt  Output file: ASCII file with the result of the estimation:
                    - One line per frame with the estimated f0
                    - If considered unvoiced, f0 must be set to f0 = 0
)";

int main(int argc, const char *argv[]) {
  std::map<std::string, docopt::value> args = docopt::docopt(
      USAGE,
      {argv + 1, argv + argc},
      true,
      "2.0");

  std::string input_wav = args["<input-wav>"].asString();
  std::string output_txt = args["<output-txt>"].asString();

  float pot_th = stof(args["--pot"].asString());
  float r1_th = stof(args["--r1norm"].asString());
  float rmax_th = stof(args["--rmaxnorm"].asString());
  float zcr_th = stof(args["--zcr"].asString());
  std::string win_str = args["--window"].asString();
  float clip = stof(args["--clip"].asString());
  int lpf_len = stoi(args["--lpf"].asString());
  int median_len = stoi(args["--median"].asString());
  std::string method_str = args["--method"].asString();
  bool use_cepstrum = (method_str == "cepstrum");
  bool use_amdf = (method_str == "amdf");
  bool dump_features = args["--dump-features"].asBool();

  PitchAnalyzer::Window win_type = PitchAnalyzer::HAMMING;
  if (win_str == "rect" || win_str == "RECT") {
    win_type = PitchAnalyzer::RECT;
  }

  // Read input sound file
  unsigned int rate;
  vector<float> x;
  if (readwav_mono(input_wav, rate, x) != 0) {
    cerr << "Error reading input file " << input_wav << " (" << strerror(errno) << ")\n";
    return -2;
  }

  // Preprocessing: moving-average low-pass filter
  if (lpf_len > 1 && x.size() > static_cast<size_t>(lpf_len)) {
    vector<float> x_filtered = x;
    for (size_t i = lpf_len - 1; i < x.size(); ++i) {
      float sum = 0.0F;
      for (int j = 0; j < lpf_len; ++j) {
        sum += x[i - j];
      }
      x_filtered[i] = sum / static_cast<float>(lpf_len);
    }
    x = x_filtered;
  }

  int n_len = static_cast<int>(rate * FRAME_LEN);
  int n_shift = static_cast<int>(rate * FRAME_SHIFT);

  // Define analyzer
  PitchAnalyzer analyzer(n_len, rate, win_type, 50, 500,
                         pot_th, r1_th, rmax_th, zcr_th, clip,
                         use_cepstrum, use_amdf, dump_features);

  // Iterate for each frame and save values in f0 vector
  vector<float>::iterator iX;
  vector<float> f0;
  for (iX = x.begin(); iX + n_len < x.end(); iX = iX + n_shift) {
    float f = analyzer(iX, iX + n_len);
    f0.push_back(f);
  }

  // Postprocessing: median filter
  if (median_len >= 3 && (median_len % 2 == 1) && f0.size() >= static_cast<size_t>(median_len)) {
    int half = median_len / 2;
    vector<float> f0_filtered = f0;
    for (size_t i = half; i + half < f0.size(); ++i) {
      vector<float> win_vals(f0.begin() + i - half, f0.begin() + i + half + 1);
      sort(win_vals.begin(), win_vals.end());
      f0_filtered[i] = win_vals[half];
    }
    f0 = f0_filtered;
  }

  // Write f0 contour into the output file
  ofstream os(output_txt);
  if (!os.good()) {
    cerr << "Error writing output file " << output_txt << " (" << strerror(errno) << ")\n";
    return -3;
  }

  os << 0 << '\n'; // pitch at t=0
  for (iX = f0.begin(); iX != f0.end(); ++iX)
    os << *iX << '\n';
  os << 0 << '\n'; // pitch at t=Dur

  return 0;
}
