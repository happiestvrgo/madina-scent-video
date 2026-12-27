# Troubleshooting & Verified Fixes (Madina Scent Video Pipeline)

Every real failure encountered and solved while producing V1 through V11:

| Symptom / Error | Root Cause | Verified Fix |
|---|---|---|
| `ffmpeg` hangs forever at 0% / few bytes | `stderr=subprocess.PIPE` fills OS pipe buffer and deadlocks | Always redirect `stderr` to a log file (`open(log_path, "wb")`) |
| Windows cannot delete MP4 (`used by another process`) | Leftover hung `ffmpeg.exe` PID holding file handle | Find PID via Windows Restart Manager (`rstrtmgr.dll`), verify command line, terminate only that PID, then delete |
| `HTTP 429` on `gemini-3.8-flash-tts` (`10 requests per day on Free Tier`) | Daily Free Tier limit reached | `tts_transcribe.py` falls back automatically: Gemini (`gemini-3.8-flash-tts` -> `gemini-3.8-flash-lite-tts` -> `gemini-3.1-flash-tts-preview`) -> Fish Audio (`s3-pro-free` -> `s2.1-pro-free`) -> ElevenLabs (`eleven_multilingual_v2`, `Roger`) |
| `HTTP 429` (`limit: 0 on Free Tier`) on `gemini-nano-banana-3`, `gemini-omni-1.2-flash`, `lyria-3-clip` | Direct API image/video/music quota unavailable on Free Tier | Use built-in `image-generator` subagent for 3D diorama stills, `audio_sfx.py` for Rhodes BGM + SFX, and Python compositor for motion |
| 2D animations look jagged / "8-bit" | Drawing PIL `ImageDraw` primitives directly at `720x1280` | Render internally at `2x` (`1440x2560`) and downsample via `cv2.INTER_AREA` to `1080x1920` (`crf 16`), resize bottles with `LANCZOS` |
| `AttributeError: '_HDImageDraw' object has no attribute 'draw'` | PIL `polygon()` internally creates a `mode="L"` mask via `ImageDraw.Draw` | Only wrap `ImageDraw.Draw` when `im.mode in ("RGB", "RGBA")` |
| `ValueError: x1 must be greater than or equal to x0` on `d.arc()` | Pop-in `ease_out_back` starts near `scale=0.05`, shrinking radius below inset | Guard arc calls with `if ir > 6:` and clamp `r = max(2, ...)` |
| `ValueError: y1 must be greater than or equal to y0` on gradient bars | Loop step overshoots bottom bound | Clamp `y1 = min(limit, gy + step)` and draw only `if y1 > gy` |
| Red spray crosshairs land on character sunglasses | Incorrect `y` offset relative to `scale=1.15` head height | Target `(530, 778)` neck, `(530, 818)` chest, `(498, 796)` shoulder in logical `720x1280` coords |
| Character mouth stays frozen | Static arc drawn regardless of VO loudness | Use `char_rig.compute_mouth_env(audio_path, total_frames)` for real RMS syllable lip-sync |
| Single-perfume videos feel repetitive | Identical backdrop and poses reused | Pick a distinct theme per video from `themes_fx.py` (`v7`..`v11`) and vary host poses/props (`cool`, `hold_scent`, `point_left`, `spray_self`, `think`, `cheer`) |
| ASR typos in karaoke subtitles | `gemini-transcribe-1` phonetic spelling | Map display text only (preserve offsets!): `madin`/`madinasen`/`madinacent` -> `Madina`/`Madina Scent`, `not` -> `note`, `feminim` -> `feminin`, `dewa` -> `data`, `seharnya` -> `searahnya`, `slipping` -> `selipin`, `calm` -> `kalem` |
| `uvx edge-tts` fails (`ConnectionClosedBeforeAudio 1006`) or sounds robotic | Unstable stream / flat prosody | Use Gemini TTS (`Puck`) instead |
| `PowerShell` inline `python -c` `SyntaxError` | Nested escaped double quotes inside PowerShell strings | Use a heredoc `@' ... '@ \| python -` or a `.py` file |
| `MADINA SEENY` AI text typo on generated 3D shop sign | Rare image-model spelling hallucination | Visually inspect every generated image before compositing; prefer verified clean reference frame `shot4_madina_scent_final_1798386038136.jpg` |
| Video feels too slow or rushed | Default TTS pacing mismatch | Adjust `atempo` gently (`1.12` to `1.18`) and divide all word timestamps by `/ TEMPO` |
