#!/usr/bin/env python3
"""Generate all required plots for PAV P3."""

import json
import os
import subprocess
import wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "img")
os.makedirs(IMG_DIR, exist_ok=True)

GET_PITCH = os.path.join(ROOT, "build", "release", "src", "get_pitch", "get_pitch")
WAV_PATH = os.path.join(ROOT, "prueba.wav")
F0_PATH = os.path.join(ROOT, "prueba.f0")
F0REF_PATH = os.path.join(ROOT, "prueba.f0ref")


def read_wav_mono(path):
    with wave.open(path, "rb") as wf:
        fs = wf.getframerate()
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)
    if sampwidth == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sampwidth == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        data = np.frombuffer(raw, dtype=np.uint8).astype(np.float32) / 128.0 - 1.0
    if n_channels > 1:
        data = data.reshape(-1, n_channels)[:, 0]
    return fs, data


# 1. Grafica 1: 30 ms voiced segment + autocorrelation
def plot_pitch_segment():
    fs, data = read_wav_mono(WAV_PATH)
    data_norm = data / (np.max(np.abs(data)) + 1e-12)

    dur = 0.030  # 30 ms
    win_len = int(dur * fs)
    energy = np.convolve(data_norm ** 2, np.ones(win_len), mode="valid")
    start_idx = int(np.argmax(energy))
    seg = data_norm[start_idx:start_idx + win_len]
    start_t = start_idx / fs
    t_ms = np.linspace(0, dur * 1000.0, len(seg), endpoint=False)

    # Autocorrelation (normalized)
    r_full = np.correlate(seg, seg, mode="full")
    r = r_full[len(r_full) // 2:]
    r = r / (r[0] + 1e-12)

    # First negative crossing or min_lag (500 Hz)
    neg = np.where(r < 0)[0]
    first_neg = int(neg[0]) if len(neg) > 0 else int(fs / 500)
    min_lag = max(first_neg, int(fs / 500))
    max_lag = min(int(fs / 50), len(r))
    lag = int(np.argmax(r[min_lag:max_lag]) + min_lag)
    t0_ms = (lag / fs) * 1000.0
    f0_hz = fs / lag

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7))
    ax1.plot(t_ms, seg, color="#1f77b4", linewidth=1.2)
    ax1.set_title(f"Segment sonor de 30 ms (inici a t = {start_t:.3f} s) — prova.wav")
    ax1.set_xlabel("Temps (ms)")
    ax1.set_ylabel("Amplitud normalitzada")
    ax1.grid(True, alpha=0.4)

    n_periods = int(dur * 1000.0 / t0_ms)
    for k in range(1, n_periods + 1):
        ax1.axvline(x=k * t0_ms, color="#d62728", linestyle="--", alpha=0.75)
    ax1.plot([], [], color="#d62728", linestyle="--",
             label=f"Període de pitch T0 = {t0_ms:.2f} ms (F0 = {f0_hz:.1f} Hz)")
    ax1.legend(loc="upper right")

    lags_ms = (np.arange(len(r)) / fs) * 1000.0
    ax2.plot(lags_ms, r, color="#2ca02c", linewidth=1.3)
    ax2.plot(lags_ms[lag], r[lag], "ro", markersize=8,
             label=f"Primer màxim secundari: lag = {lag} mostres ({t0_ms:.2f} ms, {f0_hz:.1f} Hz)")
    ax2.axvline(x=t0_ms, color="#d62728", linestyle=":", alpha=0.7)
    ax2.set_title("Autocorrelació normalitzada del segment")
    ax2.set_xlabel("Retard (ms)")
    ax2.set_ylabel("r[l] / r[0]")
    ax2.grid(True, alpha=0.4)
    ax2.legend(loc="upper right")

    plt.tight_layout()
    out_path = os.path.join(IMG_DIR, "grafica_pitch.png")
    plt.savefig(out_path, dpi=180)
    plt.close(fig)
    print("Saved", out_path)


# 2 & 3. Sonoritat features + Comparativa Pitch (Wavesurfer/ref vs get_pitch)
def plot_features_and_comparison(pot_th=-50.0, r1_th=0.25, rmax_th=0.33, zcr_th=0.12):
    res = subprocess.run([GET_PITCH, "--dump-features", WAV_PATH, F0_PATH],
                         capture_output=True, text=True, check=True)
    feats = np.loadtxt(res.stdout.splitlines())
    pot = feats[:, 0]
    r1norm = feats[:, 1]
    rmaxnorm = feats[:, 2]
    zcr = feats[:, 3]

    f0 = np.loadtxt(F0_PATH)
    if len(f0) == len(pot) + 2:
        f0 = f0[1:-1]
    f0ref = np.loadtxt(F0REF_PATH)
    if len(f0ref) == len(pot) + 2:
        f0ref = f0ref[1:-1]

    n = min(len(f0), len(f0ref), len(pot))
    f0 = f0[:n]
    f0ref = f0ref[:n]
    pot = pot[:n]
    r1norm = r1norm[:n]
    rmaxnorm = rmaxnorm[:n]
    zcr = zcr[:n]
    t = np.arange(n) * 0.015

    # Sonoritat + pitch
    fig, axs = plt.subplots(5, 1, figsize=(11, 11), sharex=True)
    f0ref_plot = np.where(f0ref == 0, np.nan, f0ref)
    axs[0].plot(t, f0ref_plot, "o", color="#1f77b4", markersize=3.5, label="Referència / Wavesurfer (F0)")
    axs[0].set_ylabel("F0 (Hz)")
    axs[0].set_title("Estimació de pitch (Wavesurfer/ref) i característiques de sonoritat (desplaçament = 15 ms)")
    axs[0].legend(loc="upper right")
    axs[0].grid(True, alpha=0.4)

    axs[1].plot(t, pot, color="#2ca02c", linewidth=1.1)
    axs[1].axhline(y=pot_th, color="r", linestyle="--", alpha=0.8, label=f"Llindar ({pot_th:.1f} dB)")
    axs[1].set_ylabel("Potència (dB)")
    axs[1].legend(loc="upper right")
    axs[1].grid(True, alpha=0.4)

    axs[2].plot(t, r1norm, color="#9467bd", linewidth=1.1)
    axs[2].axhline(y=r1_th, color="r", linestyle="--", alpha=0.8, label=f"Llindar ({r1_th:.2f})")
    axs[2].set_ylabel("r1norm")
    axs[2].legend(loc="upper right")
    axs[2].grid(True, alpha=0.4)

    axs[3].plot(t, rmaxnorm, color="#17becf", linewidth=1.1)
    axs[3].axhline(y=rmax_th, color="r", linestyle="--", alpha=0.8, label=f"Llindar ({rmax_th:.2f})")
    axs[3].set_ylabel("rmaxnorm")
    axs[3].legend(loc="upper right")
    axs[3].grid(True, alpha=0.4)

    axs[4].plot(t, zcr, color="#333333", linewidth=1.1)
    axs[4].axhline(y=zcr_th, color="r", linestyle="--", alpha=0.8, label=f"Llindar ({zcr_th:.2f})")
    axs[4].set_ylabel("ZCR")
    axs[4].set_xlabel("Temps (s)")
    axs[4].legend(loc="upper right")
    axs[4].grid(True, alpha=0.4)

    plt.tight_layout()
    out_son = os.path.join(IMG_DIR, "grafica_completa_sonoritat.png")
    plt.savefig(out_son, dpi=180)
    plt.close(fig)
    print("Saved", out_son)

    # Comparativa Pitch
    fig2, ax = plt.subplots(figsize=(11, 4.8))
    f0_plot = np.where(f0 == 0, np.nan, f0)
    ax.plot(t, f0ref_plot, "s", color="#ff7f0e", markersize=5.5, alpha=0.75, label="Referència (Wavesurfer / .f0ref)")
    ax.plot(t, f0_plot, "o", color="#1f77b4", markersize=3.5, label="Estimador propi (get_pitch)")
    ax.set_title("Comparativa de l'estimador de pitch: Referència vs get_pitch (prueba.wav)")
    ax.set_xlabel("Temps (s)")
    ax.set_ylabel("F0 (Hz)")
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.4)
    plt.tight_layout()
    out_cmp = os.path.join(IMG_DIR, "grafica_comparativa_pitch.png")
    plt.savefig(out_cmp, dpi=180)
    plt.close(fig2)
    print("Saved", out_cmp)


# 4. Parameter study plot
def plot_param_study(opt_json_path):
    if not os.path.exists(opt_json_path):
        return
    with open(opt_json_path) as f:
        data = json.load(f)

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))

    # LPF study
    lpfs = [x["lpf"] for x in data["lpf_study"]]
    lpf_scores = [x["total"] for x in data["lpf_study"]]
    axes[0].plot(lpfs, lpf_scores, "o-", color="#1f77b4", linewidth=2)
    axes[0].set_title("Efecte del filtre pas baix (--lpf)")
    axes[0].set_xlabel("Longitud finestra LPF (mostres)")
    axes[0].set_ylabel("Score TOTAL (%)")
    axes[0].grid(True, alpha=0.4)

    # Median study
    meds = [x["median"] for x in data["median_study"]]
    med_scores = [x["total"] for x in data["median_study"]]
    axes[1].plot(meds, med_scores, "s-", color="#2ca02c", linewidth=2)
    axes[1].set_title("Efecte del filtre de mediana (--median)")
    axes[1].set_xlabel("Longitud filtre mediana (trames)")
    axes[1].set_ylabel("Score TOTAL (%)")
    axes[1].grid(True, alpha=0.4)

    # Clip study (Smart per-frame normalized clipping)
    opt_profe_path = os.path.join(os.path.dirname(opt_json_path), "opt_profe.json")
    if os.path.exists(opt_profe_path):
        with open(opt_profe_path) as fp:
            profe = json.load(fp)
        clips = [x["clip"] for x in profe["autocorr_smart_clip"]]
        clip_scores = [x["total"] for x in profe["autocorr_smart_clip"]]
        axes[2].set_title("Center Clipping normalitzat (Autocorr)")
    else:
        clips = [x["clip"] for x in data["clip_study"]]
        clip_scores = [x["total"] for x in data["clip_study"]]
        axes[2].set_title("Efecte del Center Clipping (--clip)")
    axes[2].plot(clips, clip_scores, "^-", color="#d62728", linewidth=2)
    axes[2].set_xlabel("Factor de clipping")
    axes[2].set_ylabel("Score TOTAL (%)")
    axes[2].grid(True, alpha=0.4)

    plt.tight_layout()
    out_study = os.path.join(IMG_DIR, "grafica_estudi_parametres.png")
    plt.savefig(out_study, dpi=180)
    plt.close(fig)
    print("Saved", out_study)


# 5. Docopt screenshot
def plot_docopt_screenshot():
    help_out = subprocess.run([GET_PITCH, "--help"], capture_output=True, text=True, check=True).stdout
    cmd_example = (
        "$ get_pitch --help\n"
        + help_out.strip()
        + "\n\n"
        + "$ get_pitch -m amdf -p -50 -1 0.25 -M 0.33 -z 0.12 --clip 0.3 --lpf 9 --median 3 prueba.wav prueba.f0\n"
        + "$ pitch_evaluate prueba.f0ref\n"
    )
    eval_out = subprocess.run(
        [os.path.join(ROOT, "build", "release", "src", "get_pitch", "pitch_evaluate"), F0REF_PATH],
        capture_output=True, text=True, check=True
    ).stdout
    full_text = (cmd_example + eval_out.strip()).replace("\t", "    ")

    lines = full_text.splitlines()
    fig_h = max(5.5, 0.21 * len(lines) + 0.6)
    fig, ax = plt.subplots(figsize=(11, fig_h))
    fig.patch.set_facecolor("#1e1e1e")
    ax.set_facecolor("#1e1e1e")
    ax.axis("off")
    ax.text(0.02, 0.98, full_text, transform=ax.transAxes,
            fontfamily="monospace", fontsize=9.5, color="#d4d4d4",
            verticalalignment="top")
    plt.tight_layout()
    out_doc = os.path.join(IMG_DIR, "Docopt.png")
    plt.savefig(out_doc, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("Saved", out_doc)


if __name__ == "__main__":
    opt_json = "/Users/falgarspegueroles/.gemini/antigravity/brain/a44994b5-85a1-4c03-a54d-173bfbfa5ab6/scratch/opt_results.json"
    plot_pitch_segment()
    plot_features_and_comparison()
    plot_param_study(opt_json)
    plot_docopt_screenshot()
