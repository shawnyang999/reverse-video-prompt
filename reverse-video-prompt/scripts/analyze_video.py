#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_video.py — 反推提示词步骤2：探测参数 + 均匀抽帧 + Whisper 转录。

用法:
    analyze_video.py <video_path> <out_dir> [num_frames=16]

依赖 OpenCV 与 openai-whisper；ffmpeg 需在 PATH（否则转录会 WinError 2）。
输出 <out_dir>/analysis.json 与 <out_dir>/frames/*.png，并打印 META/SEGMENTS 供上层读取。
"""
import cv2, json, sys, os
from pathlib import Path

video_path = sys.argv[1]
out_dir = Path(sys.argv[2])
num_frames = int(sys.argv[3]) if len(sys.argv) > 3 else 16
frames_dir = out_dir / "frames"
frames_dir.mkdir(parents=True, exist_ok=True)

cap = cv2.VideoCapture(video_path)
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
fc = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
duration = (fc / fps) if fps > 0 else 0.0


def ratio_label(w, h):
    if not w or not h:
        return "unknown"
    r = w / h
    cands = {"9:16": 9 / 16, "16:9": 16 / 9, "1:1": 1.0, "4:3": 4 / 3, "3:4": 3 / 4}
    return min(cands, key=lambda k: abs(cands[k] - r))


frames = []
for i in range(num_frames):
    ts = (i + 0.5) / num_frames * duration if duration > 0 else 0.0
    cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
    ok, frame = cap.read()
    if ok:
        dest = frames_dir / f"frame_{i:02d}_{ts:.2f}s.png"
        cv2.imwrite(str(dest), frame)
        frames.append({"path": str(dest), "ts": round(ts, 2)})
cap.release()

transcript = {"text": "", "language": "unknown", "segments": [], "error": None}
if not os.environ.get("SKIP_TRANSCRIBE"):
    try:
        import whisper
        model = whisper.load_model(os.environ.get("WHISPER_MODEL", "base"))
        result = model.transcribe(video_path)
        transcript["text"] = result.get("text", "").strip()
        transcript["language"] = result.get("language", "unknown")
        transcript["segments"] = [
            {"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip()}
            for s in result.get("segments", [])
        ]
    except Exception as e:
        transcript["error"] = str(e)

summary = {
    "video_path": video_path,
    "width": w, "height": h, "ratio": ratio_label(w, h),
    "fps": round(fps, 3), "frame_count": fc, "duration": round(duration, 2),
    "frames": frames,
    "transcript": transcript,
}
(out_dir / "analysis.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print("META=" + json.dumps({k: summary[k] for k in ("width", "height", "ratio", "fps", "duration")}, ensure_ascii=False))
print("TRANSCRIPT_ERROR=" + str(transcript["error"]))
print("TRANSCRIPT_TEXT=" + transcript["text"][:500])
print("SEGMENTS=" + json.dumps(transcript["segments"], ensure_ascii=False))
