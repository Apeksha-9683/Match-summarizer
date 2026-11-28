# Cricket Match Video Summarizer

Automatically finds key moments (sixes, fours, wickets, fifties) in a cricket
highlights video and writes a short text summary, using neural networks and
signal processing.

**Input:** a cricket match video (`match.mp4`, about 8 minutes)
**Output:** `events.json` (key moments) and `summary.txt` (written summary)

## How it works

The program combines two clues, then trusts moments where they agree (late fusion):

1. **Crowd noise:** librosa measures loudness per second, and unusually loud moments are marked as peaks.
2. **Commentary:** Whisper (a speech-to-text neural network) transcribes the commentary, and regex rules look for words like "six", "wicket", "boundary", "fifty". A guard list ignores false phrases such as "four down" and "mid-wicket".
3. **Fusion:** a keyword event with a crowd peak within -5 to +20 seconds is marked **confirmed** (confidence 1.0). A keyword event without a peak is **commentator only** (confidence 0.5).
4. **Summary:** a template turns the event list into text using only the facts in `events.json`, so it cannot make things up.

## Project structure

```
match-summarizer/
  src/
    preprocess.py     extracts mono 16 kHz audio from the video
    text_branch.py    Whisper transcription and keyword events
    audio_branch.py   crowd excitement curve and peaks
    fusion.py         combines audio and text into events.json
    summarize.py      writes summary.txt
    evaluate.py       precision, recall, F1 against gold.csv
  gold.csv            hand-checked correct events (answer key)
  requirements.txt
```

## Setup

1. Install Python 3.10 or 3.11 and ffmpeg.
2. Create and activate a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
4. Put your video in the project folder as `match.mp4`. The video is not included in this repo (copyright). Use official footage for study only.

## How to run

Run these in order from the project folder:

```
python src/preprocess.py match.mp4
python src/text_branch.py audio.wav
python src/text_branch.py --events
python src/fusion.py
python src/summarize.py
python src/evaluate.py
```

Results are saved as `transcript.json`, `keyword_events.json`, `events.json`, `summary.txt`, and `excitement.png`.

The Whisper transcript is cached. If `transcript.json` exists, it is reused instead of running Whisper again.

## Results

Evaluated on one 8-minute highlights clip. A predicted event is correct if its label matches a gold event within 10 seconds.

| Version | Precision | Recall | F1 |
|---|---|---|---|
| Confirmed only (audio + text) | 1.00 | 1.00 | 1.00 |
| Commentator only (text) | 0.00 | 0.00 | 0.00 |
| All events | 0.46 | 1.00 | 0.63 |

gold.csv has 6 events. It was seeded from the system's confirmed events and then hand-checked, so the confirmed-only scores are optimistic. The commentator-only events were not verified against the video, so a score of 0 means unverified, not proven wrong.

## Limitations

- Tested on one short highlights clip, so the numbers are only indicative.
- `gold.csv` was checked by hand and is small. [Add: "partly unverified" if you did not check every row.]
- Keyword rules can misread phrases. Example: "four down in the power play" refers to wickets, not a boundary. This was fixed with a guard rule.
- Commentary is loose ("that's got to go" instead of "six"), so some events are missed.
- Highlights packages are cut from many moments, so the scoreboard clock jumps.
- No scoreboard OCR or vision model yet.

## Future work

- Scoreboard OCR to confirm wickets and boundaries from the score.
- Fine-tuned CNN + LSTM to detect replays and adverts.
- Neural summary (Flan-T5 or an LLM) with a number-check against the event list.
- Streamlit web page for uploading a video and viewing results.

## Tools used

Python, openai-whisper, librosa, scipy, matplotlib, ffmpeg, regex.

## Note on footage

Match footage is copyrighted and is not included in this repository. It was used only for academic study.