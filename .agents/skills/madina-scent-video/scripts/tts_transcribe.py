"""Portable Gemini TTS + exact word-timestamp transcription helper for Madina Scent videos."""
import argparse
import base64
import json
import os
import subprocess
import urllib.error
import urllib.request

BASE = "https://generativelanguage.googleapis.com/v1beta"


def api_req(path, payload, timeout=120):
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY environment variable is not set.")
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"x-goog-api-key": key.strip(), "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} on {path}: {e.read().decode('utf-8', errors='replace')[:500]}")


def extract_media(resp, kind):
    for st in resp.get("steps", []):
        if st.get("type") == "model_output":
            for c in st.get("content", []):
                if c.get("type") == kind and c.get("data"):
                    return c
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--out-wav", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--voice", default="Puck")
    ap.add_argument("--style", default="lively, friendly, warm young Indonesian creator doing a clear fragrance review reel, natural pace, slight smile, NOT newsreader")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out_wav)), exist_ok=True)
    last_err = None
    for mdl in ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"):
        try:
            res = api_req("/interactions", {
                "model": mdl,
                "input": [{"type": "user_input", "content": [{"type": "text", "text": args.text, "annotations": [{"type": "speech_metadata", "style": args.style}]}]}],
                "response_format": {"type": "audio"},
                "generation_config": {"speech_config": [{"voice": args.voice}]},
                "store": False,
            })
            aud = extract_media(res, "audio")
            if not aud:
                raise RuntimeError(f"No audio returned by {mdl}")
            with open(args.out_wav, "wb") as f:
                f.write(base64.b64decode(aud["data"]))
            print(f"TTS_MODEL={mdl}")
            last_err = None
            break
        except Exception as e:
            print(f"SKIP {mdl}: {e}")
            last_err = e
    if last_err is not None:
        raise last_err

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
