#!/usr/bin/env python3
"""Render the template-14 burgundy writing-animation invitation video for any couple.

Everything visual is FIXED (layout, Aref Ruqaa font, burgundy wine-red ink,
positions, writing timings). Only the words change, and they come from a
JSON config file. The text is composited over your own text-free base
video (burgundy envelope opens -> blank floral card -> envelope closes);
the base footage, resolution, fps and audio are preserved.

Example:
    python3 render_video.py --config config.example.json \
        --base /path/to/text-free-base.mp4 \
        --out  /path/to/couple-video.mp4

Requirements: ffmpeg + ffprobe on PATH, Python 3 with Pillow and numpy.
The Aref Ruqaa font is downloaded once from Google Fonts and cached in
~/.cache/nova-wedding/fonts (override with --font /path/to/font.ttf).
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import urllib.request

INK = (122, 31, 43)  # burgundy wine red #7a1f2b
FONT_URLS = {
    "regular": "https://github.com/google/fonts/raw/main/ofl/arefruqaa/ArefRuqaa-Regular.ttf",
    "bold": "https://github.com/google/fonts/raw/main/ofl/arefruqaa/ArefRuqaa-Bold.ttf",
    # Elegant italic serif for the decorative "&" between the names.
    "ampersand": "https://github.com/google/fonts/raw/main/ofl/playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf",
}

# Fixed page-1 writing timings (start, duration) in seconds.
# Fitted to the edited burgundy base: envelope open by ~3s, flowers
# settled by ~5s, calm empty hold, flaps close from ~25s.
PAGE1 = [
    ("basmala", 4.20, 1.50),
    ("invite_line_1", 6.00, 0.80),
    ("invite_line_2", 7.10, 1.10),
    ("groom", 8.60, 1.10),
    ("bride", 10.10, 0.85),
    ("warm_line_1", 11.20, 1.25),
    ("warm_line_2", 12.20, 1.25),
]
PAGE1_FADE = (15.0, 15.8)      # page-1 text fades out
# Calmer page 2: the four detail cells write in one after another over
# ~2.7s total, then hold for reading, then fade before the envelope closes.
PAGE2_START = 15.8
PAGE2_CELL_DURATION = 1.10
PAGE2_CELL_STAGGER = 0.45
PAGE2_FADE = (23.0, 24.2)

DEFAULTS = {
    "basmala": "بِسْمِ اللهِ الرَّحْمٰنِ الرَّحِيمِ",
    "invite_line_1": "بكل حب وفرح",
    "invite_line_2": "نتشرف بدعوتكم لمشاركتنا فرحة زفاف",
    "warm_line_1": "بحضوركم تكتمل فرحتنا",
    "warm_line_2": "وبمشاركتكم تحلو أجمل لحظاتنا",
    "duration_seconds": 30,
    "ampersand": True,
}
REQUIRED = ["groom", "bride", "time_label", "date_lines", "rsvp_label", "venue_lines"]


def die(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def ensure_font(explicit=None):
    if explicit:
        if not os.path.isfile(explicit):
            die(f"font file not found: {explicit}")
        return explicit, explicit, explicit
    cache = os.path.expanduser("~/.cache/nova-wedding/fonts")
    os.makedirs(cache, exist_ok=True)
    paths = {}
    for weight, url in FONT_URLS.items():
        path = os.path.join(cache, f"{weight}.ttf")
        if not os.path.isfile(path) or os.path.getsize(path) < 10000:
            print(f"downloading Aref Ruqaa ({weight}) font...")
            try:
                urllib.request.urlretrieve(url, path)
            except Exception as exc:  # noqa: BLE001
                die(f"could not download the Aref Ruqaa font ({exc}). "
                    "Check your connection or pass --font /path/to/ArefRuqaa.ttf")
        paths[weight] = path
    return paths["regular"], paths["bold"], paths["ampersand"]


def load_config(path):
    if not os.path.isfile(path):
        die(f"config file not found: {path}")
    try:
        with open(path, encoding="utf-8") as fh:
            config = json.load(fh)
    except json.JSONDecodeError as exc:
        die(f"config is not valid JSON: {exc}")
    for key in REQUIRED:
        if key not in config or config[key] in ("", [], None):
            die(f"config is missing required field: {key}")
    for key, value in DEFAULTS.items():
        config.setdefault(key, value)
    for key in ("date_lines", "venue_lines"):
        if isinstance(config[key], str):
            config[key] = [config[key]]
    return config


def probe(base):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate",
         "-show_entries", "format=duration", "-of", "json", base],
        capture_output=True, text=True)
    if out.returncode != 0:
        die(f"ffprobe could not read the base video: {out.stderr.strip()}")
    data = json.loads(out.stdout)
    stream = data["streams"][0]
    audio = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0",
         "-show_entries", "stream=index", "-of", "csv=p=0", base],
        capture_output=True, text=True)
    has_audio = bool(audio.stdout.strip())
    num, den = stream["r_frame_rate"].split("/")
    return stream["width"], stream["height"], float(num) / float(den), float(data["format"]["duration"]), has_audio


class Layer:
    """A pre-rendered RGBA text/icon layer with its top-left position."""

    def __init__(self, image, x, y):
        self.image = image
        self.x = x
        self.y = y


def text_layer(draw_text, font_path, size, cx, cy, max_width, bold=False):
    """Render one centred Arabic line, auto-shrinking to fit max_width."""
    from PIL import Image, ImageDraw, ImageFont

    while size > 18:
        font = ImageFont.truetype(font_path, size)
        probe_img = Image.new("RGBA", (10, 10))
        bbox = ImageDraw.Draw(probe_img).textbbox((0, 0), draw_text, font=font, direction="rtl")
        if bbox[2] - bbox[0] <= max_width:
            break
        size -= 4
    pad = 30
    width = (bbox[2] - bbox[0]) + pad * 2
    height = (bbox[3] - bbox[1]) + pad * 2
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(img).text(
        (pad - bbox[0], pad - bbox[1]), draw_text, font=font,
        fill=INK + (255,), direction="rtl")
    return Layer(img, int(cx - width / 2), int(cy - height / 2))


def icon_layer(kind, cx, cy, scale=1.0):
    """Thin burgundy line icon: clock, calendar, envelope or pin."""
    from PIL import Image, ImageDraw

    s = int(110 * scale)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = INK + (255,)
    w = max(3, int(4 * scale))
    m = s * 0.18
    if kind == "clock":
        d.ellipse([m, m, s - m, s - m], outline=ink, width=w)
        d.line([s / 2, s / 2, s / 2, s * 0.30], fill=ink, width=w)
        d.line([s / 2, s / 2, s * 0.66, s * 0.58], fill=ink, width=w)
    elif kind == "calendar":
        d.rounded_rectangle([m, s * 0.24, s - m, s - m], radius=8, outline=ink, width=w)
        d.line([m, s * 0.42, s - m, s * 0.42], fill=ink, width=w)
        for fx in (0.34, 0.5, 0.66):
            d.line([s * fx, s * 0.16, s * fx, s * 0.30], fill=ink, width=w)
    elif kind == "envelope":
        d.rounded_rectangle([s * 0.12, s * 0.28, s * 0.88, s * 0.74], radius=6, outline=ink, width=w)
        d.line([s * 0.12, s * 0.30, s / 2, s * 0.56], fill=ink, width=w)
        d.line([s * 0.88, s * 0.30, s / 2, s * 0.56], fill=ink, width=w)
    elif kind == "pin":
        d.ellipse([s * 0.30, s * 0.14, s * 0.70, s * 0.54], outline=ink, width=w)
        d.line([s * 0.34, s * 0.46, s / 2, s * 0.86], fill=ink, width=w)
        d.line([s * 0.66, s * 0.46, s / 2, s * 0.86], fill=ink, width=w)
        d.ellipse([s * 0.44, s * 0.28, s * 0.56, s * 0.40], outline=ink, width=w)
    return Layer(img, int(cx - s / 2), int(cy - s / 2))


def build_layers(config, regular, bold, ampersand_font, width, height, page2_start=PAGE2_START):
    """Fixed layout, scaled from the 1080x1920 reference frame."""
    sx, sy = width / 1080.0, height / 1920.0
    s = min(sx, sy)
    cx = width / 2

    page1 = []
    # Inside the burgundy border and above the floral border/glow.
    specs = {
        "basmala": (54, 300, 820, False),
        "invite_line_1": (48, 450, 760, False),
        "invite_line_2": (48, 540, 860, False),
        "groom": (165, 720, 860, True),
        "bride": (165, 920, 860, True),
        "warm_line_1": (48, 1100, 820, False),
        "warm_line_2": (48, 1190, 860, False),
    }
    for key, start, duration in PAGE1:
        size, y, max_w, is_bold = specs[key]
        layer = text_layer(config[key], bold if is_bold else regular,
                           int(size * s), cx, y * sy, max_w * sx)
        page1.append((layer, start, duration, "sweep"))
        if key == "groom" and config.get("ampersand", True):
            # Decorative "&" centred between the stacked names; fades in
            # after the groom's name is written, before the bride's.
            amp = text_layer("&", ampersand_font, int(125 * s), cx, 830 * sy, 300 * sx)
            page1.append((amp, 9.75, 0.35, "fade"))

    # Page 2 grid: RTL order — time top-right, date top-left,
    # RSVP bottom-right, venue bottom-left.
    cells = [
        ("clock", ["الساعة", config["time_label"]], 745, 500),
        ("calendar", ["التاريخ"] + list(config["date_lines"]), 335, 500),
        ("envelope", ["تأكيد الحضور", config["rsvp_label"]], 745, 890),
        ("pin", ["المكان"] + list(config["venue_lines"]), 335, 890),
    ]
    page2 = []
    for index, (icon, lines, cell_x, cell_y) in enumerate(cells):
        layers = [icon_layer(icon, cell_x * sx, (cell_y - 95) * sy, s)]
        for i, line in enumerate(lines):
            size = 52 if i == 0 else 46
            layers.append(text_layer(line, regular, int(size * s),
                                     cell_x * sx, (cell_y + i * 78) * sy, 430 * sx))
        start = page2_start + index * PAGE2_CELL_STAGGER
        page2.append((layers, start, PAGE2_CELL_DURATION))
    return page1, page2


def swept_layer(layer, progress, fade=1.0):
    """Right-to-left soft-edge mask sweep (handwriting draw-on), cached."""
    from PIL import Image, ImageChops

    if not hasattr(layer, "cache"):
        layer.cache = {}
    key = (round(progress, 2), round(fade, 2))
    if key in layer.cache:
        return layer.cache[key]
    img = layer.image.copy()
    w, h = img.size
    if progress < 1.0:
        edge = w - progress * (w + 90) + 45  # pen tip travels right -> left
        gradient = Image.linear_gradient("L").resize((w, 1))
        # Build the sweep mask: 0 left of the pen, 255 right of it.
        import numpy as np

        xs = np.arange(w, dtype=np.float32)
        mask = (np.clip((xs - edge) / 70.0 + 0.5, 0.0, 1.0) * 255).astype("uint8")
        mask_img = Image.fromarray(np.tile(mask, (h, 1)), "L")
        img.putalpha(ImageChops.multiply(img.split()[3], mask_img))
    if fade < 1.0:
        img.putalpha(img.split()[3].point(lambda a: int(a * fade)))
    if len(layer.cache) < 400:
        layer.cache[key] = img
    return img


def composite(frame_img, layer, progress, fade=1.0):
    frame_img.alpha_composite(swept_layer(layer, progress, fade), (layer.x, layer.y))
    return frame_img


def fade_factor(t, fade_range, entering=False):
    start, end = fade_range
    if entering:
        return min(1.0, max(0.0, (t - start) / (end - start)))
    return min(1.0, max(0.0, (end - t) / (end - start)))


# Calm reading-hold segments in the base footage. Extending the video
# slow-motions these two segments (petals keep drifting, nothing freezes)
# instead of slowing the envelope or the writing.
HOLD_A = (13.45, 15.0)    # page 1 complete, before it fades
HOLD_B = (18.25, 23.0)    # page 2 details complete, before they fade


def extend_base(base, target, duration, fps, has_audio):
    """Return (path, extra_a, extra_b): a temp copy of the base stretched
    to `target` seconds, extra time split evenly between the two holds.
    Audio is extended by crossfade-looping a calm middle stretch, so the
    original ending (envelope closing) still plays intact, just later."""
    extra = target - duration
    extra_a = extra_b = extra / 2.0
    bounds = [0.0, HOLD_A[0], HOLD_A[1], HOLD_B[0], HOLD_B[1], duration]
    speeds = [1.0, (HOLD_A[1] - HOLD_A[0]) / (HOLD_A[1] - HOLD_A[0] + extra_a),
              1.0, (HOLD_B[1] - HOLD_B[0]) / (HOLD_B[1] - HOLD_B[0] + extra_b), 1.0]
    parts = []
    for i in range(5):
        parts.append(
            f"[0:v]trim={bounds[i]:.3f}:{bounds[i+1]:.3f},"
            f"setpts=(PTS-STARTPTS)/{speeds[i]:.5f},fps={fps:g}[v{i}]")
    graph = ";".join(parts) + ";[v0][v1][v2][v3][v4]concat=n=5:v=1:a=0[vout]"
    if has_audio:
        # head (to details fade) + crossfaded calm loop + original tail
        graph += (
            f";[0:a]asplit=3[ah][al][at]"
            f";[ah]atrim=0:{HOLD_B[1]:.3f},asetpts=PTS-STARTPTS[a1]"
            f";[al]atrim=10:{10 + extra + 2:.3f},asetpts=PTS-STARTPTS[a2]"
            f";[at]atrim={HOLD_B[1]:.3f},asetpts=PTS-STARTPTS[a3]"
            f";[a1][a2]acrossfade=d=1:c1=tri:c2=tri[ax]"
            f";[ax][a3]acrossfade=d=1:c1=tri:c2=tri[aout]")
    tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
    tmp.close()
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", base,
           "-filter_complex", graph, "-map", "[vout]"]
    if has_audio:
        cmd += ["-map", "[aout]", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
            "-pix_fmt", "yuv420p", tmp.name]
    print(f"extending {duration:.1f}s -> {target:g}s "
          f"(+{extra_a:.2f}s page-1 hold, +{extra_b:.2f}s page-2 hold)...")
    if subprocess.run(cmd).returncode != 0:
        die("ffmpeg failed while extending the base video")
    return tmp.name, extra_a, extra_b


def render(config, base, out, font=None, duration_override=None):
    from PIL import Image

    if not os.path.isfile(base):
        die(f"base video not found: {base}")
    regular, bold, ampersand_font = ensure_font(font)
    width, height, fps, duration, has_audio = probe(base)
    print(f"base: {width}x{height} @ {fps:g}fps, {duration:.1f}s")
    target = duration_override or float(config.get("duration_seconds") or 0)
    extra_a = extra_b = 0.0
    work_base = base
    if target > duration + 0.1:
        if duration < HOLD_B[1] + 0.5:
            die("base video is too short for the reading-hold extension; "
                "set duration_seconds to 0 to render at natural length")
        work_base, extra_a, extra_b = extend_base(base, target, duration, fps, has_audio)
    page1_fade = (PAGE1_FADE[0] + extra_a, PAGE1_FADE[1] + extra_a)
    page2_start = PAGE2_START + extra_a
    page2_fade = (PAGE2_FADE[0] + extra_a + extra_b, PAGE2_FADE[1] + extra_a + extra_b)
    page1, page2 = build_layers(config, regular, bold, ampersand_font,
                                width, height, page2_start)

    decoder = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", work_base,
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE)
    output_duration = target if work_base != base else duration
    encoder = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
         "-r", str(fps), "-i", "-",
         "-i", work_base, "-map", "0:v", "-map", "1:a?",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
         "-af", "apad", "-t", f"{output_duration:.3f}", out],
        stdin=subprocess.PIPE)

    frame_bytes = width * height * 3
    index = 0
    try:
        while True:
            raw = decoder.stdout.read(frame_bytes)
            if len(raw) < frame_bytes:
                break
            t = index / fps
            if PAGE1[0][1] <= t <= page2_fade[1]:
                frame = Image.frombytes("RGB", (width, height), raw).convert("RGBA")
                if t < page1_fade[1]:
                    fade = fade_factor(t, page1_fade) if t > page1_fade[0] else 1.0
                    for layer, start, dur, kind in page1:
                        if t >= start:
                            progress = min(1.0, (t - start) / dur)
                            if kind == "fade":  # the "&" fades in, no sweep
                                frame = composite(frame, layer, 1.0, fade * progress)
                            else:
                                frame = composite(frame, layer, progress, fade)
                if t >= page2_start:
                    fade = fade_factor(t, page2_fade) if t > page2_fade[0] else 1.0
                    for layers, start, dur in page2:
                        if t >= start:
                            for layer in layers:
                                frame = composite(frame, layer, min(1.0, (t - start) / dur), fade)
                raw = frame.convert("RGB").tobytes()
            encoder.stdin.write(raw)
            index += 1
    finally:
        if work_base != base:
            os.unlink(work_base)
        decoder.stdout.close()
        encoder.stdin.close()
        decoder.wait()
        encoder.wait()
    if encoder.returncode != 0:
        die("ffmpeg encoding failed")
    print(f"done: {out} ({index} frames)")


def main():
    parser = argparse.ArgumentParser(
        description="Render the template-14 burgundy writing-animation video for any couple. "
                    "Fixed layout/font/timings; only the JSON words change.")
    parser.add_argument("--config", required=True, help="JSON file with groom/bride/details")
    parser.add_argument("--base", required=True, help="your text-free base video (mp4)")
    parser.add_argument("--out", required=True, help="output mp4 path")
    parser.add_argument("--font", help="optional Aref Ruqaa .ttf path (else auto-downloaded)")
    parser.add_argument("--duration", type=float,
                        help="target seconds (default: config duration_seconds, 30; "
                             "extra time becomes reading holds)")
    args = parser.parse_args()
    render(load_config(args.config), args.base, args.out, args.font, args.duration)


if __name__ == "__main__":
    main()
