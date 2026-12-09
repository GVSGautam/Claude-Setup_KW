---
name: instagram-reel-extraction
description: "Use for Instagram links. Download, transcribe, OCR reels."
---

# Instagram reels/posts -> captions + speech + on-screen text

## When to Use
The user pastes Instagram reel or post links and wants their content transcribed, summarised or compiled (travel tips, food spots, how-tos). Not for private DMs: those need the user's own logged-in session.

No Instagram skill ships with Hermes; web_extract gives only captions (often 429 or login wall). Working pipeline needs NO login for reels. Tooling lives in `~/.hermes/cache/ig-tools` (venv with yt-dlp, faster-whisper, certifi, pyobjc-framework-Vision/Quartz, gallery-dl; ffmpeg from brew). Rebuild the venv if missing.

## Steps
1. Per reel: `SSL_CERT_FILE=$(venv/bin/python -c 'import certifi;print(certifi.where())') venv/bin/yt-dlp --write-info-json -o out/CODE.%(ext)s URL` -> mp4 + info.json (`description` = full caption, `uploader`).
2. Transcribe: decode audio with ffmpeg to 16k mono f32le, pass the numpy array to `WhisperModel('small', compute_type='int8').transcribe(arr, vad_filter=True)`. Auto language detect works (Hindi/Malay/Korean appear).
3. On-screen text: `ffmpeg -vf fps=1/1.2` frames, then macOS Vision `VNRecognizeTextRequest` (level 0) per frame; dedupe lines by normalised key. This is where place names/prices live - many reels are music-only.
4. Run long loops with terminal(background=true, notify_on_complete=true), resumable (skip if out/CODE.json exists). ~45 links ~15 min on Apple Silicon CPU.

5. Compile: read the digest in slices with Python (read_file truncates long lines and can return only a pointer for large files). Deliver ONE file. For shareable output use a self-contained HTML (inline CSS/JS, no external requests, no creators' screenshots), a Google Maps search link per place (`https://www.google.com/maps/search/?api=1&query=<name+Singapore>`), a search box, and a 'what's missing' section. Generator pattern: `~/.hermes/cache/ig-tools/build_guide.py`. Flag unverified items instead of smoothing them over.

## Pitfalls
- python.org Python: yt-dlp fails CERTIFICATE_VERIFY_FAILED -> pip install certifi and export SSL_CERT_FILE.
- faster-whisper path decoding crashes (PyAV `metadata_errors` TypeError) -> feed numpy audio, not a path.
- `/p/` image carousels: yt-dlp says 'no video'; gallery-dl needs login (401). Logged-out `/p/CODE/embed/captioned/` returns ONLY slide 1 (several resolutions of one image, pick the widest) plus a caption cut mid-sentence. Remaining slides need a logged-in session.
- Age-restricted posts return nothing logged-out.
- Local logged-in browser can fail if ~/.hermes/browser-profile/chrome is locked (delete SingletonLock only if no Chromium runs).
- @url expansion caps at 16 per message; the rest are not fetched.
- Whisper garbles proper nouns (e.g. 'Orphilly' for Awfully Chocolate); trust OCR/caption for names. read_file truncates very long lines - slice in Python.
