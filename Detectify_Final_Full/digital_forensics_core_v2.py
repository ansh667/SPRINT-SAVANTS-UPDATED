import cv2
import numpy as np
import librosa
import soundfile as sf
from pathlib import Path

def safe_return(value, fallback="Unknown Result"):
    try:
        if isinstance(value, dict):
            return value
        elif isinstance(value, str):
            return {"verdict": value}
        elif value is None:
            return {"verdict": fallback}
        else:
            return {"verdict": str(value)}
    except Exception as e:
        return {"verdict": f"Error converting result: {e}"}

def analyze_image_v2(image_path, out_folder):
    try:
        img = cv2.imread(image_path)
        if img is None:
            return {"verdict": "Error: Unable to load image"}
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur = cv2.Laplacian(gray, cv2.CV_64F).var()
        if blur < 100:
            verdict = "Possible Deepfake (Low detail)"
        else:
            verdict = "Likely Real Image"
        return {"verdict": verdict, "blur_score": float(blur)}
    except Exception as e:
        return {"verdict": f"Image analysis error: {e}"}

def analyze_video_v2(video_path, out_folder):
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return {"verdict": "Error: Unable to open video"}
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if frame_count == 0:
            return {"verdict": "Error: Video has no frames"}
        sample_frames = []
        for i in range(0, frame_count, max(1, frame_count // 5)):
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            if ret:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                blur = cv2.Laplacian(gray, cv2.CV_64F).var()
                sample_frames.append(blur)
        cap.release()
        if not sample_frames:
            return {"verdict": "Error: Could not read frames"}
        avg_blur = np.mean(sample_frames)
        if avg_blur < 80:
            verdict = "Possible Deepfake (Unnatural smoothness)"
        else:
            verdict = "Likely Real Video"
        return {"verdict": verdict, "avg_blur": float(avg_blur)}
    except Exception as e:
        return {"verdict": f"Video analysis error: {e}"}

def analyze_audio_v2(audio_path, out_folder):
    try:
        y, sr = librosa.load(audio_path, sr=None)
        if y is None or len(y) == 0:
            return {"verdict": "Error: Empty or invalid audio file"}
        rms = np.mean(librosa.feature.rms(y=y))
        zcr = np.mean(librosa.feature.zero_crossing_rate(y))
        if rms < 0.01 and zcr < 0.05:
            verdict = "Possible Synthetic Audio"
        else:
            verdict = "Likely Real Audio"
        return {"verdict": verdict, "rms": float(rms), "zcr": float(zcr), "duration_sec": round(len(y) / sr, 2)}
    except Exception as e:
        return {"verdict": f"Audio analysis error: {e}"}
