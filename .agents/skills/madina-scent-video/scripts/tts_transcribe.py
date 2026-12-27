"""Portable TTS (Gemini -> Fish Audio -> ElevenLabs) + word-timestamp transcription helper for Madina Scent videos."""
import argparse
import base64
import json
import os
import subprocess
import urllib.error
import urllib.request

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
FISH_URL = "https://api.fish.audio/v1/tts"
ELEVEN_BASE = "https://api.elevenlabs.io/v1"
DEFAULT_ELEVEN_VOICE = "CwhRBWXzGAHq8TQ4Fs17"  # Roger


def api_req(path, payload, timeout=120):
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY environment variable is not set.")
    req = urllib.request.Request(
        f"{GEMINI_BASE}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"x-goog-api-key": key.strip(), "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} on {path}: {e.read().decode('utf-8', errors='replace')[:500]}")


def mp3_to_wav(mp3_path, wav_path):
    log_path = f"{wav_path}.ffmpeg.log"
    with open(log_path, "wb") as log:
        rc = subprocess.run(
            ["ffmpeg", "-y", "-i", mp3_path, "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", wav_path],
            stdout=log,
            stderr=log,
        ).returncode
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed converting MP3 to WAV (see {log_path})")


def post_binary(url, headers, payload, timeout=120):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} on {url}: {e.read().decode('utf-8', errors='replace')[:500]}")


def extract_media(resp, kind):
    for st in resp.get("steps", []):
        if st.get("type") == "model_output":
            for c in st.get("content", []):
                if c.get("type") == kind and c.get("data"):
                    return c
    return None


def try_gemini_tts(text, voice, style, out_wav):
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        raise RuntimeError("GEMINI_API_KEY not set")
    last_err = None
    for mdl in ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"):
        try:
            res = api_req("/interactions", {
                "model": mdl,
                "input": [{"type": "user_input", "content": [{"type": "text", "text": text, "annotations": [{"type": "speech_metadata", "style": style}]}]}],
                "response_format": {"type": "audio"},
                "generation_config": {"speech_config": [{"voice": voice}]},
                "store": False,
            })
            aud = extract_media(res, "audio")
            if not aud:
                raise RuntimeError(f"No audio returned by {mdl}")
            with open(out_wav, "wb") as f:
                f.write(base64.b64decode(aud["data"]))
            return ("gemini", mdl)
        except Exception as e:
            print(f"SKIP gemini/{mdl}: {e}")
            last_err = e
    raise last_err


def try_fish_tts(text, out_wav, reference_id=None, models=None):
    key = os.environ.get("FISH_AUDIO_API_KEY")
    if not key:
        raise RuntimeError("FISH_AUDIO_API_KEY not set")
    ref = reference_id or os.environ.get("FISH_AUDIO_REFERENCE_ID")
    env_mdl = os.environ.get("FISH_AUDIO_MODEL")
    candidates = models or ((env_mdl,) if env_mdl else ("s3-pro-free", "s2.1-pro-free"))
    body = {"text": text, "format": "mp3", "normalize": True}
    if ref:
        body["reference_id"] = ref.strip()
    mp3_path = f"{out_wav}.fish.mp3"
    last_err = None
    for mdl in candidates:
        try:
            audio = post_binary(
                FISH_URL,
                {
                    "Authorization": f"Bearer {key.strip()}",
                    "Content-Type": "application/json",
                    "model": mdl,
                },
                body,
            )
            if not audio:
                raise RuntimeError(f"Empty audio returned by fish/{mdl}")
            with open(mp3_path, "wb") as f:
                f.write(audio)
            mp3_to_wav(mp3_path, out_wav)
            return ("fish_audio", mdl)
        except Exception as e:
            print(f"SKIP fish_audio/{mdl}: {e}")
            last_err = e
        finally:
            if os.path.exists(mp3_path):
                os.remove(mp3_path)
    raise last_err


def try_elevenlabs_tts(text, out_wav, voice_id=None, model_id=None):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("ELEVENLABS_API_KEY not set")
    vid = (voice_id or os.environ.get("ELEVENLABS_VOICE_ID") or DEFAULT_ELEVEN_VOICE).strip()
    mdl = (model_id or os.environ.get("ELEVENLABS_MODEL") or "eleven_multilingual_v2").strip()
    url = f"{ELEVEN_BASE}/text-to-speech/{vid}?output_format=mp3_44100_128"
    mp3_path = f"{out_wav}.eleven.mp3"
    try:
        audio = post_binary(
            url,
            {
                "xi-api-key": key.strip(),
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
            {
                "text": text,
                "model_id": mdl,
                "voice_settings": {"stability": 0.45, "similarity_boost": 0.78, "style": 0.25},
            },
        )
        if not audio:
            raise RuntimeError(f"Empty audio returned by elevenlabs/{mdl}")
        with open(mp3_path, "wb") as f:
            f.write(audio)
        mp3_to_wav(mp3_path, out_wav)
        return ("elevenlabs", f"{mdl}:{vid}")
    finally:
        if os.path.exists(mp3_path):
            os.remove(mp3_path)


def synthesize_with_fallback(text, out_wav, voice="Puck", style="", fish_voice=None, eleven_voice=None, provider="auto"):
    """Synthesize speech using default priority: Google Gemini -> Fish Audio -> ElevenLabs."""
    order = (
        ("gemini", "fish_audio", "elevenlabs")
        if provider == "auto"
        else (provider,)
    )
    errors = []
    for name in order:
        try:
            if name == "gemini":
                return try_gemini_tts(text, voice, style, out_wav)
            if name == "fish_audio":
                return try_fish_tts(text, out_wav, reference_id=fish_voice)
            if name == "elevenlabs":
                return try_elevenlabs_tts(text, out_wav, voice_id=eleven_voice)
            raise RuntimeError(f"Unknown TTS provider: {name}")
        except Exception as e:
            print(f"FALLBACK after {name}: {e}")
            errors.append(f"{name}: {e}")
    raise RuntimeError("All TTS providers failed: " + " | ".join(errors))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--out-wav", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--voice", default="Puck", help="Gemini voice name")
    ap.add_argument("--style", default="lively, friendly, warm young Indonesian creator doing a clear fragrance review reel, natural pace, slight smile, NOT newsreader")
    ap.add_argument("--fish-voice", default=None, help="Optional Fish Audio reference_id")
    ap.add_argument("--eleven-voice", default=None, help="Optional ElevenLabs voice_id")
    ap.add_argument("--provider", choices=("auto", "gemini", "fish_audio", "elevenlabs"), default="auto")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out_wav)), exist_ok=True)
    prov, mdl = synthesize_with_fallback(
        args.text,
        args.out_wav,
        voice=args.voice,
        style=args.style,
        fish_voice=args.fish_voice,
        eleven_voice=args.eleven_voice,
        provider=args.provider,
    )
    print(f"TTS_PROVIDER={prov}")
    print(f"TTS_MODEL={mdl}")

    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", args.out_wav,
    ]).decode().strip())
    with open(args.out_wav, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    tr = api_req("/interactions", {
        "model": "gemini-transcribe-1",
        "input": [{"type": "user_input", "content": [{"type": "audio", "data": b64, "mime_type": "audio/wav"}]}],
        "response_format": {"type": "text"},
        "generation_config": {"transcription_config": {"mode": {"type": "verbatim", "timestamp_granularities": ["word"]}}},
        "store": False,
    })
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(tr, f, indent=2, ensure_ascii=False)
    anns = [a for st in tr.get("steps", []) for c in st.get("content", []) if c.get("type") == "text" for a in c.get("annotations", [])]
    txt = "".join(c.get("text", "") for st in tr.get("steps", []) for c in st.get("content", []) if c.get("type") == "text")
    print(f"VO_OK DUR={dur:.2f}s WORDS={len(anns)}")
    print(f"TEXT={txt}")


if __name__ == "__main__":
    main()
