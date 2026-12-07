"""M0 check: can the Gemini API do the three things the project needs?

1. Image understanding (vision)
2. Tool / function calling
3. Text embeddings

Reads GEMINI_API_KEY (and optional GEMINI_MODEL / GEMINI_EMBEDDING_MODEL) from .env.
Run:  .venv\\Scripts\\python.exe scripts\\m0_check_gemini.py
"""

from __future__ import annotations

import io
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image, ImageDraw


def pick_models(client: genai.Client) -> tuple[str, str]:
    """Use .env overrides, otherwise pick a Flash chat model and an embedding model."""
    chat = os.getenv("GEMINI_MODEL") or ""
    embed = os.getenv("GEMINI_EMBEDDING_MODEL") or ""
    if chat and embed:
        return chat, embed

    gen, emb = [], []
    for m in client.models.list():
        actions = m.supported_actions or []
        name = m.name.removeprefix("models/")
        if "generateContent" in actions:
            gen.append(name)
        if "embedContent" in actions:
            emb.append(name)

    print(f"Models with generateContent: {len(gen)}; with embedContent: {len(emb)}")
    flash = sorted(
        n for n in gen
        if "flash" in n and not any(x in n for x in ("lite", "image", "tts", "live", "audio", "preview", "exp"))
    )
    chat = chat or (flash[-1] if flash else (gen[0] if gen else ""))
    embed = embed or next((n for n in emb if "embedding" in n), emb[0] if emb else "")
    print("Flash candidates:", flash)
    print("Embedding candidates:", emb)
    return chat, embed


def make_test_image() -> bytes:
    """A simple 'sunset' picture: orange sky gradient, dark sea, yellow sun."""
    img = Image.new("RGB", (512, 320))
    draw = ImageDraw.Draw(img)
    for y in range(200):
        draw.line([(0, y), (512, y)], fill=(255, 120 + y // 4, 40 + y // 5))
    draw.rectangle([0, 200, 512, 320], fill=(20, 40, 80))
    draw.ellipse([216, 140, 296, 220], fill=(255, 220, 80))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def check_vision(client: genai.Client, model: str) -> bool:
    resp = client.models.generate_content(
        model=model,
        contents=[
            types.Part.from_bytes(data=make_test_image(), mime_type="image/jpeg"),
            "Describe this picture's scene and mood in one sentence.",
        ],
    )
    print("  vision reply:", (resp.text or "").strip()[:200])
    return bool(resp.text)


def check_tools(client: genai.Client, model: str) -> bool:
    tool = types.Tool(function_declarations=[
        types.FunctionDeclaration(
            name="recommend_music",
            description="Recommend music for a target emotion (valence and arousal in [-1, 1]).",
            parameters={
                "type": "object",
                "properties": {
                    "target_valence": {"type": "number"},
                    "target_arousal": {"type": "number"},
                },
                "required": ["target_valence", "target_arousal"],
            },
        )
    ])
    resp = client.models.generate_content(
        model=model,
        contents="Find calm, slightly sad background music for my photo.",
        config=types.GenerateContentConfig(
            tools=[tool],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        ),
    )
    calls = resp.function_calls or []
    for c in calls:
        print(f"  tool call: {c.name}({dict(c.args or {})})")
    return any(c.name == "recommend_music" for c in calls)


def check_embedding(client: genai.Client, model: str) -> bool:
    resp = client.models.embed_content(
        model=model,
        contents=["Can I use CC BY-NC music in a commercial video?"],
    )
    vec = resp.embeddings[0].values if resp.embeddings else []
    print(f"  embedding dimension: {len(vec)}")
    return len(vec) > 0


def main() -> int:
    load_dotenv()
    if not os.getenv("GEMINI_API_KEY"):
        print("GEMINI_API_KEY is not set. Copy .env.example to .env and add your key.")
        return 1

    client = genai.Client()  # reads GEMINI_API_KEY from the environment
    chat_model, embed_model = pick_models(client)
    print(f"\nUsing chat model: {chat_model}\nUsing embedding model: {embed_model}\n")

    results = {}
    for label, fn, model in (
        ("vision", check_vision, chat_model),
        ("tool calling", check_tools, chat_model),
        ("embedding", check_embedding, embed_model),
    ):
        print(f"[{label}]")
        try:
            results[label] = fn(client, model)
        except Exception as e:  # report and continue with the other checks
            print(f"  ERROR: {type(e).__name__}: {e}")
            results[label] = False

    print("\nSummary:")
    for label, ok in results.items():
        print(f"  {label:<13} {'PASS' if ok else 'FAIL'}")
    return 0 if all(results.values()) else 2


if __name__ == "__main__":
    sys.exit(main())
