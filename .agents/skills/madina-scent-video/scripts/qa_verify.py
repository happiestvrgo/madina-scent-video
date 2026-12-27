"""Mandatory QA verifier: ffprobe specs, 8-tile contact sheet, and 5-frame lip-sync mouth strip."""
import argparse
import os
import subprocess
import cv2
from PIL import Image, ImageDraw


def grab(cap, fps, t):
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
    ok, fr = cap.read()
    if not ok:
        raise RuntimeError(f"Failed to read frame at {t:.2f}s")
    return Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--out-sheet", required=True)
    ap.add_argument("--out-lipsync", default="")
    ap.add_argument("--mouth-start", type=float, default=1.05)
    args = ap.parse_args()

    print("=== FFPROBE ===")
    print(subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels",
        "-of", "default=noprint_wrappers=1", args.video,
    ]).decode().strip())

    cap = cv2.VideoCapture(args.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur = total / fps
    os.makedirs(os.path.dirname(os.path.abspath(args.out_sheet)), exist_ok=True)

    # 8 evenly spread tiles covering hook -> middle -> spray -> poll -> fade-out
    fracs = [0.03, 0.14, 0.28, 0.42, 0.56, 0.70, 0.86, 0.985]
    sheet = Image.new("RGB", (360 * 4, 640 * 2), (18, 18, 18))
    for i, fr in enumerate(fracs):
        t = min(dur - 0.1, dur * fr)
        im = grab(cap, fps, t).resize((360, 640), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([8, 8, 98, 34], fill=(0, 0, 0))
        d.text((14, 14), f"{t:.2f}s", fill=(255, 220, 90))
        sheet.paste(im, ((i % 4) * 360, (i // 4) * 640))
    sheet.save(args.out_sheet)
    print(f"SHEET_OK={args.out_sheet}")

    if args.out_lipsync:
        strip = Image.new("RGB", (260 * 5, 280), (245, 245, 245))
        for i in range(5):
            t = args.mouth_start + i * 0.13
            im = grab(cap, fps, t)
            w, h = im.size
            # Scale crop region proportionally for 1080x1920 or 720x1280
            x0, y0 = int(w * 0.08), int(h * 0.55)
            x1, y1 = int(w * 0.32), int(h * 0.70)
            crop = im.crop((x0, y0, x1, y1)).resize((260, 280), Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(crop)
            d.rectangle([4, 4, 84, 28], fill=(0, 0, 0))
            d.text((10, 8), f"{t:.2f}s", fill=(255, 220, 90))
            strip.paste(crop, (i * 260, 0))
        strip.save(args.out_lipsync)
        print(f"LIPSYNC_OK={args.out_lipsync}")
    cap.release()


if __name__ == "__main__":
    main()
