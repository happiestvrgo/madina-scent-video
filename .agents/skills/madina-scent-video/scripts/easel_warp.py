"""Perspective-warp a crisp 600x720 infographic card onto the 3D diorama shopkeeper easel photo."""
import argparse
import os
import cv2
import numpy as np


def warp_card_onto_easel(bg_path, card_path, out_path, dst_quad=None):
    """Default quad matches the standard Madina Scent shopkeeper easel frame (756x1344 reference)."""
    base = cv2.imread(bg_path)
    card = cv2.imread(card_path)
    if base is None or card is None:
        raise FileNotFoundError("Could not read bg_path or card_path")
    ch, cw = card.shape[:2]
    bh, bw = base.shape[:2]
    sx, sy = bw / 756.0, bh / 1344.0
    if dst_quad is None:
        dst_pts = np.float32([[81 * sx, 560 * sy], [270 * sx, 558 * sy], [290 * sx, 786 * sy], [95 * sx, 793 * sy]])
    else:
        dst_pts = np.float32(dst_quad)
    src_pts = np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]])
    M = cv2.getPerspectiveTransform(src_pts, dst_pts)
    warped = cv2.warpPerspective(card, M, (bw, bh), flags=cv2.INTER_CUBIC)
    mask = np.zeros((bh, bw), dtype=np.float32)
    cv2.fillConvexPoly(mask, dst_pts.astype(np.int32), 1.0)
    mask = cv2.GaussianBlur(mask, (7, 7), 1.4)[:, :, None]
    out = (base * (1.0 - mask) + warped * mask).astype(np.uint8)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    cv2.imwrite(out_path, out, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
    print(f"EASEL_WARP_OK={out_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg", required=True)
    ap.add_argument("--card", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    warp_card_onto_easel(args.bg, args.card, args.out)
