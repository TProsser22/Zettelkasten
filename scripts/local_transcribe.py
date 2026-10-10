"""Local Zettelkasten card transcription via LM Studio (Qwen2.5-VL-7B).

Batch-transcribes rendered card-scan images through a locally running LM Studio
server instead of Claude vision, to save tokens on bulk OCR/HTR work.

Requires: LM Studio running with qwen/qwen2.5-vl-7b loaded and its local
server started (http://localhost:1234/v1). Start with:
    "C:\\Users\\Tim Prosser\\.lmstudio\\bin\\lms.exe" server start

Usage:
    python local_transcribe.py <output_dir> <source_dir> [<source_dir> ...]

Each source_dir is scanned (non-recursive) for .png/.jpg/.jpeg files. One
output .md file per source image is written to output_dir, named
"<sourcefolder>__<imagestem>.md", containing the raw model response
(ADDRESS/TITLE/TYPE/LINKS/SOURCE/CONTENT fields — see SYSTEM_PROMPT).
Already-transcribed images (output file exists and is non-empty) are skipped,
so the script is safe to re-run after an interruption.
"""

import base64
import os
import sys
import time
import requests

API_URL = "http://localhost:1234/v1/chat/completions"
MODEL = "qwen/qwen2.5-vl-7b"

SYSTEM_PROMPT = """You are an expert transcriber of handwritten Antinet Zettelkasten index cards (Tim's personal note system).

Addressing scheme: numeric-alpha, e.g. 2304, 2304.3.2, 2304.3.2a, 2334.25.25c, 5319.4.12(a-k). Do NOT interpret these as math/division/dates -- transcribe exactly as written, dots and letters included.

For the card in the image, output ONLY this exact structure, nothing else:

ADDRESS: <the address as written on the card, or UNREADABLE if none visible>
TITLE: <the card's title/heading if any>
TYPE: <Main | Continuation | Branch | Reference | Divider | Unknown>
LINKS: <any "see also" cross-references written on the card, comma separated, or NONE>
SOURCE: <author/book/page citation written on the card, or NONE>
CONTENT:
<the full body text of the card, transcribed verbatim. Use [illegible] for any word/phrase you cannot read with confidence. Do not paraphrase or summarize. If the card is blank or a plain divider/tab with no body text, write NONE.>
"""


def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def transcribe(image_path, retries=2):
    ext = os.path.splitext(image_path)[1].lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    b64 = encode_image(image_path)
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Transcribe this card."},
                    {"type": "image_url", "image_url": {"url": f"data:image/{mime};base64,{b64}"}},
                ],
            },
        ],
        "temperature": 0.1,
        "max_tokens": 1200,
    }
    last_err = None
    for attempt in range(retries + 1):
        try:
            resp = requests.post(API_URL, json=payload, timeout=120)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            last_err = e
            time.sleep(2)
    raise RuntimeError(f"failed after {retries+1} attempts: {last_err}")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    output_dir = sys.argv[1]
    source_dirs = sys.argv[2:]
    os.makedirs(output_dir, exist_ok=True)

    images = []
    for src in source_dirs:
        folder_tag = os.path.basename(os.path.normpath(src))
        for fname in sorted(os.listdir(src)):
            if fname.lower().endswith((".png", ".jpg", ".jpeg")):
                images.append((src, folder_tag, fname))

    print(f"Found {len(images)} images across {len(source_dirs)} folder(s).")

    done = 0
    skipped = 0
    failed = 0
    for src, folder_tag, fname in images:
        stem = os.path.splitext(fname)[0]
        out_path = os.path.join(output_dir, f"{folder_tag}__{stem}.md")
        if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
            skipped += 1
            continue
        img_path = os.path.join(src, fname)
        try:
            text = transcribe(img_path)
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(text)
            done += 1
            if done % 20 == 0:
                print(f"  ...{done} transcribed, {skipped} skipped, {failed} failed so far")
        except Exception as e:
            failed += 1
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(f"ADDRESS: ERROR\nTITLE: TRANSCRIPTION FAILED\nTYPE: Unknown\nLINKS: NONE\nSOURCE: NONE\nCONTENT:\n[script error: {e}]\n")
            print(f"  FAILED: {folder_tag}/{fname}: {e}")

    print(f"Done. Transcribed: {done}, skipped (already done): {skipped}, failed: {failed}, total: {len(images)}")


if __name__ == "__main__":
    main()
