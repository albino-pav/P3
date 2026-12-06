  /// @file

  #include <iostream>
  #include <fstream>
  #include <string.h>
  #include <errno.h>

  #include "wavfile_mono.h"
  #include "pitch_analyzer.h"

  #include "docopt.h"

  #include <algorithm>
  #include <cmath>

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
      -m, --rmaxnorm FLOAT  Llindar per a decisió sord/sonor [default: 0.48]
      -p, --pot FLOAT  Llindar de potencia [default: -21]
      -f, --median INT  Longitud del filtre de mediana [default: 3]
      -c, --cutoff FLOAT  Frequencia de tall del filtre pas baix (Hz) [default: 250]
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
    /// \DONE Añadidos los parámetros rmaxnorm, pot, median y cutoff.

      std::map<std::string, docopt::value> args = docopt::docopt(USAGE,
          {argv + 1, argv + argc},	// array of arguments, without the program name
          true,    // show help if requested
          "2.0");  // version string

    std::string input_wav = args["<input-wav>"].asString();
    std::string output_txt = args["<output-txt>"].asString();
    float rmaxnorm_threshold = stof(args["--rmaxnorm"].asString());
    float pot_threshold = stof(args["--pot"].asString());
    float cutoff = stof(args["--cutoff"].asString());
    int median_length = stoi(args["--median"].asString());

    if (median_length < 1 || median_length % 2 == 0) {
        cerr << "Median length must be positive and odd" << endl;
        return -1;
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
    PitchAnalyzer analyzer(n_len, rate, PitchAnalyzer::RECT, 50, 500, rmaxnorm_threshold, pot_threshold);

    /// \TODO
    /// Preprocess the input signal in order to ease pitch estimation. For instance,
    /// central-clipping or low pass filtering may be used.
    

    /// \DONE Filtrado paso bajo Butterworth de segundo orden.


    if (cutoff < 0.0F || cutoff >= rate / 2.0F) {
        cerr << "Invalid cutoff frequency" << endl;
        return -1;
    }

    if (cutoff > 0.0F) {

        double k = tan(3.141592653589793 * cutoff / rate);
        double norm = 1.0 / (1.0 + sqrt(2.0)*k + k*k);

        double b0 = k*k*norm;
        double b1 = 2.0*b0;
        double b2 = b0;

        double a1 = 2.0*(k*k - 1.0)*norm;
        double a2 = (1.0 - sqrt(2.0)*k + k*k)*norm;

        double x1 = 0.0;
        double x2 = 0.0;
        double y1 = 0.0;
        double y2 = 0.0;

        for (unsigned int i = 0; i < x.size(); ++i) {
            double input = x[i];

            double output = b0*input + b1*x1 + b2*x2
                            - a1*y1 - a2*y2;

            x2 = x1;
            x1 = input;

            y2 = y1;
            y1 = output;

            x[i] = output;
        }
    }


    // Iterate for each frame and save values in f0 vector
    vector<float>::iterator iX;
    vector<float> f0;
    for (iX = x.begin(); x.end() - iX > n_len; iX = iX + n_shift) {
      float f = analyzer(iX, iX + n_len);
      f0.push_back(f);
    }

    /// \TODO
    /// Postprocess the estimation in order to supress errors. For instance, a median filter
    /// or time-warping may be used.

    /// \DONE Filtrado de mediana.

    //int median_length = 3;
    int half = median_length / 2;

    vector<float> f0_filtered = f0;

    for (int i = half; i < (int)f0.size() - half; ++i) {
        vector<float> values;

        for (int j = -half; j <= half; ++j) {
            values.push_back(f0[i+j]);
        }

        sort(values.begin(), values.end());
        f0_filtered[i] = values[half];
    }

    f0 = f0_filtered;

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
