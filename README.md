> [!NOTE]
> **Hi :)**
>
> I've been taking a photo of myself every day since 2024, but I found it very tedious to manually clip all the photos into a timelapse video, so I wrote some code to automate that back then. Since I have not really found anything better, I decided to share it here. Hope it helps!
>
> If you have any questions or feedback, feel free to open an issue or reach out.

# Face Timelapse Generator

Turn a folder of daily portrait photos into a smooth timelapse video where your
face stays perfectly centered and level. Faces are detected and aligned with
Google's [MediaPipe](https://developers.google.com/mediapipe) Face Landmarker,
so the eyes sit at a fixed position in every frame regardless of head tilt,
distance, or framing.

> **Note:** This repository contains only the code. It ships with **no photos** —
> you supply your own (see [Usage](#usage) below).

## How it works

1. **Rename by date** — reads each photo's EXIF capture timestamp and renames it
   to `YYYY-MM-DD_HH-MM-SS.jpg` so frames are processed in chronological order.
2. **Align faces** — `FaceAligner` finds the eye landmarks and rotates, scales,
   and crops each image so the eyes land on a fixed coordinate in a 1080×1920
   frame.
3. **Build the video** — compiles the aligned frames into a 20 fps MP4 with
   OpenCV. Already-processed frames are cached, so re-runs are fast.

## Project layout

```
Programm/                 ← this repository
├── main.py               orchestrator: rename → align → render
├── face_aligner.py       FaceAligner (MediaPipe eye-landmark alignment)
├── face_landmarker.task  pre-trained MediaPipe model (bundled)
├── requirements.txt
├── run.sh                convenience wrapper (venv + cleanup + run)
└── CLAUDE.md             notes for the Claude Code agent

<parent folder>/          ← your data lives here, one level up (git-ignored)
├── original_Photos/      put your raw photos here
├── centered_Photos/      aligned frames (generated)
└── final_video/          output MP4 (generated)
```

`main.py` derives all paths from its own location — the data folders are expected
in the **parent** of `Programm/`. Nothing is hardcoded, so you can place the
`Programm/` folder wherever you like.

## Setup

Requires **Python 3.12** (MediaPipe/OpenCV wheels are not yet available for 3.13+).

```bash
git clone <your-repo-url>
cd <repo>            # the cloned "Programm" folder
python3.12 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
```

## Usage

1. Create an `original_Photos/` folder in the **parent** directory of this repo
   and drop your daily photos in it (`.jpg`, `.jpeg`, or `.png`).
2. Run the pipeline:

   ```bash
   ./run.sh
   # or: source venv/bin/activate && python main.py
   ```

3. Find the result at `../final_video/timelapse_centered_v1.mp4`.

Photos without a detectable face are skipped with a warning. Re-running only
processes new photos.

## Dependencies

Declared in `requirements.txt`:

- **mediapipe** — facial-landmark detection
- **opencv-python** (`cv2`) — image transforms and video encoding
- **numpy** — alignment math
- **ExifRead** — reads capture dates from photo EXIF
- **Pillow**, **moviepy** — pulled in as transitive/optional deps

## License

[MIT](LICENSE)
