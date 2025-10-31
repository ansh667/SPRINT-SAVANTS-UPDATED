import json, os, sys
from pathlib import Path
from tkinter import Tk, filedialog
from digital_forensics_core_v2 import analyze_image_v2, analyze_video_v2, analyze_audio_v2

APP_DIR = Path(__file__).parent.resolve()

def select_file():
    root = Tk(); root.withdraw()
    file_path = filedialog.askopenfilename(
        title="Select file for analysis",
        filetypes=[("All files","*.*"),
                   ("Images","*.jpg;*.jpeg;*.png;*.bmp"),
                   ("Videos","*.mp4;*.avi;*.mov;*.mkv"),
                   ("Audio","*.wav;*.mp3;*.flac;*.aac;*.m4a;*.ogg")]
    )
    root.destroy()
    return file_path or ""

def safe_analyze(func, path):
    try:
        result = func(path, str(APP_DIR))
        if isinstance(result, dict):
            return result
        elif isinstance(result, str):
            return {"verdict": result}
        elif result is None:
            return {"verdict": "No result returned from core function"}
        else:
            return {"verdict": str(result)}
    except Exception as e:
        return {"verdict": f"Error: {e}"}

def analyze_file(path):
    ext = os.path.splitext(path.lower())[1].replace('.', '')
    print(f"\n📁 File selected: {os.path.basename(path)}")
    print(f"📂 Type detected: {ext}\n")

    if not ext:
        print("❌ Could not detect file type.")
        return

    if ext in ["mp4", "avi", "mov", "mkv"]:
        result = safe_analyze(analyze_video_v2, path)
    elif ext in ["jpg", "jpeg", "png", "bmp", "gif"]:
        result = safe_analyze(analyze_image_v2, path)
    elif ext in ["wav", "mp3", "flac", "m4a", "aac", "ogg"]:
        result = safe_analyze(analyze_audio_v2, path)
    else:
        result = {"verdict": "Unsupported file type"}

    print("\n========== ANALYSIS RESULT ==========")
    print(json.dumps(result, indent=2, ensure_ascii=False))

    result_path = APP_DIR / "result_data.json"
    try:
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n✅ Result saved to {result_path}")
    except Exception as e:
        print(f"\n❌ Failed to save result: {e}")

def main():
    print("======================================")
    print("     DETECTIFY - DIGITAL FORENSICS     ")
    print("======================================\n")
    path = select_file()
    if not path:
        print("❌ No file selected. Exiting...")
        sys.exit(0)
    analyze_file(path)

if __name__ == "__main__":
    main()
