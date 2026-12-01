#!/bin/bash
# One-time install of the editing toolchain (CPU only). ~3-5 min.
set -e
pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install -q demucs faster-whisper librosa soundfile scipy "opencv-python-headless<5" "rembg[cpu]" \
    cairosvg gdown audioop-lts "av>=14" pillow numpy
# Real-ESRGAN weights (optional AI upscale, see esr.py)
mkdir -p "$(dirname "$0")/../.models"
[ -f "$(dirname "$0")/../.models/realesr-general-x4v3.pth" ] || curl -sL -o "$(dirname "$0")/../.models/realesr-general-x4v3.pth" \
    https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth
python3 -W ignore -c "import demucs, faster_whisper, rembg, cv2, librosa; assert hasattr(cv2,'CascadeClassifier'); print('toolchain ok')"
