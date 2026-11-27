import argparse

import librosa
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import find_peaks


def excitement_curve(wav_path: str) -> np.ndarray:
    y, sr = librosa.load(wav_path, mono=True)
    window_size = int(round(sr * 1))
    num_windows = len(y) // window_size
    rms = np.zeros(num_windows)
    for i in range(num_windows):
        window = y[i * window_size : (i + 1) * window_size]
        rms[i] = np.sqrt(np.mean(window**2))
    return (rms - np.median(rms)) / (np.std(rms) + 1e-8)


def excitement_peaks(z: np.ndarray, thr: float = 2.0, min_gap_s: int = 20) -> list:
    peaks, _ = find_peaks(z, height=thr, distance=min_gap_s)
    return [float(p) for p in peaks]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute excitement peaks from audio RMS energy"
    )
    parser.add_argument(
        "wav",
        nargs="?",
        default="audio.wav",
        help="Path to the wav file (default: audio.wav)",
    )
    parser.add_argument(
        "--thr",
        type=float,
        default=1.5,
        help="Peak excitement threshold (default: 1.5)",
    )
    parser.add_argument(
        "--gap",
        type=int,
        default=10,
        help="Minimum gap between peaks in seconds (default: 10)",
    )
    args = parser.parse_args()

    z = excitement_curve(args.wav)
    peaks = excitement_peaks(z, thr=args.thr, min_gap_s=args.gap)

    print(peaks)
    print(f"Number of peaks: {len(peaks)}")

    plt.figure()
    plt.plot(z)
    for peak in peaks:
        plt.axvline(x=float(peak), color="red")
    plt.savefig("excitement.png")
    plt.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
