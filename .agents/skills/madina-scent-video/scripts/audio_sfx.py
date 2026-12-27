"""Synthesize cozy Rhodes acoustic bed + subtle SFX (pop/whoosh/spray/chime) and mix with VO."""
import math
import os
import random
import struct
import subprocess
import wave


def gen_bgm(wav_path, duration=45.0, sr=44100):
    chords = [
        [261.63, 329.63, 392.00, 493.88],
        [220.00, 261.63, 329.63, 392.00],
        [174.61, 220.00, 261.63, 329.63],
        [196.00, 246.94, 293.66, 392.00],
    ]
    n, chord_len = int(duration * sr), 2.4
    buf = bytearray()
    for i in range(n):
        t = i / sr
        c = chords[int(t // chord_len) % len(chords)]
        ct = t % chord_len
        env = min(1.0, ct / 0.14) * math.exp(-ct * 0.72)
        val = 0.0
        for fi, freq in enumerate(c):
            nt = ct - fi * 0.045
            if nt >= 0:
                val += 0.24 * env * (math.sin(2 * math.pi * freq * nt) + 0.22 * math.sin(4 * math.pi * freq * nt) * math.exp(-nt * 2.0))
        pt = t % 0.6
        val += 0.10 * min(1.0, pt / 0.015) * math.exp(-pt * 7.5) * math.sin(2 * math.pi * c[int(t // 0.6) % 4] * 2.0 * pt)
        g_env = min(1.0, t / 0.6) * min(1.0, max(0.0, (duration - t) / 1.2))
        buf.extend(struct.pack("<h", int(max(-1.0, min(1.0, val * g_env * 0.52)) * 32767)))
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(bytes(buf))


def gen_sfx(wav_path, duration, events, sr=44100, seed_off=0):
    n = int(round(duration * sr))
    buf = [0.0] * n
    for kind, ts in events:
        if kind == "pop":
            i0, ln = int(ts * sr), int(0.075 * sr)
            for k in range(ln):
                if i0 + k >= n: break
                u = k / max(1, ln)
                f = 450 + 410 * (1 - math.exp(-u * 6))
                buf[i0 + k] += 0.22 * math.sin(min(1.0, u / 0.15) * math.pi / 2) * math.exp(-u * 5.2) * math.sin(2 * math.pi * f * (k / sr))
        elif kind == "whoosh":
            rng, i0, ln, lp = random.Random(int(ts * 1000) + seed_off), int(ts * sr), int(0.24 * sr), 0.0
            for k in range(ln):
                if i0 + k >= n: break
                u = k / max(1, ln)
                lp += (0.06 + 0.22 * math.sin(u * math.pi)) * (rng.uniform(-1, 1) - lp)
                buf[i0 + k] += 0.14 * (math.sin(u * math.pi) ** 1.6) * lp
        elif kind == "spray":
            rng, i0, ln, prev = random.Random(int(ts * 1000) + seed_off + 7), int(ts * sr), int(0.45 * sr), 0.0
            for k in range(ln):
                if i0 + k >= n: break
                u = k / max(1, ln)
                w = rng.uniform(-1, 1)
                buf[i0 + k] += 0.16 * min(1.0, u / 0.06) * math.exp(-u * 3.8) * (w - 0.85 * prev)
                prev = w
        elif kind == "chime":
            i0, ln = int(ts * sr), int(0.45 * sr)
            for fi, fr in enumerate((523.25, 659.25, 783.99)):
                delay = int(fi * 0.055 * sr)
                for k in range(ln):
                    idx = i0 + delay + k
                    if idx >= n: break
                    u = k / max(1, ln)
                    buf[idx] += 0.084 * min(1.0, u / 0.04) * math.exp(-u * 4.5) * math.sin(2 * math.pi * fr * (k / sr))
    pcm = bytearray()
    for v in buf:
        pcm.extend(struct.pack("<h", int(max(-0.95, min(0.95, v)) * 32767)))
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(bytes(pcm))


def mix_audio(vo_wav, out_m4a, sfx_events, tempo=1.14, tail_sec=0.60):
    raw_dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", vo_wav,
    ]).decode().strip())
    dur = round(raw_dur / tempo + tail_sec, 2)
    work = os.path.dirname(os.path.abspath(out_m4a))
    bgm = os.path.join(work, "_bgm.wav")
    sfx = os.path.join(work, "_sfx.wav")
    log = os.path.join(work, "_audio_mix.log")
    gen_bgm(bgm, dur + 0.3)
    gen_sfx(sfx, dur, sfx_events)
    with open(log, "wb") as lf:
        rc = subprocess.call([
            "ffmpeg", "-y", "-i", vo_wav, "-i", bgm, "-i", sfx,
            "-filter_complex",
            f"[0:a]aresample=44100,atempo={tempo:.4f},highpass=f=75,"
            f"acompressor=threshold=-20dB:ratio=2.8:attack=7:release=105:makeup=1.6,"
            f"volume=1.38,apad=whole_dur={dur:.2f}[v];"
            f"[1:a]aresample=44100,lowpass=f=4200,volume=0.11[b];"
            f"[2:a]aresample=44100,volume=0.48[x];"
            f"[v][b][x]amix=inputs=3:duration=first:dropout_transition=0[m];"
            f"[m]alimiter=limit=0.95,afade=t=in:st=0:d=0.20,afade=t=out:st={dur-0.85:.2f}:d=0.85[out]",
            "-map", "[out]", "-t", f"{dur:.2f}",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "1", out_m4a,
        ], stderr=lf)
    if rc != 0:
        raise RuntimeError(open(log, errors="replace").read()[-600:])
    return dur
