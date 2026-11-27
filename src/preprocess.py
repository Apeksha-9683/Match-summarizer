import argparse
import subprocess
import sys
from pathlib import Path


def extract_audio(video_path: str) -> Path:
    video = Path(video_path)
    output = video.parent / "audio.wav"
    cmd = [
        "ffmpeg",
        "-i",
        str(video),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(output),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{result.stderr}")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract mono 16 kHz audio from a video into audio.wav"
    )
    parser.add_argument(
        "video",
        nargs="?",
        default="match.mp4",
        help="Path to the video file (default: match.mp4)",
    )
    args = parser.parse_args()

    try:
        output = extract_audio(args.video)
    except FileNotFoundError:
        print(
            "ffmpeg not found. Activate the project venv (.venv\\Scripts) or add ffmpeg to PATH.",
            file=sys.stderr,
        )
        return 1
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 1

    print(f"Audio extracted to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
