"""Cross-platform articulated stick-figure rig, audio-RMS lip-sync, and motion FX.
Works on Windows and Linux (Antigravity Remote Agents) at logical 720x1280 or 2x supersampled 1440x2560.
"""
import math
import os
import subprocess
import numpy as np
from PIL import ImageFont

DARK = (24, 22, 26)
WHITE = (255, 255, 255)
YELLOW = (247, 201, 39)
ORANGE = (238, 138, 34)
RED = (218, 52, 46)
GREEN = (36, 168, 92)
SKY = (76, 184, 232)


def find_font(kind="bold"):
    """Locate a crisp sans-serif font on Windows, Linux, or macOS."""
    candidates = {
        "black": [
            r"C:\Windows\Fonts\ariblk.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        ],
        "bold": [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        ],
        "semi": [
            r"C:\Windows\Fonts\seguisb.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ],
    }
    for path in candidates.get(kind, candidates["bold"]):
        if os.path.exists(path):
            return path
    raise FileNotFoundError(f"No suitable font found for kind={kind}. Install fonts-dejavu-core or fonts-liberation.")


FONT_BLK = find_font("black")
FONT_BOLD = find_font("bold")
FONT_SEMI = find_font("semi")


def compute_mouth_env(audio_path, total_frames, fps=30, sr=16000):
    """Extract normalized per-frame speech RMS envelope (0..1) from actual audio for lip-sync."""
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", audio_path,
        "-ac", "1", "-ar", str(sr), "-f", "s16le", "-",
    ])
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    spf = max(1, int(round(sr / float(fps))))
    env = np.zeros(total_frames, dtype=np.float32)
    for f in range(total_frames):
        seg = pcm[f * spf:(f + 1) * spf]
        if len(seg) == 0:
            break
        env[f] = float(np.sqrt(np.mean(seg * seg)))
    ref = max(0.02, float(np.percentile(env[env > 0.008], 92)) if np.any(env > 0.008) else 0.1)
    env = np.clip((env - 0.015) / (ref - 0.015), 0.0, 1.0)
    sm = np.zeros_like(env)
    for f in range(total_frames):
        prev = sm[f - 1] if f > 0 else 0.0
        sm[f] = env[f] if env[f] > prev else (prev * 0.45 + env[f] * 0.55)
    return sm


def draw_dashed_ring(d, cx, cy, r, t, color=YELLOW, dashes=20, width=4, speed=0.8):
    step = 360.0 / dashes
    off = (t * 48.0 * speed) % 360.0
    box = [cx - r, cy - r, cx + r, cy + r]
    for i in range(dashes):
        a0 = off + i * step
        d.arc(box, a0, a0 + step * 0.56, fill=color, width=width)


def draw_sparkle(d, cx, cy, r, col=YELLOW):
    if r <= 1:
        return
    d.polygon([
        (cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
        (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
        (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
        (cx - r, cy), (cx - r * 0.28, cy - r * 0.28),
    ], fill=col)


def draw_battery_bar(d, cx, cy, w, h, prog, label, bg_col=(236, 236, 238)):
    p = max(0.0, min(1.0, prog))
    x0, y0 = cx - w / 2.0, cy - h / 2.0
    x1, y1 = cx + w / 2.0, cy + h / 2.0
    d.rounded_rectangle([x0, y0, x1, y1], radius=h / 2.4, fill=bg_col, outline=DARK, width=3)
    d.rounded_rectangle([x1 + 2, cy - h * 0.24, x1 + 10, cy + h * 0.24], radius=3, fill=DARK)
    fcol = ORANGE if p < 0.45 else (YELLOW if p < 0.78 else GREEN)
    pad = 5
    fw = max(0.0, (w - pad * 2) * p)
    if fw > 6:
        d.rounded_rectangle([x0 + pad, y0 + pad, x0 + pad + fw, y1 - pad], radius=(h - pad * 2) / 2.5, fill=fcol)
    f = ImageFont.truetype(FONT_BLK, max(12, int(h * 0.44)))
    d.text((cx, cy), label, font=f, fill=DARK if fcol == YELLOW else (WHITE if p > 0.55 else DARK), anchor="mm")


def draw_actor(
    d, cx, foot_y, t,
    role="customer", pose="idle", expr="happy", scale=1.0, phase=0.0,
    sh_col=(214, 214, 220), facing=1, mouth_open=0.0, is_speaker=False,
):
    """Articulated lively stick-figure actor with FK knees/elbows, blinking, eyebrows, and RMS lip-sync."""
    s = scale
    stroke = max(3, int(round(5 * s)))
    breath = math.sin(t * 3.1 + phase) * 3.0 * s
    sway_x = math.sin(t * 1.9 + phase) * 4.5 * s
    lean = math.sin(t * 2.1 + phase) * 0.045 * facing
    head_tilt = math.sin(t * 2.6 + phase * 1.3) * 0.09
    knee_bend, jump_y = 0.0, 0.0

    if pose == "cheer":
        cyc = t * 7.2 + phase
        jump_y = -max(0.0, math.sin(cyc)) * 18.0 * s
        knee_bend = max(0.0, -math.sin(cyc)) * 9.0 * s
        sway_x = math.sin(cyc * 0.5) * 6.0 * s
        head_tilt = math.sin(cyc * 0.5) * 0.14
    elif pose == "panic":
        sway_x = math.sin(t * 22.0 + phase) * 3.5 * s
        lean = -0.10 * facing + math.sin(t * 14.0) * 0.03
        knee_bend = 6.0 * s
        head_tilt = math.sin(t * 18.0) * 0.12
    elif pose == "point_right":
        lean, sway_x, head_tilt = 0.10, 4.0 * s, 0.06
    elif pose == "point_left":
        lean, sway_x, head_tilt = -0.10, -4.0 * s, -0.06
    elif pose == "spray_self":
        lean, head_tilt = 0.06 * facing, 0.08 * facing
    elif pose == "dizzy":
        lean = -0.14 * facing + math.sin(t * 5.2) * 0.05
        knee_bend, head_tilt = 7.0 * s, math.sin(t * 6.8) * 0.22
    elif pose == "think":
        lean, head_tilt = -0.04 * facing, 0.16 * facing + math.sin(t * 2.4) * 0.05
    elif pose == "cool":
        lean = -0.05 * facing + math.sin(t * 2.3 + phase) * 0.04
        head_tilt = -0.08 * facing + math.sin(t * 2.0) * 0.06
    elif pose == "wave":
        sway_x = math.sin(t * 3.8 + phase) * 5.5 * s
        head_tilt = math.sin(t * 3.8 + phase) * 0.12

    if is_speaker and mouth_open > 0.12:
        head_tilt += math.sin(t * 14.0 + phase) * 0.06 * mouth_open
        breath -= mouth_open * 2.2 * s

    hip_x = cx + sway_x
    hip_y = foot_y - 74 * s + breath + knee_bend + jump_y
    sh_x = hip_x + math.sin(lean) * 58 * s
    sh_y = hip_y - math.cos(lean) * 58 * s
    head_r = 26 * s
    head_cx = sh_x + math.sin(lean + head_tilt * 0.5) * 33 * s
    head_cy = sh_y - math.cos(lean + head_tilt * 0.5) * 33 * s

    sh_scale = max(0.55, 1.0 + jump_y / (120.0 * s))
    d.ellipse([cx - 32 * s * sh_scale, foot_y - 5, cx + 32 * s * sh_scale, foot_y + 7], fill=sh_col)

    stance = 20 * s
    lf_x, rf_x = cx - stance, cx + stance
    lk_x = (hip_x + lf_x) * 0.5 - (6 * s + knee_bend * 0.9)
    lk_y = (hip_y + foot_y) * 0.5 + knee_bend * 0.3
    rk_x = (hip_x + rf_x) * 0.5 + (6 * s + knee_bend * 0.9)
    rk_y = (hip_y + foot_y) * 0.5 + knee_bend * 0.3
    lf_y = rf_y = foot_y + jump_y * 0.45 if (pose == "cheer" and jump_y < -6 * s) else foot_y
    d.line([(hip_x, hip_y), (lk_x, lk_y), (lf_x, lf_y)], fill=DARK, width=stroke, joint="curve")
    d.line([(hip_x, hip_y), (rk_x, rk_y), (rf_x, rf_y)], fill=DARK, width=stroke, joint="curve")
    d.line([(lf_x, lf_y), (lf_x - 10 * s, lf_y)], fill=DARK, width=stroke)
    d.line([(rf_x, rf_y), (rf_x + 10 * s, rf_y)], fill=DARK, width=stroke)
    d.line([(sh_x, sh_y), (hip_x, hip_y)], fill=DARK, width=stroke)

    if role == "advisor":
        bt_y = sh_y + 8 * s
        d.polygon([(sh_x, bt_y), (sh_x - 12 * s, bt_y - 6 * s), (sh_x - 12 * s, bt_y + 6 * s)], fill=ORANGE, outline=DARK)
        d.polygon([(sh_x, bt_y), (sh_x + 12 * s, bt_y - 6 * s), (sh_x + 12 * s, bt_y + 6 * s)], fill=ORANGE, outline=DARK)
        d.ellipse([sh_x - 4 * s, bt_y - 4 * s, sh_x + 4 * s, bt_y + 4 * s], fill=YELLOW, outline=DARK)
    else:
        t_sway = math.sin(t * 3.8 + phase) * 5 * s
        d.polygon([(sh_x, sh_y + 6 * s), (sh_x - 5 * s, sh_y + 18 * s),
                   (sh_x + t_sway, sh_y + 42 * s), (sh_x + 5 * s, sh_y + 18 * s)], fill=RED, outline=DARK)

    def arm(el_x, el_y, ha_x, ha_y):
        d.line([(sh_x, sh_y + 4 * s), (el_x, el_y), (ha_x, ha_y)], fill=DARK, width=stroke, joint="curve")
        return (ha_x, ha_y)

    sw, sw2 = math.sin(t * 5.2 + phase), math.cos(t * 4.1 + phase)
    if pose in ("hips", "cool"):
        arm(sh_x - 28 * s, sh_y + 26 * s, hip_x - 12 * s, hip_y - 6 * s)
        if pose == "cool" and math.sin(t * 2.2 + phase) > 0.25:
            arm(sh_x + 30 * s, sh_y + 22 * s, sh_x + 14 * s, sh_y + 4 * s + sw * 2 * s)
        else:
            arm(sh_x + 28 * s, sh_y + 26 * s, hip_x + 12 * s, hip_y - 6 * s)
    elif pose == "panic":
        trem = math.sin(t * 24.0 + phase) * 4 * s
        arm(sh_x - 42 * s, sh_y - 10 * s + trem, head_cx - 26 * s, head_cy + 2 * s - trem)
        arm(sh_x + 42 * s, sh_y - 10 * s - trem, head_cx + 26 * s, head_cy + 2 * s + trem)
    elif pose == "cheer":
        pump = math.sin(t * 7.8 + phase) * 14 * s
        arm(sh_x - 32 * s, sh_y - 24 * s + pump * 0.5, sh_x - 40 * s - pump * 0.25, sh_y - 64 * s + pump)
        arm(sh_x + 32 * s, sh_y - 24 * s - pump * 0.5, sh_x + 40 * s + pump * 0.25, sh_y - 64 * s - pump)
    elif pose == "point_right":
        arm(sh_x - 24 * s, sh_y + 26 * s, hip_x - 16 * s, hip_y - 2 * s)
        arm(sh_x + 34 * s, sh_y - 4 * s + sw * 2.8 * s, sh_x + 68 * s, sh_y - 12 * s + sw * 7 * s)
    elif pose == "point_left":
        arm(sh_x + 24 * s, sh_y + 26 * s, hip_x + 16 * s, hip_y - 2 * s)
        arm(sh_x - 34 * s, sh_y - 4 * s + sw * 2.8 * s, sh_x - 68 * s, sh_y - 12 * s + sw * 7 * s)
    elif pose == "hold_up_right":
        arm(sh_x - 22 * s, sh_y + 26 * s, hip_x - 16 * s, hip_y)
        arm(sh_x + 28 * s, sh_y - 18 * s + sw * 3 * s, sh_x + 22 * s, sh_y - 58 * s + sw * 6 * s)
    elif pose == "hold_up_left":
        arm(sh_x + 22 * s, sh_y + 26 * s, hip_x + 16 * s, hip_y)
        arm(sh_x - 28 * s, sh_y - 18 * s + sw * 3 * s, sh_x - 22 * s, sh_y - 58 * s + sw * 6 * s)
    elif pose == "wave":
        wv = math.sin(t * 9.5 + phase) * 18 * s
        arm(sh_x - 26 * s, sh_y + 26 * s, hip_x - 14 * s, hip_y - 4 * s)
        arm(sh_x + 32 * s, sh_y - 14 * s, sh_x + 42 * s + wv, sh_y - 56 * s + abs(wv) * 0.25)
    elif pose == "spray_self":
        bob_s = math.sin(t * 6.5 + phase) * 5 * s
        arm(sh_x + 26 * s, sh_y + 24 * s, hip_x + 12 * s, hip_y - 4 * s)
        hx, hy = arm(sh_x - 32 * s, sh_y + 16 * s + bob_s, sh_x - 24 * s, sh_y - 8 * s + bob_s)
        d.rounded_rectangle([hx - 10 * s, hy - 14 * s, hx + 6 * s, hy + 10 * s], radius=3 * s, fill=YELLOW, outline=DARK, width=2)
        d.rectangle([hx - 5 * s, hy - 20 * s, hx + 1 * s, hy - 14 * s], fill=DARK)
        if math.sin(t * 6.5 + phase) > 0.3:
            for k in range(4):
                d.ellipse([hx + 8 * s + k * 6 * s, hy - 16 * s - k * 2 * s, hx + 12 * s + k * 6 * s, hy - 12 * s - k * 2 * s], fill=YELLOW)
    elif pose == "hold_scent":
        bob_o = math.sin(t * 4.2 + phase) * 6 * s
        arm(sh_x - 26 * s, sh_y + 24 * s, hip_x - 14 * s, hip_y - 4 * s)
        hx, hy = arm(sh_x + 28 * s, sh_y + 8 * s, sh_x + 34 * s, sh_y - 26 * s + bob_o)
        d.ellipse([hx - 9 * s, hy - 9 * s, hx + 9 * s, hy + 9 * s], fill=YELLOW, outline=ORANGE, width=2)
        draw_sparkle(d, hx, hy - 16 * s, 6 * s, ORANGE)
    elif pose == "think":
        tap = math.sin(t * 4.5) * 3 * s
        arm(sh_x - 26 * s, sh_y + 26 * s, hip_x - 12 * s, hip_y - 4 * s)
        arm(sh_x + 32 * s, sh_y + 16 * s, head_cx + 12 * s, head_cy + 20 * s + tap)
        d.text((head_cx - 2 * s, head_cy - 44 * s + math.sin(t * 5) * 5 * s), "?",
               font=ImageFont.truetype(FONT_BLK, int(26 * s)), fill=RED, anchor="mm")
    elif pose == "dizzy":
        wv = math.sin(t * 8.0) * 8 * s
        arm(sh_x - 32 * s, sh_y + 10 * s + wv, sh_x - 42 * s, sh_y - 18 * s - wv)
        arm(sh_x + 24 * s, sh_y + 8 * s, head_cx + 6 * s, head_cy + 14 * s)
    else:
        arm(sh_x - 24 * s, sh_y + 28 * s + sw * 4 * s, sh_x - 18 * s, hip_y + 4 * s - sw2 * 5 * s)
        arm(sh_x + 24 * s, sh_y + 28 * s - sw * 4 * s, sh_x + 18 * s, hip_y + 4 * s + sw2 * 5 * s)

    d.ellipse([head_cx - head_r, head_cy - head_r, head_cx + head_r, head_cy + head_r],
              fill=WHITE, outline=DARK, width=stroke)

    is_blink = ((t + phase * 1.7) % 2.9) > 2.74
    if role == "advisor":
        d.line([(head_cx - 32 * s, head_cy - head_r + 3 * s), (head_cx + 32 * s, head_cy - head_r + 3 * s)],
               fill=DARK, width=max(4, int(6 * s)))
        d.rounded_rectangle([head_cx - 20 * s, head_cy - head_r - 22 * s, head_cx + 20 * s, head_cy - head_r + 2 * s],
                            radius=4 * s, fill=DARK)
        d.rectangle([head_cx - 20 * s, head_cy - head_r - 6 * s, head_cx + 20 * s, head_cy - head_r - 1 * s], fill=YELLOW)
        d.rounded_rectangle([head_cx - 18 * s, head_cy - 10 * s, head_cx - 2 * s, head_cy + 2 * s], radius=3 * s, fill=DARK)
        d.rounded_rectangle([head_cx + 2 * s, head_cy - 10 * s, head_cx + 18 * s, head_cy + 2 * s], radius=3 * s, fill=DARK)
        d.line([(head_cx - 2 * s, head_cy - 5 * s), (head_cx + 2 * s, head_cy - 5 * s)], fill=DARK, width=3)
        gl = ((t * 1.4 + phase) % 2.4)
        if gl < 0.7:
            gx = head_cx - 15 * s + gl * 18 * s
            d.line([(gx, head_cy - 9 * s), (gx + 3 * s, head_cy + 1 * s)], fill=(190, 210, 230), width=2)
    else:
        for sg in (-1, 1):
            ex = head_cx + sg * 10 * s
            d.ellipse([ex - 7 * s, head_cy - 11 * s, ex + 7 * s, head_cy + 3 * s], outline=DARK, width=2)
            if expr == "dizzy":
                d.line([(ex - 4 * s, head_cy - 8 * s), (ex + 4 * s, head_cy)], fill=DARK, width=2)
                d.line([(ex + 4 * s, head_cy - 8 * s), (ex - 4 * s, head_cy)], fill=DARK, width=2)
            elif is_blink:
                d.line([(ex - 4 * s, head_cy - 4 * s), (ex + 4 * s, head_cy - 4 * s)], fill=DARK, width=2)
            else:
                d.ellipse([ex - 2.5 * s, head_cy - 6.5 * s, ex + 2.5 * s, head_cy - 1.5 * s], fill=DARK)
        d.line([(head_cx - 3 * s, head_cy - 4 * s), (head_cx + 3 * s, head_cy - 4 * s)], fill=DARK, width=2)
        if expr == "shock":
            d.arc([head_cx - 18 * s, head_cy - 19 * s, head_cx - 2 * s, head_cy - 11 * s], 190, 350, fill=DARK, width=2)
            d.arc([head_cx + 2 * s, head_cy - 19 * s, head_cx + 18 * s, head_cy - 11 * s], 190, 350, fill=DARK, width=2)
        elif expr == "happy":
            d.line([(head_cx - 15 * s, head_cy - 15 * s), (head_cx - 5 * s, head_cy - 16 * s)], fill=DARK, width=2)
            d.line([(head_cx + 5 * s, head_cy - 16 * s), (head_cx + 15 * s, head_cy - 15 * s)], fill=DARK, width=2)

    if expr == "dizzy":
        pts = [(head_cx - 9 * s + k * 3 * s, head_cy + 12 * s + (3 * s if k % 2 else -2 * s)) for k in range(7)]
        d.line(pts, fill=DARK, width=3)
    elif is_speaker and mouth_open > 0.10:
        mw, mh, my = (6.0 + 4.5 * mouth_open) * s, (2.5 + 8.5 * mouth_open) * s, head_cy + 11.5 * s
        d.rounded_rectangle([head_cx - mw, my - mh * 0.55, head_cx + mw, my + mh * 0.65],
                            radius=max(2, mh * 0.5), fill=(72, 26, 32), outline=DARK, width=max(2, int(2.5 * s)))
        if mouth_open > 0.48:
            d.ellipse([head_cx - mw * 0.48, my + mh * 0.02, head_cx + mw * 0.48, my + mh * 0.55],
                      fill=(230, 108, 120))
    elif expr == "shock":
        r_m = 6.5 * s + math.sin(t * 14.0) * 1.2 * s
        d.ellipse([head_cx - r_m, head_cy + 6 * s, head_cx + r_m, head_cy + 18 * s], fill=(72, 26, 32), outline=DARK, width=3)
    else:
        d.arc([head_cx - 11 * s, head_cy + 2 * s, head_cx + 11 * s, head_cy + 16 * s], 8, 172, fill=DARK, width=3)

    if pose == "panic" or expr == "shock":
        drop_y = head_cy - 12 * s + ((t * 42.0) % 24.0) * s
        d.polygon([(head_cx + 30 * s, drop_y - 7 * s), (head_cx + 24 * s, drop_y + 4 * s), (head_cx + 36 * s, drop_y + 4 * s)], fill=SKY)
        d.ellipse([head_cx + 24 * s, drop_y + 1 * s, head_cx + 36 * s, drop_y + 10 * s], fill=SKY)
    elif pose in ("cool", "cheer"):
        for ai, ang in enumerate((30, 155)):
            sx = head_cx + math.cos(math.radians(ang + math.sin(t * 3) * 18)) * 38 * s
            sy = head_cy - 8 * s + math.sin(math.radians(ang)) * 22 * s
            draw_sparkle(d, sx, sy, (6 + 3 * math.sin(t * 8 + ai * 2.1)) * s, YELLOW if ai == 0 else ORANGE)
