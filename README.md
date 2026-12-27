# Madina Scent Video Skill

Skill Antigravity untuk membuat video vertikal `9:16` (Instagram Reels & WhatsApp Status) bagi **Madina Scent Perfume**, siap dipakai di desktop CLI maupun **Antigravity iOS (Remote Agents)**.

## Struktur Repo

- `.agents/skills/madina-scent-video/SKILL.md` — panduan lengkap Mode A (2D Full HD `1080x1920` motion graphics + lip-sync) dan Mode B (3D matte-vinyl diorama edukasi).
- `.agents/skills/madina-scent-video/scripts/` — helper Python lintas OS (`tts_transcribe.py`, `audio_sfx.py`, `char_rig.py`, `themes_fx.py`, `cutout_bottle.py`, `easel_warp.py`, `render_diorama.py`, `qa_verify.py`).
- `.agents/skills/madina-scent-video/resources/` — aset logo resmi (`logo_white.png`, `logo_gold.png`) dan 4 gambar referensi 3D diorama (`diorama/*.jpg`) agar karakter & interior toko selalu konsisten.
- `.agents/skills/madina-scent-video/references/` — `diorama_prompts.md` (prompt library 3D diorama + ide opening unik) dan `troubleshooting.md` (daftar masalah umum & solusinya).

## Setup (Antigravity iOS / Remote Agents)

1. Hubungkan repo ini ke Remote Agent.
2. Tambahkan `GEMINI_API_KEY` (default TTS + timestamp kata) di **Settings > Environment**, plus opsional `FISH_AUDIO_API_KEY` (fallback 2) dan `ELEVENLABS_API_KEY` (fallback 3). Jangan simpan key di repo.
3. Pastikan environment memiliki `ffmpeg`, `ffprobe`, font Linux (`fonts-dejavu-core` atau `fonts-liberation`), dan paket Python:
   ```bash
   pip install -r requirements.txt
   ```

## Contoh Prompt di Antigravity iOS

- **Mode A (Review Parfum 2D Full HD + Lip-Sync):**
  ```text
  /madina-scent-video Mode A: review <Nama Parfum>, ambil notes dan rating dari Fragrantica, pakai foto botol asli, tema warna sesuai botol, Full HD 1080x1920 lip-sync, penutup TIM MANIS vs TIM SEGAR.
  ```
- **Mode B (Edukasi 3D Diorama):**
  ```text
  /madina-scent-video Mode B: video edukasi <Topik Parfum>, opening unik, badge hitam-putih rata tengah, subtitle karaoke tanpa garis bawah, transisi halus + fade-out.
  ```
