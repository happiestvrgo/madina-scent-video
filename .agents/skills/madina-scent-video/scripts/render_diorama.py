"""Self-contained Mode B compositor: 3D stylized diorama reels with Ken Burns,
golden particles, smooth slide+dissolve+glow transitions, B&W centered pill badge,
exact word-synced karaoke subtitles (NO yellow underline bar), and clean fade-in/out.
Cross-platform (Windows & Linux Remote Agents).
"""
import argparse
import json
import math
import os
import random
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from char_rig import find_font

W, H, FPS = 720, 1280, 30
BAND_Y0 = 900
BAND_H = H - BAND_Y0
FONT_BOLD = find_font("black")
FONT_SUB = find_font("bold")
ACTIVE_COL = (255, 212, 64, 255)
WHITE_COL = (255, 255, 255, 255)

DEFAULT_REPLACE = {
    "madinasen": "Madina Scent",
    "madinacent": "Madina Scent",
    "madinascen": "Madina Scent",
    "madinah": "Madina",
    "slipping": "selipin",
    "extrait": "Extrait",
    "edp": "EDP",
    "fresh": "Fresh",
    "floral": "Floral",
    "sweet": "Sweet",
    "woody": "Woody",
}


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def load_cover(path, w, h):
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    sc = max(w / iw, h / ih)
    nw, nh = int(round(iw * sc)), int(round(ih * sc))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0, y0 = (nw - w) // 2, (nh - h) // 2
    return np.array(im.crop((x0, y0, x0 + w, y0 + h)))


def sample_ken_burns(img_np, prog, params):
    z0, z1, x0, y0, x1, y1 = params
    e = ease_in_out(prog)
    z = z0 + (z1 - z0) * e
    cx, cy = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    ih, iw = img_np.shape[:2]
    cw, ch = iw / z, ih / z
    px = max(0.0, min(iw - cw, cx * iw - cw / 2.0))
    py = max(0.0, min(ih - ch, cy * ih - ch / 2.0))
    sx, sy = W / cw, H / ch
    M = np.float32([[sx, 0, -px * sx], [0, sy, -py * sy]])
    return cv2.warpAffine(img_np, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)


def make_badge_band(badge_text, logo_rgba):
    """Pure black pill + white border + white logo + white uppercase text, pixel-centered."""
    img = Image.new("RGBA", (W, 180), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fb = ImageFont.truetype(FONT_SUB, 22)
    tb = d.textbbox((0, 0), badge_text, font=fb)
    tw = tb[2] - tb[0]
    lg_sz, gap, pad_x, pad_y = 30, 10, 22, 9
    pill_h = lg_sz + pad_y * 2
    total_w = lg_sz + gap + tw
    x0 = (W - total_w) // 2 - pad_x
    x1 = x0 + total_w + pad_x * 2
    y0, y1 = 96, 96 + pill_h
    mid_y = (y0 + y1) / 2.0
    d.rounded_rectangle([x0, y0, x1, y1], radius=pill_h // 2,
                        fill=(0, 0, 0, 232), outline=(255, 255, 255, 235), width=2)
    img.alpha_composite(logo_rgba.resize((lg_sz, lg_sz), Image.Resampling.LANCZOS),
                        (x0 + pad_x, int(round(mid_y - lg_sz / 2.0))))
    d.text((x0 + pad_x + lg_sz + gap - tb[0], mid_y),
           badge_text, font=fb, fill=(255, 255, 255, 255), anchor="lm")
    arr = np.array(img, dtype=np.float32)
    return arr[:, :, :3], arr[:, :, 3:4] / 255.0


def blend_transition(prev_f, cur_f, u):
    """Smooth 0.65s slide (36px) + dissolve + soft warm golden glow."""
    e = ease_in_out(u)
    sh = int(round((1.0 - e) * 36))
    shifted_cur = cur_f if sh == 0 else np.roll(cur_f, sh, axis=1)
    if sh > 0:
        shifted_cur[:, :sh] = cur_f[:, :1]
    mixed = prev_f * (1.0 - e) + shifted_cur * e
    glow = math.sin(e * math.pi) * 0.14
    if glow > 0.005:
        warm = np.array([255.0, 214.0, 148.0], dtype=np.float32)
        mixed = mixed * (1.0 - glow) + warm * glow
    return np.clip(mixed, 0, 255)


def apply_fade_in_out(frame, t, dur):
    bg = np.array([8.0, 6.0, 5.0], dtype=np.float32)
    if t < 0.35:
        k = ease_in_out(t / 0.35)
        return frame * k + bg * (1.0 - k)
    if t > dur - 0.90:
        k = ease_in_out(max(0.0, (dur - t) / 0.90))
        return frame * k + bg * (1.0 - k)
    return frame


def clean_word(raw_w, replace_map):
    trail, core = "", raw_w
    while core and core[-1] in ".,?!:;":
        trail = core[-1] + trail
        core = core[:-1]
    return replace_map.get(core.lower(), core) + trail


def load_words(words_json, tempo, replace_map):
    data = json.load(open(words_json, encoding="utf-8"))
    anns = [
        a for st in data.get("steps", [])
        for c in st.get("content", [])
        if c.get("type") == "text"
        for a in c.get("annotations", [])
    ]
    out = []
    for a in anns:
        txt = clean_word(a["text"].strip(), replace_map)
        if txt:
            out.append({
                "text": txt,
                "s": float(str(a["start_offset"]).rstrip("s")) / tempo,
                "e": float(str(a["end_offset"]).rstrip("s")) / tempo,
            })
    return out


def group_cards(words):
    cards, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = (words[i + 1]["s"] - w["e"]) if i + 1 < len(words) else 9.0
        if w["text"][-1] in ".?!" or (w["text"][-1] in ",:" and len(cur) >= 3) or (nxt >= 0.40 and len(cur) >= 2) or len(cur) >= 6:
            cards.append(cur); cur = []
    if cur:
        cards.append(cur)
    merged = []
    for c in cards:
        if merged and len(c) == 1 and len(merged[-1]) <= 6 and not merged[-1][-1]["text"].endswith((".", "?", "!")):
            merged[-1].extend(c)
        else:
            merged.append(c)
    return merged


def make_vignette():
    vig = Image.new("RGBA", (W, BAND_H), (0, 0, 0, 0))
    dv = ImageDraw.Draw(vig)
    for y in range(BAND_H):
        dv.line([(0, y), (W, y)], fill=(12, 8, 6, int((y / float(BAND_H)) ** 1.35 * 165)))
    return vig


def build_card_states(card_words, vig):
    toks = [w["text"].upper() for w in card_words]
    if len(toks) <= 2 and sum(len(t) for t in toks) <= 16:
        spans = [(0, len(toks))]
    else:
        best_k, best_sc = 1, 9999
        for k in range(1, len(toks)):
            sc = max(len(" ".join(toks[:k])), len(" ".join(toks[k:])))
            if sc < best_sc:
                best_sc, best_k = sc, k
        spans = [(0, best_k), (best_k, len(toks))]

    rows = []
    for a, b in spans:
        row = []
        for gi in range(a, b):
            for pt in card_words[gi]["text"].upper().split():
                row.append((pt, gi))
        rows.append(row)

    dt = ImageDraw.Draw(Image.new("RGBA", (W, BAND_H)))
    fit_sz = 42 if len(rows) == 1 else 36
    while fit_sz > 22:
        font = ImageFont.truetype(FONT_BOLD, fit_sz)
        if max(dt.textlength(" ".join(p for p, _ in r), font=font) for r in rows) <= W - 76:
            break
        fit_sz -= 1
    font = ImageFont.truetype(FONT_BOLD, fit_sz)
    line_gap = int(fit_sz * 1.26)
    base_y = (1110 - BAND_Y0) - (len(rows) * line_gap) // 2
    space_w = dt.textlength(" ", font=font)

    placed = []
    for li, r in enumerate(rows):
        wds = [dt.textlength(pt, font=font) for pt, _ in r]
        xc = (W - (sum(wds) + space_w * max(0, len(r) - 1))) / 2.0
        yl = base_y + li * line_gap
        for (pt, gi), ww in zip(r, wds):
            placed.append((pt, xc, yl, gi))
            xc += ww + space_w

    states = []
    for gi, cw in enumerate(card_words):
        im = vig.copy()
        d = ImageDraw.Draw(im)
        for pt, wx, wy, _ in placed:
            d.text((wx + 3, wy + 5), pt, font=font, fill=(0, 0, 0, 155), stroke_width=6, stroke_fill=(0, 0, 0, 155))
        for pt, wx, wy, w_idx in placed:
            d.text((wx, wy), pt, font=font, fill=ACTIVE_COL if w_idx == gi else WHITE_COL, stroke_width=5, stroke_fill=(18, 12, 8, 255))
        arr = np.array(im, dtype=np.float32)
        states.append((cw["s"], cw["e"], arr[:, :, :3], arr[:, :, 3:4] / 255.0))
    return states


def render_diorama(cfg):
    """Config keys: audio, words_json, logo_white, out_mp4, tempo, cta_time, cta_badge, shots, seed, replace_map."""
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", cfg["audio"],
    ]).decode().strip())
    total_frames = int(round(dur * FPS))
    tempo = float(cfg.get("tempo", 1.18))
    rmap = dict(DEFAULT_REPLACE)
    rmap.update(cfg.get("replace_map", {}))

    words = load_words(cfg["words_json"], tempo, rmap)
    cards = group_cards(words)
    vig = make_vignette()
    logo_rgba = Image.open(cfg["logo_white"]).convert("RGBA")
    badge_default = make_badge_band(cfg.get("top_badge", "MADINA SCENT PERFUME"), logo_rgba)
    badge_cta = make_badge_band(cfg.get("cta_badge", "TULIS JAWABANMU DI BAWAH"), logo_rgba)
    cta_t = float(cfg["cta_time"])

    shots = [(load_cover(p, int(W * 1.2), int(H * 1.2)), float(st), float(en), tuple(kb)) for p, st, en, kb in cfg["shots"]]
    card_tl = []
    for ci, cw in enumerate(cards):
        ds = 0.0 if ci == 0 else max(cards[ci - 1][-1]["e"], (cards[ci - 1][-1]["e"] + cw[0]["s"]) / 2.0)
        de = dur if ci == len(cards) - 1 else (cw[-1]["e"] + cards[ci + 1][0]["s"]) / 2.0
        card_tl.append((ds, de, build_card_states(cw, vig)))

    rng = random.Random(int(cfg.get("seed", 2026)))
    particles = [
        {"x": rng.uniform(0.08, 0.92) * W, "y": rng.uniform(0.18, 0.85) * H, "r": rng.uniform(1.5, 3.8),
         "vy": rng.uniform(12.0, 28.0), "phase": rng.uniform(0, math.pi * 2),
         "amp": rng.uniform(6.0, 14.0), "alpha": rng.uniform(0.16, 0.44)}
        for _ in range(28)
    ]

    os.makedirs(os.path.dirname(os.path.abspath(cfg["out_mp4"])), exist_ok=True)
    log_path = cfg["out_mp4"] + ".ffmpeg.log"
    err_log = open(log_path, "wb")
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", cfg["audio"],
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-af", f"afade=t=in:st=0:d=0.25,afade=t=out:st={max(0.0, dur-0.85):.2f}:d=0.85",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "1",
        "-movflags", "+faststart", "-shortest", cfg["out_mp4"],
    ], stdin=subprocess.PIPE, stderr=err_log)

    xfade = 0.65
    for f in range(total_frames):
        t = f / FPS
        ai = len(shots) - 1
        for i, (_, st, en, _) in enumerate(shots):
            if st <= t < en:
                ai = i; break
        im_c, sc, ec, pc = shots[ai]
        frame = sample_ken_burns(im_c, (t - sc) / max(0.001, ec - sc), pc).astype(np.float32)
        if ai > 0 and (t - sc) < xfade:
            im_p, _, _, pp = shots[ai - 1]
            frame = blend_transition(sample_ken_burns(im_p, 1.0, pp).astype(np.float32), frame, (t - sc) / xfade)

        sm = 0.42 if ai == 0 else (0.70 if ai in (1, 2) else 1.15)
        ov = np.zeros_like(frame)
        for p in particles:
            py = (p["y"] - t * p["vy"]) % (H * 0.68) + H * 0.14
            px = p["x"] + math.sin(t * 1.1 + p["phase"]) * p["amp"]
            ca = p["alpha"] * sm * (0.55 + 0.45 * math.sin(t * 2.2 + p["phase"]))
            if ca > 0.05:
                rad = int(round(p["r"]))
                cv2.circle(ov, (int(px), int(py)), rad + 2, (255 * ca * 0.35, 200 * ca * 0.35, 92 * ca * 0.35), -1, cv2.LINE_AA)
                cv2.circle(ov, (int(px), int(py)), max(1, rad - 1), (255 * ca, 234 * ca, 168 * ca), -1, cv2.LINE_AA)
        frame = np.clip(frame + ov, 0, 255)

        b_rgb, b_a = badge_cta if t >= cta_t - 0.15 else badge_default
        frame[:180] = frame[:180] * (1.0 - b_a) + b_rgb * b_a
        for ds, de, states in card_tl:
            if ds <= t < de or (de >= dur and t >= ds):
                chosen = states[0]
                for st_row in states:
                    if t >= st_row[0]:
                        chosen = st_row
                frame[BAND_Y0:] = frame[BAND_Y0:] * (1.0 - chosen[3]) + chosen[2] * chosen[3]
                break
        frame = apply_fade_in_out(frame, t, dur)
        proc.stdin.write(frame.astype(np.uint8).tobytes())

    proc.stdin.close()
    rc = proc.wait()
    err_log.close()
    if rc != 0:
        raise RuntimeError(open(log_path, errors="replace").read()[-800:])
    print(f"DIORAMA_OK={cfg['out_mp4']} DUR={dur:.2f}s WORDS={len(words)} SIZE={os.path.getsize(cfg['out_mp4'])/1048576:.2f}MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="JSON config describing shots, audio, words_json, logo_white, out_mp4")
    args = ap.parse_args()
    render_diorama(json.load(open(args.config, encoding="utf-8")))
