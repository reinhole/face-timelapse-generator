# Face Timelapse Generator — Claude Code guide

Daily-portrait timelapse maker: aligns faces with MediaPipe and compiles a
centered timelapse video.

## Layout
- This repository is the `Programm/` code folder. **Data lives in the parent
  directory** (one level up): `original_Photos/`, `centered_Photos/`,
  `final_video/`. Those folders are git-ignored and not part of the repo.
- `main.py` — orchestrator: renames photos by EXIF date → `FaceAligner` →
  `cv2.VideoWriter` (20 fps) → optional music mux (`--music`).
- `face_aligner.py` — `FaceAligner`: MediaPipe `face_landmarker.task`, aligns on
  eye landmarks 468/473 to a 1080×1920 frame.
- `audio_mixer.py` — mixes an audio track into the silently-rendered video via
  moviepy (only imported when `--music` is passed, since the import is slow).
  Three modes: `loop` (loop track to video length, fade out), `trim` (cut
  track to video length, fade out), `match-length` (pick the render fps so
  video duration matches the track instead of touching the audio).

## Running
- Prefer `./run.sh`, or `./venv/bin/python main.py`. Use the venv Python, not a
  bare system `python`.
- `main.py` skips any image already in `centered_Photos/`, so re-runs are cheap.
- `BASE_DIR` is derived from `__file__` (the parent of this folder). Do not
  reintroduce hardcoded absolute paths.

## Environment
- The venv must be **Python 3.12** (`python3.12 -m venv venv`); newer Python has
  no compatible mediapipe/opencv wheels yet.
- Dependencies are in `requirements.txt`. Update it if you add an import.

## Notes
- On non-HFS drives (exFAT, network shares) macOS creates `._*` "AppleDouble"
  files. They can break `matplotlib` (a mediapipe dependency) on import and look
  like stray photos to the renamer. `main.py` already skips `._*`; if imports
  fail oddly, run `find . .. -name '._*' -delete`.
