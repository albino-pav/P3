
/// @file

#include <iostream>
#include <fstream>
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
    -p, --pot FLOAT       Llindar de potencia [default: -60]
    -1, --r1norm FLOAT    Llindar de correlacio de 1 [default: 0.7]
    -M, --rmaxnorm FLOAT  Llindar de correlacio al max secundari [default: 0.4]

    -h, --help            Show this screen
    --version             Show the version of the project

Arguments:
    input-wav   Wave file with the audio signal
    output-txt  Output file: ASCII file with the result of the estimation:
                    - One line per frame with the estimated f0
                    - If considered unvoiced, f0 must be set to f0 = 0
)";

int main(int argc, const char *argv[]) {

  /// \DONE
  /// Modify the program syntax and the call to docopt()
  /// in order to add options and arguments to the program.

  std::map<std::string, docopt::value> args =
      docopt::docopt(
          USAGE,
          {argv + 1, argv + argc},
          true,
          "2.0"
      );

  std::string input_wav =
      args["<input-wav>"].asString();

  std::string output_txt =
      args["<output-txt>"].asString();

  float llindar_pot =
      stof(args["--pot"].asString());

  float llindar_r1norm =
      stof(args["--r1norm"].asString());

  float llindar_rmaxnorm =
      stof(args["--rmaxnorm"].asString());

  // Read input sound file

  unsigned int rate;
  vector<float> x;

  if (readwav_mono(input_wav, rate, x) != 0) {
    cerr << "Error reading input file "
         << input_wav << " ("
         << strerror(errno) << ")\n";

    return -2;
  }

  int n_len = rate * FRAME_LEN;
  int n_shift = rate * FRAME_SHIFT;

  // Check signal and frame dimensions

  if (n_len <= 0 || n_shift <= 0 ||
      x.size() < static_cast<size_t>(n_len)) {

    cerr << "Invalid signal or frame dimensions\n";

    return -2;
  }

  // Define analyzer

  PitchAnalyzer analyzer(
      n_len,
      rate,
      PitchAnalyzer::RECT,
      50,
      500,
      llindar_pot,
      llindar_r1norm,
      llindar_rmaxnorm
  );

  /// \DONE
  /// Preprocess the input signal in order
  /// to ease pitch estimation.

  // ==========================================
  // 1. Low-pass filter
  // ==========================================

  for (unsigned int i = 1; i < x.size(); ++i) {

    x[i] = 0.5f * x[i] +
           0.5f * x[i - 1];
  }

  // ==========================================
  // 2. Center clipping with offset
  // ==========================================

  /// \DONE Center clipping amb un
  /// llindar fix de 0.006.

  const float cl_threshold = 0.006f;

  for (unsigned int i = 0; i < x.size(); ++i) {

    if (x[i] > cl_threshold) {

      x[i] -= cl_threshold;

    } else if (x[i] < -cl_threshold) {

      x[i] += cl_threshold;

    } else {

      x[i] = 0.0f;
    }
  }

  // ==========================================
  // 3. Pitch estimation
  // ==========================================

  vector<float> f0;

  for (size_t i = 0;
       i + static_cast<size_t>(n_len) < x.size();
       i += n_shift) {

    float f = analyzer(
        x.begin() + i,
        x.begin() + i + n_len
    );

    f0.push_back(f);
  }

  // ==========================================
  // 4. Median filter
  // ==========================================

  /// \DONE
  /// Postprocess the estimation in order
  /// to suppress errors using a median filter
  /// of three samples.

  if (f0.size() > 2) {

    vector<float> f0_f = f0;

    for (unsigned int i = 1;
         i < f0.size() - 1;
         ++i) {

      float a = f0[i - 1];
      float b = f0[i];
      float c = f0[i + 1];

      if ((a <= b && b <= c) ||
          (c <= b && b <= a)) {

        f0_f[i] = b;

      } else if ((b <= a && a <= c) ||
                 (c <= a && a <= b)) {

        f0_f[i] = a;

      } else {

        f0_f[i] = c;
      }
    }

    f0 = f0_f;
  }

  // ==========================================
  // 5. Write f0 contour into output file
  // ==========================================

  ofstream os(output_txt);

  if (!os.good()) {

    cerr << "Error writing output file "
         << output_txt << " ("
         << strerror(errno) << ")\n";

    return -3;
  }

  // Pitch at t = 0

  os << 0 << '\n';

  // Write estimated pitch values

  for (size_t i = 0; i < f0.size(); ++i) {

    os << f0[i] << '\n';
  }

  // Pitch at t = Duration

  os << 0 << '\n';

  os.close();

  return 0;
}
