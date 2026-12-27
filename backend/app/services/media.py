"""Image handling and image + music -> MP4 rendering with FFmpeg, plus the attribution file."""

from __future__ import annotations

import io
import logging
import shutil
import subprocess
import tempfile
import threading
import time
import warnings
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, UnidentifiedImageError

ALLOWED_FORMATS = {"JPEG", "MPO", "PNG", "WEBP"}  # MPO: a JPEG with extra pictures, as many phones save
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 52_000_000  # room for 50-megapixel phone photos; larger images are refused before decoding
TOO_MANY_PIXELS = "The image has too many pixels (the limit is about 50 megapixels). Choose a smaller one."
MAX_SIDE = 1920
MIN_SECONDS, MAX_SECONDS = 5, 45


log = logging.getLogger(__name__)


class MediaError(ValueError):
    pass


def _shrunk_rgb(img: Image.Image) -> Image.Image:
    """The picture in RGB, at most MAX_SIDE wide or high: transparent areas become white, and 16-bit grey is
    scaled down instead of clipped to white. Shrinking comes before the white background to save memory."""
    if img.mode.startswith("I"):
        img = Image.fromarray((np.asarray(img).clip(0, 65535) // 257).astype("uint8"))
    mode = "RGBA" if img.has_transparency_data else "RGB"
    if img.mode != mode:
        img = img.convert(mode)
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    if mode == "RGBA":
        img = Image.alpha_composite(Image.new("RGBA", img.size, "white"), img).convert("RGB")
    return img


def save_image(data: bytes, out_path: Path) -> tuple[bytes, str]:
    """Validate an uploaded image, fix its orientation, shrink it and store it as JPEG."""
    if len(data) > MAX_IMAGE_BYTES:
        raise MediaError("The image is larger than 10 MB. Choose a smaller one.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            img = Image.open(io.BytesIO(data))  # reads only the header
            if img.format not in ALLOWED_FORMATS:
                raise MediaError(f"{img.format} images are not supported. Use a JPG, PNG or WebP image.")
            if img.width * img.height > MAX_PIXELS:
                raise MediaError(TOO_MANY_PIXELS)
            ImageOps.exif_transpose(img, in_place=True)
            img = _shrunk_rgb(img)
    except (Image.DecompressionBombWarning, Image.DecompressionBombError) as e:
        raise MediaError(TOO_MANY_PIXELS) from e
    except (UnidentifiedImageError, OSError) as e:
        raise MediaError("This file could not be read as an image. Use a JPG, PNG or WebP image.") from e
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "JPEG", quality=90)
    return out_path.read_bytes(), "image/jpeg"


FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
WIDTH, HEIGHT, FPS = 1920, 1080, 25
ZOOM = 0.06  # slow push-in over the whole video (6 %)
LICENSE_LABELS = {"CC-BY-4.0": "CC BY 4.0", "CC-BY-NC-4.0": "CC BY-NC 4.0", "CC0-1.0": "CC0 1.0"}
PROBE_RETRY_S = 60.0
_drawtext = {"ok": False, "checked_at": float("-inf")}
_drawtext_lock = threading.Lock()


def _still(image: Path, out: Path) -> None:
    """The frame the video moves over: the whole image fitted into 16:9, on a blurred, darker copy of itself
    that fills the frame (instead of black bars)."""
    with Image.open(image) as src:
        img = src.convert("RGB")
    bg = ImageOps.fit(img, (WIDTH // 8, HEIGHT // 8)).filter(ImageFilter.GaussianBlur(4))
    bg = ImageEnhance.Brightness(bg.resize((WIDTH, HEIGHT), Image.BICUBIC)).enhance(0.55)
    fg = ImageOps.contain(img, (WIDTH, HEIGHT), Image.LANCZOS)
    bg.paste(fg, ((WIDTH - fg.width) // 2, (HEIGHT - fg.height) // 2))
    bg.save(out, "JPEG", quality=92)


def drawtext_supported() -> bool:
    """Whether this FFmpeg can draw text with both bundled fonts. The Docker image can; some Windows builds
    crash in their font setup, and then videos are rendered without the on-screen credit. A success is kept;
    a failure is probed again after a minute (it may have been a passing error). Callers that arrive while a
    probe runs wait for its answer."""
    with _drawtext_lock:
        if _drawtext["ok"] or time.monotonic() - _drawtext["checked_at"] < PROBE_RETRY_S:
            return _drawtext["ok"]
        try:
            with tempfile.TemporaryDirectory() as tmp:
                shutil.copy(FONTS / "InstrumentSerif-Italic.woff", Path(tmp) / "serif.woff")
                shutil.copy(FONTS / "InstrumentSans-Regular.woff", Path(tmp) / "sans.woff")
                (Path(tmp) / "t.txt").write_text("ok", encoding="utf-8")
                draw = "drawtext=fontfile={}:textfile=t.txt:expansion=none"
                r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=64x64:d=0.04",
                                    "-vf", draw.format("serif.woff") + "," + draw.format("sans.woff"),
                                    "-frames:v", "1", "probe.png"], capture_output=True, timeout=10, cwd=tmp)
                _drawtext["ok"] = r.returncode == 0 and (Path(tmp) / "probe.png").exists()
        except (OSError, subprocess.SubprocessError):  # missing fonts or FFmpeg, a crash or a timeout
            _drawtext["ok"] = False
        _drawtext["checked_at"] = time.monotonic()
        return _drawtext["ok"]


def _shade(out: Path) -> None:
    """The layer the end credit sits on: a light veil over the whole frame that deepens towards the bottom,
    so the text reads on bright images without turning dark images black."""
    alpha = Image.new("L", (1, HEIGHT))
    for y in range(HEIGHT):
        ramp = max(0.0, (y / HEIGHT - 0.35) / 0.65)
        alpha.putpixel((0, y), round(255 * (0.12 + 0.7 * ramp ** 1.1)))
    shade = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    shade.putalpha(alpha.resize((WIDTH, HEIGHT)))
    shade.save(out)


def credit_lines(track: dict) -> list[str]:
    """Title, then artist and licence, then source and licence link: the on-screen credit."""
    source = urlparse(track["source_page"]).netloc.removeprefix("www.")
    licence = track["license"]
    link = urlparse(licence["url"]).netloc + urlparse(licence["url"]).path.rstrip("/")
    return [track["title"], f"{track['artist']}  ·  {LICENSE_LABELS.get(licence['code'], licence['code'])}",
            f"{source}  ·  {link}"]


def credit_timing(duration_s: float) -> tuple[float, float]:
    """When the end credit starts, and how long the final fade to black lasts. The credit lasts at least 3 s,
    so even a 5-second video shows it at full strength for 1.6 s."""
    credit = min(4.0, max(3.0, duration_s * 0.35))
    return duration_s - credit, min(0.6, duration_s / 8)


def render_video(image: Path, audio: Path, start_s: float, duration_s: float, out: Path,
                 credit: list[str] | None = None) -> bool:
    """Still image + music excerpt -> 1920x1080 H.264/AAC MP4: slow zoom, fades in and out, and an end credit
    (title; artist and licence; source and licence link) over a shade that deepens towards the bottom.
    Returns whether the credit was drawn: False when this FFmpeg cannot draw text, or when drawing it failed
    and the video was rendered again without it."""
    if not MIN_SECONDS <= duration_s <= MAX_SECONDS:
        raise MediaError(f"duration must be {MIN_SECONDS}-{MAX_SECONDS} seconds")
    out.parent.mkdir(parents=True, exist_ok=True)
    if credit and not drawtext_supported():
        log.warning("this FFmpeg cannot draw text: rendering without the on-screen credit")
        credit = None
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        _still(image, work / "still.jpg")
        result = subprocess.run(_ffmpeg_command(work, audio, start_s, duration_s, out, credit),
                                capture_output=True, text=True, timeout=300, cwd=work)
        if result.returncode != 0 and credit:
            log.warning("rendering with the credit failed (%s); rendering without it", result.stderr.strip()[:200])
            credit = None
            result = subprocess.run(_ffmpeg_command(work, audio, start_s, duration_s, out, None),
                                    capture_output=True, text=True, timeout=300, cwd=work)
    if result.returncode != 0 or not out.exists():
        raise MediaError(f"ffmpeg failed: {result.stderr.strip()[:300]}")
    return bool(credit)


def _ffmpeg_command(work: Path, audio: Path, start_s: float, duration_s: float, out: Path,
                    credit: list[str] | None) -> list[str]:
    frames = round(duration_s * FPS)
    fade_in = min(1.0, duration_s / 6)
    credit_at, fade_out = credit_timing(duration_s)
    first = round(credit_at * FPS)  # the credit starts on a whole frame, so the shade covers every frame after it
    credit_at = first / FPS
    # A centred window that shrinks smoothly to 1/(1+ZOOM) of the frame; perspective interpolates between
    # pixels, so the push-in has no steps even when it is slow.
    edge = f"(1-1/(1+{ZOOM}*in/{frames}))/2"
    zoom = (f"perspective=x0='W*{edge}':y0='H*{edge}':x1='W*(1-{edge})':y1='H*{edge}'"
            f":x2='W*{edge}':y2='H*(1-{edge})':x3='W*(1-{edge})':y3='H*(1-{edge})':interpolation=cubic:eval=frame")
    inputs = ["-loop", "1", "-framerate", str(FPS), "-t", f"{duration_s:.2f}", "-i", "still.jpg",
              "-ss", f"{start_s:.2f}", "-t", f"{duration_s:.2f}", "-i", str(Path(audio).resolve())]
    chain = [f"[0:v]{zoom}[v0]"]
    last = "v0"
    if credit:
        _shade(work / "shade.png")
        # the shade is decoded only for the credit's few seconds, and joins at the credit's start
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{(frames - first) / FPS:.4f}", "-i", "shade.png"]
        chain.append(f"[2:v]format=rgba,fade=t=in:st=0:d=0.8:alpha=1,setpts=PTS+{first}/({FPS}*TB)[sh]")
        chain.append("[v0][sh]overlay=0:0:eof_action=pass[v1]")
        ramp = f"min(1,max(0,(t-{credit_at:.3f}-0.2)/0.6))"
        styles = [("serif.woff", 96, HEIGHT * 0.60, "white"), ("sans.woff", 38, HEIGHT * 0.60 + 128, "white"),
                  ("sans.woff", 26, HEIGHT * 0.60 + 186, "white@0.85")]
        shutil.copy(FONTS / "InstrumentSerif-Italic.woff", work / "serif.woff")
        shutil.copy(FONTS / "InstrumentSans-Regular.woff", work / "sans.woff")
        texts = []
        for i, (line, (font, size, y, color)) in enumerate(zip(credit, styles)):
            (work / f"line{i}.txt").write_text(line, encoding="utf-8")
            texts.append(f"drawtext=fontfile={font}:textfile=line{i}.txt:expansion=none:fontsize={size}"
                         f":fontcolor={color}:x=(w-tw)/2:y={y:.0f}:shadowcolor=black@0.5:shadowx=0:shadowy=2"
                         f":alpha='{ramp}':enable='gte(t,{credit_at:.3f})'")
        chain.append("[v1]" + ",".join(texts) + "[v2]")
        last = "v2"
    chain.append(f"[{last}]fade=t=in:st=0:d={fade_in:.2f},"
                 f"fade=t=out:st={duration_s - fade_out:.2f}:d={fade_out:.2f},format=yuv420p[out]")
    audio_out = max(fade_out, 1.5)
    af = f"afade=t=in:st=0:d={fade_in:.2f},afade=t=out:st={duration_s - audio_out:.2f}:d={audio_out:.2f}"
    return ["ffmpeg", "-y", "-loglevel", "error", "-nostdin", *inputs,
            "-filter_complex", ";".join(chain), "-af", af, "-map", "[out]", "-map", "1:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-t", f"{duration_s:.2f}", "-movflags", "+faststart",
            str(Path(out).resolve())]


def export_files(folder: Path, export_id: str | None) -> tuple[Path, Path]:
    """The video and credits file of one export (records without an id use the plain names)."""
    part = f".{export_id}" if export_id else ""
    return folder / f"video{part}.mp4", folder / f"attribution{part}.txt"


def remove_files(paths: tuple[Path, ...]) -> None:
    for path in paths:
        try:
            path.unlink(missing_ok=True)
        except OSError as e:  # e.g. still being downloaded on Windows; a leftover file is harmless
            log.warning("could not remove %s: %s", path.name, e)


def attribution_text(track: dict, start_s: float, duration_s: float, on_screen: bool = True,
                     image_credit: str = "") -> str:
    lic = track["license"]
    return (
        "Visual-to-Soundtrack: credits\n\n"
        f"{track['attribution']}\n\n"
        f"Title: {track['title']}\nArtist: {track['artist']}\nSource: {track['source_page']}\n"
        f"License: {lic['name']} ({lic['url']})\n"
        f"Changes: excerpt {start_s:.0f}s-{start_s + duration_s:.0f}s, synchronized with a still image, "
        "fade-in and fade-out added" + ("; the video shows this credit at the end" if on_screen else "") + ".\n"
        + ("" if on_screen else "The video has no on-screen credit: publish this credit with it.\n") + "\n"
        + (f"Image: {image_credit}\nImage changes: fitted to the video frame, slow push-in, fades.\n" if image_credit
           else "Image: provided by the user; add its credit here if its license asks for one.\n") +
        "License checks in this app are an aid, not legal advice.\n"
    )
