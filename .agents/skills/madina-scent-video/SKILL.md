---
name: madina-scent-video
description: >-
  Complete video production skill for Madina Scent Perfume (for IG Reels and
  WhatsApp Status), covering BOTH 2D Full HD 1080x1920 30fps motion graphics
  (real bottle cutouts, Fragrantica-verified notes, audio-RMS lip-sync stick
  figures, distinct animated themes, SFX, pill karaoke captions) AND 3D
  stylized matte-vinyl diorama reels (unique opening scenes, perspective-warped
  easels, Ken Burns, particles, smooth transitions, end fade). Use when asked
  to create, revise, or batch-render any Madina Scent video from desktop CLI or
  Antigravity iOS Remote Agents.
---

# Madina Scent Complete Video Production Skill

Create vertical `9:16` reels for **Madina Scent Perfume** (Instagram Reels & WhatsApp Status) directly from desktop CLI or **Antigravity iOS (Remote Agents)**.

## Bundled Toolkit

- **Logos & 3D Diorama Visual Anchors:**
  - [logo_white.png](./resources/logo_white.png) (top black-and-white pill badge)
  - [logo_gold.png](./resources/logo_gold.png) (generic Madina Scent bottle label)
  - [resources/diorama/](./resources/diorama/) (`ref_customer_opening.jpg`, `ref_shop_easel.jpg`, `ref_counter_tester.jpg`, `ref_duo_final.jpg`) — attach to `image-generator` so every new 3D reel preserves exact characters, warm oak/walnut shop, and brass `MADINA SCENT` plaque.
- **Scripts:**
  - [tts_transcribe.py](./scripts/tts_transcribe.py): Auto-fallback TTS (`Google Gemini -> Fish Audio -> ElevenLabs`) + `gemini-transcribe-1` exact word timestamps.
  - [audio_sfx.py](./scripts/audio_sfx.py): Warm Rhodes acoustic bed + subtle synthesized SFX (`pop`, `whoosh`, `spray`, `chime`) + VO compressor, limiter, `afade`.
  - [char_rig.py](./scripts/char_rig.py): Cross-platform font finder (Windows/Linux/macOS) + FK articulated stick-figure rig + real audio-RMS lip-sync + `draw_dashed_ring` + `draw_battery_bar`.
  - [themes_fx.py](./scripts/themes_fx.py): 5 distinct animated backdrop worlds (`v7`, `v8`, `v9`, `v10`, `v11`).
  - [cutout_bottle.py](./scripts/cutout_bottle.py): Clean bottle background removal (edge flood-fill + keep largest component + erode/feather) + 3-background visual proof.
  - [easel_warp.py](./scripts/easel_warp.py): Perspective-warp a `600x720` infographic card onto a 3D diorama shopkeeper easel photo.
  - [render_diorama.py](./scripts/render_diorama.py): Ready-to-run **Mode B** compositor (Ken Burns, golden particles, `0.65s` slide+dissolve+warm glow, B&W centered pill badge switching to CTA, exact word-synced karaoke `#FFD440` with NO yellow underline, fade-in/out).
  - [qa_verify.py](./scripts/qa_verify.py): `ffprobe` specs + 8-tile contact sheet + 5-frame lip-sync mouth strip.
- **References:**
  - [diorama_prompts.md](./references/diorama_prompts.md) (exact master prompt, unique opening ideas, Shot 2/3/4 workflow for 3D diorama reels).
  - [troubleshooting.md](./references/troubleshooting.md) (every verified fix from V1–V11).

## Prerequisites

1. `ffmpeg` and `ffprobe` on `PATH`.
2. Python 3 packages: `pip install numpy pillow opencv-python-headless`.
3. Linux font package (on Remote Agents): `fonts-dejavu-core` or `fonts-liberation`.
4. `GEMINI_API_KEY` (default TTS + word timestamps), plus optional fallback keys `FISH_AUDIO_API_KEY` (fallback 2, default `s3-pro-free` then `s2.1-pro-free`) and `ELEVENLABS_API_KEY` (fallback 3, default `eleven_multilingual_v2`, voice `Roger`) set in environment (**Settings > Environment** on Antigravity iOS/Remote Agents). Never commit or print any key.

## Related Skills to Combine When Available

- `animation-quality-gate`: mandatory contact-sheet QA before accepting any render.
- `ai-copywriter` & `anti-slop`: natural Indonesian copy (zero em/en dashes, zero promo slop, zero fabricated claims).
- `gemini-api-cli`: current Gemini API presets (`gemini-3.8-flash-tts`, `gemini-3.8-flash-lite-tts`, `gemini-transcribe-1`).
- `svg-character-animation` & `pose-library-design` & `character-animation-qa`: rigging principles, squash/stretch, easing, preview QA.
- `ffmpeg` & `video-edit`: trim, concat, resize, audio mix, `+faststart` export.

## Mandatory Brand & Quality Rules

1. **Resolution & anti-aliasing:**
   - 2D motion graphics: render internally at `2x` (`1440x2560`) and downsample via `cv2.INTER_AREA` to **Full HD `1080x1920`** (`30fps`, `h264`, `yuv420p`, `crf 16`, `aac 44100 Hz` mono `192k`, `+faststart`). Never draw raw PIL primitives straight at `720x1280` (looks 8-bit).
   - 3D diorama stills: `720x1280` or `1080x1920`, `30fps`, `crf 18`, `+faststart`.
2. **Top pill badge:** Pure black fill `(0,0,0,236)`, white border `(255,255,255,240)`, `logo_white.png`, uppercase white text `MADINA SCENT PERFUME`, centered vertically via `anchor="lm"` at logical `y=48` (IG/WA safe zone). On 3D diorama videos, switch badge text to CTA at closing question.
3. **Subtitles:**
   - Mode A (2D motion): dark rounded pill (`#181418`) near bottom (`y=1045..1175` logical coords), white text, active spoken word inside rounded yellow box (`#F7C927`) with dark text.
   - Mode B (3D diorama): white text with dark stroke, active spoken word `#FFD440`, **NO yellow underline bar**, centered cleanly below the brass `MADINA SCENT` plaque (`y~1110`).
   - Always use exact `gemini-transcribe-1` word offsets scaled by `/ TEMPO` (`1.12` to `1.18`).
4. **No cross-perfume comparisons:** In single-perfume reviews, the closing poll compares only **`TIM MANIS` vs `TIM SEGAR`** (never mention a competing perfume brand in VO or VS card unless explicitly asked).
5. **Accuracy & honesty:**
   - Verify perfume notes, launch year, perfumer, accords, community rating, longevity, and sillage via web search (Fragrantica/Parfumo/official brand page). Never fabricate scores.
   - Never invent Madina Scent prices, discounts, stock, or authenticity claims. Use honest CTAs such as `"Cek tester searah di Madina Scent!"`.
   - For EDP vs Extrait education videos, omit concentration percentages unless the user provides them; focus on longevity and projection feel.
6. **Indonesian copy hygiene:** Casual, lively, concise. Zero em dashes (`—`), zero en dashes (`–`), zero curly quotes, zero promo slop (`yuk simak`, `tunggu apa lagi`, `jangan sampai ketinggalan`, `kualitas premium`, `bukan sekadar`).
7. **Safety:** Redirect `ffmpeg` `stderr` to a log file (never `stderr=subprocess.PIPE`). Never touch `client/`, `server/`, `dist/`, `.env`, or trigger Azure deployment for video tasks.

---

## Mode A: 2D Full HD Motion Graphics (Perfume Reviews & Guides)

Best for: Fragrantica-backed perfume reviews (e.g., Blue Talisman, VS Scandalous, Aigner Blue Emotion, Afnan 9PM Rebel) and fast educational guides.

### Distinct Visual Themes (`scripts/themes_fx.py`)
Always assign a theme matching the bottle color so consecutive videos never look like clones:
- `v7`: Warm boutique grid + moving gold chevrons (general store guide)
- `v8`: Sweeping sapphire prism rays + rising diamond crystals (blue/fresh/aquatic)
- `v9`: Blush diagonal silk ribbons + falling rose petals + twinkling hearts (floral/sweet/romantic)
- `v10`: Flowing aqua summer breeze curves + wind dashes (citrus/sporty/daytime)
- `v11`: Sweeping nightclub spotlight beams + diagonal kinetic bars + rising embers (bold/night/spicy/sweet)

### 8-Scene Dynamic Structure
1. **Hook:** Floating real bottle (`sin(t)` bob + gentle tilt), wavy scent lines, talking advisor + shocked friend with falling sweat drop.
2. **Reveal:** Spinning dashed gold ring (`char_rig.draw_dashed_ring`), launch year / perfumer pill, horizontal banner held by both actors.
3. **Accords:** Dark showcase card + 6 accord pills flanking real bottle.
4. **Olfactory Pyramid:** Bottle tilts and sprays mist droplets + sequential pop-in `TOP` / `HEART` / `BASE` cards (use `if ir > 6:` guards on icon arcs).
5. **Occasions:** Rapid 2–3 beat montage matching scent vibe.
6. **Spray Tip:** Bottle sprays toward red crosshairs at neck `(530, 778)`, chest `(530, 818)`, shoulder `(498, 796)` (never eyes/sunglasses!) + `JANGAN DIGOSOK!` red pill + `spray_self` mini yellow sprayer prop.
7. **Community Scorecard:** Animated bars for verified rating, longevity, sillage (never invent numbers).
8. **VS Poll + CTA:** `TIM MANIS` vs `TIM SEGAR` (spaced cleanly around pulsing red `VS` circle), button `"Cek tester searah di Madina Scent!"`, confetti, waving/thinking (`?`) actors, fade-out (`0.85s`).

### Commands
```bash
# 1. Cut out real studio bottle photo (inspect bottle_check.png over 3 backgrounds!)
python .agents/skills/madina-scent-video/scripts/cutout_bottle.py \
  --input work/bottle_raw.png --output work/bottle_cutout.png \
  --check work/bottle_check.png --target-height 850

# 2. Generate Indonesian VO + exact word timestamps
python .agents/skills/madina-scent-video/scripts/tts_transcribe.py \
  --text "<script>" --out-wav work/vo.wav --out-json work/words.json --voice Puck

# 3. Mix audio (calls audio_sfx.mix_audio inside your scene renderer)
#    plus char_rig.compute_mouth_env(audio_m4a, total_frames, fps=30) for real lip-sync!

# 4. Mandatory QA
python .agents/skills/madina-scent-video/scripts/qa_verify.py \
  --video videos/<slug>.mp4 --out-sheet work/contact_sheet.png --out-lipsync work/lipsync_strip.png
```

---

## Mode B: 3D Stylized Diorama Storybook Reels

Best for: relatable educational tips (e.g., cara semprot benar, nose blind & piramida aroma, jangan digosok, beli online zonk, 4 tipe aroma, EDP vs Extrait).

### Visual Standard
- Warm boutique oak/walnut shop interior, brass pendant lamps, soft amber bokeh, recurring matte-vinyl customer (navy cap, mustard knit) and shopkeeper (espresso apron, cream shirt).
- **Unique opening scene per video** (never reuse another video's opening shot).
- Generate stills with the built-in `image-generator` subagent (Nano Banana). Visually inspect every still for text typos before rendering.
- For infographic easel shots, render a crisp `600x720` card in Pillow and warp it cleanly onto the shopkeeper's easel using [easel_warp.py](./scripts/easel_warp.py).
- **Motion & transitions:** gentle Ken Burns (`1.00..1.045`), subtle floating golden particles, `0.65s` slide + dissolve + warm glow between shots, `0.35s` fade-in, `0.90s` fade-out to warm dark `(8,6,5)`, audio `afade`.
### Step-by-Step Commands (Mode B)
1. **Read** [diorama_prompts.md](./references/diorama_prompts.md) and attach the bundled stills in [resources/diorama/](./resources/diorama/) when calling `image-generator` for a **unique Shot 1 opening** (never reuse an earlier video's opening!).
2. **Generate VO + exact word timestamps** with [tts_transcribe.py](./scripts/tts_transcribe.py) (`--voice Puck`).
3. **Build Shot 2 easel card:** draw a crisp `600x720` infographic card and warp onto `resources/diorama/ref_shop_easel.jpg` via [easel_warp.py](./scripts/easel_warp.py).
4. **Mix calm audio:** call `audio_sfx.mix_audio(vo_wav, out_m4a, [], tempo=1.18)` (omit SFX if you want the serene boutique feel).
5. **Render the MP4** using [render_diorama.py](./scripts/render_diorama.py) with a JSON config:
   ```json
   {
     "audio": "work/final_audio.m4a",
     "words_json": "work/words.json",
     "logo_white": ".agents/skills/madina-scent-video/resources/logo_white.png",
     "out_mp4": "videos/madina-scent-topik.mp4",
     "tempo": 1.18,
     "top_badge": "MADINA SCENT PERFUME",
     "cta_badge": "TULIS JAWABANMU DI BAWAH",
     "cta_time": 26.5,
     "seed": 2026,
     "shots": [
       ["work/shot1_unique.jpg", 0.0, 6.2, [1.00, 1.045, 0.50, 0.50, 0.50, 0.49]],
       ["work/shot2_easel.jpg", 6.2, 16.0, [1.00, 1.045, 0.50, 0.50, 0.49, 0.49]],
       [".agents/skills/madina-scent-video/resources/diorama/ref_counter_tester.jpg", 16.0, 22.0, [1.00, 1.045, 0.50, 0.50, 0.49, 0.49]],
       [".agents/skills/madina-scent-video/resources/diorama/ref_duo_final.jpg", 22.0, 31.5, [1.04, 1.00, 0.50, 0.49, 0.50, 0.50]]
     ]
   }
   ```
   ```bash
   python .agents/skills/madina-scent-video/scripts/render_diorama.py --config work/diorama.json
   ```
6. **QA:** Run `qa_verify.py` (contact sheet only; ignore lip-sync strip for 3D stills).

---

## Using from Antigravity iOS (Remote Agents)

1. Commit and push `.agents/skills/madina-scent-video/` to the GitHub repo connected to Remote Agents (exclude `videos/` and `.env`).
2. Configure `GEMINI_API_KEY` (and optional `FISH_AUDIO_API_KEY`, `ELEVENLABS_API_KEY` for fallback) in **Settings > Environment** (never inside git).
3. Copy-paste either prompt in the **Antigravity iOS** composer:
   - **Mode A (2D Perfume Review):**
     `/madina-scent-video Mode A: review <Nama Parfum>, ambil notes dan rating dari Fragrantica, pakai foto botol asli, tema warna sesuai botol, Full HD 1080x1920 lip-sync, penutup TIM MANIS vs TIM SEGAR.`
   - **Mode B (3D Diorama Edukasi):**
     `/madina-scent-video Mode B: video edukasi <Topik Parfum>, opening unik, badge hitam-putih rata tengah, subtitle karaoke tanpa garis bawah, transisi halus + fade-out.`
4. Review the output MP4, `ffprobe` summary, and `contact_sheet.png` once the push notification arrives.

## Final Delivery Checklist

Before claiming done, verify and report:
1. Clickable MP4 link + exact `ffprobe` specs (`widthxheight`, `fps`, `codec`, `duration`, `size`).
2. Visual QA confirmation from `contact_sheet.png` (and `lipsync_strip.png` for Mode A).
3. Ready-to-paste IG Reels / WhatsApp Status caption (clean Indonesian, no em/en dashes, no promo slop).
4. Explicit honest note that audio was verified via `ffprobe` + transcript (not heard by ear) and any known risk/limitation.
