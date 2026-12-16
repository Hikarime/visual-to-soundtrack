"""Image handling and image + music -> MP4 rendering with FFmpeg, plus the attribution file."""

from __future__ import annotations

import io
import subprocess
import warnings
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 40_000_000  # about 8000 x 5000; larger images are refused before decoding
MAX_SIDE = 1920
MIN_SECONDS, MAX_SECONDS = 5, 45


class MediaError(ValueError):
    pass


def save_image(data: bytes, out_path: Path) -> tuple[bytes, str]:
    """Validate an uploaded image, fix its orientation, shrink it and store it as JPEG."""
    if len(data) > MAX_IMAGE_BYTES:
        raise MediaError("image is larger than 10 MB")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            img = Image.open(io.BytesIO(data))  # reads only the header
            if img.format not in ALLOWED_FORMATS:
                raise MediaError(f"unsupported image format {img.format}; use JPG, PNG or WebP")
            if img.width * img.height > MAX_PIXELS:
                raise MediaError("image has too many pixels (max about 40 megapixels)")
            img = ImageOps.exif_transpose(img).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombWarning, Image.DecompressionBombError) as e:
        raise MediaError("file is not a readable image") from e
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "JPEG", quality=90)
    return out_path.read_bytes(), "image/jpeg"


def render_video(image: Path, audio: Path, start_s: float, duration_s: float, out: Path) -> None:
    """Still image + music excerpt -> 1920x1080 H.264/AAC MP4 with short fades."""
    if not MIN_SECONDS <= duration_s <= MAX_SECONDS:
        raise MediaError(f"duration must be {MIN_SECONDS}-{MAX_SECONDS} seconds")
    fade = min(2.0, duration_s / 4)
    vf = ("scale=1920:1080:force_original_aspect_ratio=decrease,"
          "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=black,format=yuv420p")
    af = f"afade=t=in:st=0:d={fade:.2f},afade=t=out:st={duration_s - fade:.2f}:d={fade:.2f}"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-nostdin",
        "-loop", "1", "-framerate", "25", "-i", str(image),
        "-ss", f"{start_s:.2f}", "-t", f"{duration_s:.2f}", "-i", str(audio),
        "-vf", vf, "-af", af, "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-tune", "stillimage", "-preset", "veryfast", "-r", "25",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{duration_s:.2f}", "-movflags", "+faststart", str(out),
    ]
    out.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if result.returncode != 0 or not out.exists():
        raise MediaError(f"ffmpeg failed: {result.stderr.strip()[:300]}")


def attribution_text(track: dict, start_s: float, duration_s: float) -> str:
    lic = track["license"]
    return (
        "Visual-to-Soundtrack: music credits\n\n"
        f"{track['attribution']}\n\n"
        f"Title: {track['title']}\nArtist: {track['artist']}\nSource: {track['source_page']}\n"
        f"License: {lic['name']} ({lic['url']})\n"
        f"Changes: excerpt {start_s:.0f}s-{start_s + duration_s:.0f}s, synchronized with a still image, "
        "fade-in and fade-out added.\n\n"
        "Image: provided by the user.\n"
        "License checks in this app are an aid, not legal advice.\n"
    )
