"""Reusable perfume bottle cutout tool (pure/light studio background -> clean transparent RGBA PNG + 3-bg check)."""
import argparse
import os
import cv2
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--check", required=True)
    ap.add_argument("--target-height", type=int, default=850)
    ap.add_argument("--max-y", type=int, default=0, help="Crop above soft floor reflection (0 = auto)")
    ap.add_argument("--bg-dist", type=float, default=22.0)
    args = ap.parse_args()

    rgb = cv2.cvtColor(cv2.imread(args.input), cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]
    crop_h = args.max_y if 0 < args.max_y < h else h
    crop = rgb[:crop_h, :].copy()

    # Estimate uniform background color from image borders (works for white OR light gray studio backgrounds)
    border = np.vstack([crop[0, :], crop[:, 0], crop[:, -1]])
    bg_col = np.median(border, axis=0).astype(np.float32)
    dist = np.sqrt(((crop.astype(np.float32) - bg_col) ** 2).sum(axis=2))
    is_bg = (dist < args.bg_dist).astype(np.uint8)

    ff = np.zeros((crop_h + 2, w + 2), np.uint8)
    for sx in range(0, w, 4):
        for sy in (0, crop_h - 1):
            if is_bg[sy, sx]:
                cv2.floodFill(is_bg.copy(), ff, (sx, sy), 2)
    for sy in range(0, crop_h, 4):
        for sx in (0, w - 1):
            if is_bg[sy, sx]:
                cv2.floodFill(is_bg.copy(), ff, (sx, sy), 2)

    alpha = np.where(ff[1:-1, 1:-1] > 0, 0.0, 255.0).astype(np.float32)
    # Keep largest connected component to drop detached soft floor reflections
    num, lbl, stats, _ = cv2.connectedComponentsWithStats((alpha > 128).astype(np.uint8), connectivity=4)
    if num > 1:
        best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        alpha = np.where(lbl == best, alpha, 0.0)

    ay, ax = np.where(alpha > 128)
    tx0, tx1 = max(0, int(ax.min()) - 6), min(w, int(ax.max()) + 6)
    ty0, ty1 = max(0, int(ay.min()) - 6), min(crop_h, int(ay.max()) + 4)
    crop_t, alpha_t = crop[ty0:ty1, tx0:tx1], alpha[ty0:ty1, tx0:tx1]
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    alpha_f = cv2.GaussianBlur(cv2.erode(alpha_t, k, iterations=1), (3, 3), 0.7)

    im = Image.fromarray(np.dstack([crop_t, alpha_f.astype(np.uint8)]), mode="RGBA")
    sc = float(args.target_height) / im.height
    im = im.resize((int(round(im.width * sc)), args.target_height), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    im.save(args.output)

    # 3-background visual verification (cream, ice-white, dark navy)
    chk = Image.new("RGB", (960, 480))
    for i, col in enumerate(((250, 246, 236), (240, 245, 252), (24, 34, 58))):
        panel = Image.new("RGBA", (320, 480), (*col, 255))
        sm = im.resize((int(round(im.width * (390.0 / args.target_height))), 390), Image.Resampling.LANCZOS)
        panel.alpha_composite(sm, ((320 - sm.width) // 2, 45))
        chk.paste(panel.convert("RGB"), (i * 320, 0))
    chk.save(args.check)
    print(f"CUTOUT_OK={args.output} SIZE={im.size} CHECK={args.check}")


if __name__ == "__main__":
    main()
