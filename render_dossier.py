import argparse
import json
import math
import os
import subprocess
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PALETTE = {
    "charcoal": (37, 37, 37),
    "charcoal_deep": (22, 21, 19),
    "ink": (58, 45, 34),
    "gold": (201, 171, 128),
    "bone": (214, 206, 194),
    "red": (200, 40, 44),
    "string_red": (176, 31, 38),
    "olive": (79, 80, 62),
    "parchment": (224, 211, 186),
    "kraft": (184, 154, 114),
    "newsprint": (198, 194, 178),
    "polaroid": (234, 226, 210),
    "orange_tag": (159, 98, 42),
    "tape": (214, 198, 162),
    "board_grey": (76, 75, 72),
}

FPS = 24
RESAMPLE = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
BICUBIC = Image.Resampling.BICUBIC if hasattr(Image, "Resampling") else Image.BICUBIC


def clamp(val, lo, hi):
    return lo if val < lo else hi if val > hi else val


def ease_out_cubic(t):
    t = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def probe_audio_duration(audio_path):
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", audio_path,
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return max(1.0, float(res.stdout.strip()))
    except Exception as exc:
        raise RuntimeError(f"ffprobe failed on {audio_path}: {exc}") from exc


def load_font(size, bold=False, serif=False, mono=False):
    candidates = []
    if serif:
        candidates = [
            "C:\\Windows\\Fonts\\georgiab.ttf" if bold else "C:\\Windows\\Fonts\\georgia.ttf",
            "C:\\Windows\\Fonts\\timesbd.ttf" if bold else "C:\\Windows\\Fonts\\times.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Georgia.ttf",
        ]
    elif mono:
        candidates = [
            "C:\\Windows\\Fonts\\courbd.ttf" if bold else "C:\\Windows\\Fonts\\cour.ttf",
            "C:\\Windows\\Fonts\\consolab.ttf" if bold else "C:\\Windows\\Fonts\\consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
            "/System/Library/Fonts/Supplemental/Courier New Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Courier New.ttf",
        ]
    else:
        candidates = [
            "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
            "C:\\Windows\\Fonts\\courbd.ttf" if bold else "C:\\Windows\\Fonts\\cour.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, int(size))
            except OSError:
                continue
    return ImageFont.load_default()


def make_charcoal_desk(w, h):
    tex_path = os.path.join("assets", "textures", "charcoal_desk_bg.jpg")
    if os.path.exists(tex_path):
        return Image.open(tex_path).convert("RGB").resize((w, h), RESAMPLE)
    rng = np.random.default_rng(194401)
    base = np.full((h, w, 3), PALETTE["charcoal"], dtype=np.float32)
    yy, xx = np.ogrid[:h, :w]
    grad = np.sqrt(((xx - w * 0.48) / (w * 0.72)) ** 2 + ((yy - h * 0.44) / (h * 0.72)) ** 2)
    shade = (1.0 - np.clip(grad, 0.0, 1.2) * 0.32)[..., None]
    noise = rng.normal(0.0, 6.2, (h, w, 1)).astype(np.float32)
    arr = np.clip(base * shade + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def make_paper_card(w, h, color_rgb, seed=194402, border=True, torn=False):
    rng = np.random.default_rng(seed)
    base = np.full((h, w, 3), color_rgb, dtype=np.float32)
    # Subtle blotchy aging + fine paper grain
    low_h, low_w = max(8, h // 24), max(8, w // 24)
    blotch = rng.normal(0.0, 11.0, (low_h, low_w, 1)).astype(np.float32)
    blotch_img = Image.fromarray(np.clip(blotch[..., 0] + 128, 0, 255).astype(np.uint8), "L").resize((w, h), BICUBIC)
    blotch_arr = (np.asarray(blotch_img, dtype=np.float32) - 128.0)[..., None]
    grain = rng.normal(0.0, 4.8, (h, w, 1)).astype(np.float32)
    arr = np.clip(base + blotch_arr * 0.75 + grain, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").convert("RGBA")
    if border:
        d = ImageDraw.Draw(img)
        d.rectangle([2, 2, w - 3, h - 3], outline=PALETTE["ink"] + (195,), width=3)
    if torn:
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        step = 18
        top_pts = [(0, 0), (w, 0)]
        for x in range(w, -1, -step):
            top_pts.append((x, int(rng.integers(0, 7))))
        bot_pts = [(0, h), (w, h)]
        for x in range(w, -1, -step):
            bot_pts.append((x, h - int(rng.integers(0, 8))))
        md.polygon(top_pts, fill=0)
        md.polygon(bot_pts, fill=0)
        img.putalpha(mask)
    return img


def make_dust_sheet(w, h):
    ov_path = os.path.join("assets", "overlays", "dust_scratches.png")
    if os.path.exists(ov_path):
        im = Image.open(ov_path).convert("RGB").resize((w, h), RESAMPLE)
        return np.asarray(im, dtype=np.float32)
    rng = np.random.default_rng(194405)
    img = Image.new("RGB", (w, h), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    for _ in range(420):
        x = int(rng.integers(0, w))
        y = int(rng.integers(0, h))
        val = int(rng.integers(140, 240))
        r = int(rng.integers(1, 3))
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(val, val - 6, val - 16))
    for _ in range(16):
        x = int(rng.integers(0, w))
        y0 = int(rng.integers(0, h // 4))
        y1 = int(rng.integers(h // 2, h))
        val = int(rng.integers(125, 225))
        draw.line([(x, y0), (x + int(rng.integers(-4, 5)), y1)], fill=(val, val - 4, val - 12), width=1)
    return np.asarray(img, dtype=np.float32)


def make_vignette_mult(w, h, opacity=0.68):
    ov_path = os.path.join("assets", "overlays", "vignette_black.png")
    if os.path.exists(ov_path):
        im = Image.open(ov_path).convert("L").resize((w, h), RESAMPLE)
        alpha = np.asarray(im, dtype=np.float32) / 255.0
        return (1.0 - alpha * opacity)[..., None].astype(np.float32)
    yy, xx = np.ogrid[:h, :w]
    cy, cx = h / 2.0, w / 2.0
    dist = np.sqrt(((xx - cx) / (w * 0.60)) ** 2 + ((yy - cy) / (h * 0.60)) ** 2)
    alpha = np.clip((dist - 0.34) / 0.96, 0.0, 1.0) ** 1.48
    return (1.0 - alpha * opacity)[..., None].astype(np.float32)


def apply_archival_treatment(img, target_w, target_h, trim_br=True, sepia=0.28, olive_grade=False, darken=0.0):
    iw, ih = img.size
    if trim_br:
        img = img.crop((0, 0, max(1, int(iw * 0.945)), max(1, int(ih * 0.945))))
        iw, ih = img.size
    scale = max(target_w / iw, target_h / ih)
    nw, nh = max(target_w, int(round(iw * scale))), max(target_h, int(round(ih * scale)))
    resized = img.convert("RGB").resize((nw, nh), RESAMPLE)
    left = (nw - target_w) // 2
    top = (nh - target_h) // 2
    cropped = resized.crop((left, top, left + target_w, top + target_h))

    arr = np.asarray(cropped, dtype=np.float32)
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    # Lifted blacks (~8%) and balanced midtones
    lum = 20.4 + lum * 0.86
    sr = np.clip(lum * 1.09, 0, 255)
    sg = np.clip(lum * 0.98, 0, 255)
    sb = np.clip(lum * 0.83, 0, 255)
    out = np.stack([
        lum * (1.0 - sepia) + sr * sepia,
        lum * (1.0 - sepia) + sg * sepia,
        lum * (1.0 - sepia) + sb * sepia,
    ], axis=-1)
    if olive_grade:
        olive = np.array(PALETTE["olive"], dtype=np.float32)
        shadow_w = np.clip(1.0 - (lum / 220.0), 0.0, 1.0)[..., None] * 0.42
        out = out * (1.0 - shadow_w) + olive * shadow_w
    if darken > 0.0:
        out = out * (1.0 - clamp(darken, 0.0, 0.92))
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def load_scene_raw(scene_id, scenes_dir=None):
    base = scenes_dir or os.path.join("assets", "scenes")
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        path = os.path.join(base, f"{scene_id}{ext}")
        if os.path.exists(path):
            try:
                return Image.open(path).convert("RGB"), True
            except OSError:
                break
    return None, False


def load_scene_image(scene_id, pw, ph, olive_grade=False, darken=0.0, scenes_dir=None):
    raw, ok = load_scene_raw(scene_id, scenes_dir=scenes_dir)
    if ok:
        return apply_archival_treatment(raw, pw, ph, trim_br=True, sepia=0.28, olive_grade=olive_grade, darken=darken)
    plate = make_paper_card(pw, ph, (74, 68, 60), seed=abs(hash(scene_id)) % 99999).convert("RGB")
    draw = ImageDraw.Draw(plate)
    font = load_font(max(24, pw // 14), bold=True, mono=True)
    draw.text((pw // 2, ph // 2), f"ARCHIVAL PLATE {scene_id}", fill=PALETTE["bone"], anchor="mm", font=font)
    return apply_archival_treatment(plate, pw, ph, trim_br=False, sepia=0.28, olive_grade=olive_grade, darken=darken)


_SHADOW_CACHE = {}


def paste_with_shadow(canvas, rgba_img, cx, cy, angle_deg=0.0, shadow_offset=(8, 12), shadow_alpha=125, cache_key=None):
    if cache_key is not None and cache_key in _SHADOW_CACHE:
        rot, shadow, pad = _SHADOW_CACHE[cache_key]
    else:
        rot = rgba_img.rotate(angle_deg, resample=BICUBIC, expand=True)
        pad = 22
        sw, sh = rot.width + pad * 2, rot.height + pad * 2
        alpha = rot.split()[-1]
        shadow = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sh_fill = Image.new("RGBA", rot.size, (8, 7, 6, shadow_alpha))
        shadow.paste(sh_fill, (pad, pad), alpha)
        shadow = shadow.filter(ImageFilter.GaussianBlur(9))
        if cache_key is not None:
            _SHADOW_CACHE[cache_key] = (rot, shadow, pad)
    px = int(cx - rot.width // 2)
    py = int(cy - rot.height // 2)
    # Composite strictly inside the local bounding region (avoids full 1080x1920 RGBA copies!)
    bx0 = max(0, min(px, px - pad + shadow_offset[0]))
    by0 = max(0, min(py, py - pad + shadow_offset[1]))
    bx1 = min(canvas.width, max(px + rot.width, px - pad + shadow_offset[0] + shadow.width))
    by1 = min(canvas.height, max(py + rot.height, py - pad + shadow_offset[1] + shadow.height))
    if bx1 <= bx0 or by1 <= by0:
        return
    region = canvas.crop((bx0, by0, bx1, by1)).convert("RGBA")
    region.alpha_composite(shadow, (px - pad + shadow_offset[0] - bx0, py - pad + shadow_offset[1] - by0))
    region.alpha_composite(rot, (px - bx0, py - by0))
    canvas.paste(region.convert("RGB"), (bx0, by0))


def draw_push_pin(draw, cx, cy, r=13):
    draw.ellipse([cx - r + 2, cy - r + 5, cx + r + 2, cy + r + 5], fill=(12, 10, 9))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PALETTE["red"], outline=(96, 18, 20), width=2)
    draw.ellipse([cx - r // 2, cy - r // 2, cx - r // 6, cy - r // 6], fill=(238, 126, 122))


def draw_tape_strip(rgba_frame, cx, cy, w=118, h=30, angle_deg=18.0):
    tape = Image.new("RGBA", (w, h), PALETTE["tape"] + (192,))
    td = ImageDraw.Draw(tape)
    td.rectangle([0, 0, w - 1, h - 1], outline=(160, 142, 110, 160), width=1)
    rot = tape.rotate(angle_deg, resample=BICUBIC, expand=True)
    rgba_frame.alpha_composite(rot, (int(cx - rot.width // 2), int(cy - rot.height // 2)))


def wrap_lines(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if draw.textlength(test, font=font) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build_polaroid_rgba(photo, caption, font_cap, dim_alpha=0.0, add_tape=True):
    pw, ph = photo.size
    pad = max(14, int(pw * 0.044))
    bot = max(56, int(pw * 0.125))
    fw, fh = pw + pad * 2, ph + pad + bot
    frame = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rectangle([0, 0, fw - 1, fh - 1], fill=PALETTE["polaroid"] + (255,), outline=(58, 45, 34, 170), width=3)
    frame.paste(photo.convert("RGBA"), (pad, pad))
    fd.rectangle([pad, pad, pad + pw - 1, pad + ph - 1], outline=(58, 45, 34, 90), width=2)
    if dim_alpha > 0.01:
        overlay = Image.new("RGBA", (pw, ph), (18, 16, 14, int(255 * clamp(dim_alpha, 0.0, 0.72))))
        frame.alpha_composite(overlay, (pad, pad))
    if caption:
        fd.text((fw // 2, fh - bot // 2), caption, fill=PALETTE["ink"] + (255,), anchor="mm", font=font_cap)
    if add_tape:
        draw_tape_strip(frame, fw // 2, 16, w=max(92, int(pw * 0.22)), h=26, angle_deg=-3.5)
    return frame


def draw_stamp(canvas, text, cx, cy, angle_deg, progress, font_stamp):
    if progress <= 0.01 or not text:
        return
    p = clamp(progress, 0.0, 1.0)
    scale = 1.95 - 0.95 * (p / 0.34) if p < 0.34 else 1.0
    alpha = int(238 * clamp(p * 3.0, 0.0, 1.0))
    tmp = Image.new("RGBA", (720, 170), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    bbox = td.textbbox((0, 0), text, font=font_stamp)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    bw, bh = tw + 62, th + 40
    x0, y0 = (720 - bw) // 2, (170 - bh) // 2
    td.rectangle([x0, y0, x0 + bw, y0 + bh], outline=PALETTE["red"] + (alpha,), width=8)
    td.rectangle([x0 + 11, y0 + 11, x0 + bw - 11, y0 + bh - 11], outline=PALETTE["red"] + (alpha,), width=2)
    td.text((360, 85), text, fill=PALETTE["red"] + (alpha,), anchor="mm", font=font_stamp)
    # Distressed ink flecks punched through alpha channel
    rng = np.random.default_rng(sum(ord(c) for c in text) + 91)
    arr = np.asarray(tmp, dtype=np.uint8).copy()
    speck = rng.random((170, 720)) < 0.14
    arr[speck, 3] = (arr[speck, 3].astype(np.float32) * 0.32).astype(np.uint8)
    tmp = Image.fromarray(arr, "RGBA")
    scaled = tmp.resize((max(1, int(720 * scale)), max(1, int(170 * scale))), RESAMPLE)
    rotated = scaled.rotate(angle_deg, resample=BICUBIC, expand=True)
    canvas.paste(rotated, (int(cx - rotated.width // 2), int(cy - rotated.height // 2)), rotated)


def draw_red_tag(draw, text, cx, cy, font, bg=None):
    if not text:
        return
    bg = bg or PALETTE["orange_tag"]
    tw = draw.textlength(text, font=font) + 46
    draw.rectangle([cx - tw // 2, cy - 28, cx + tw // 2, cy + 28], fill=bg)
    draw.rectangle([cx - tw // 2 + 4, cy - 24, cx + tw // 2 - 4, cy + 24], outline=PALETTE["bone"], width=1)
    draw.text((cx, cy), text, fill=PALETTE["bone"], anchor="mm", font=font)


def draw_highlighter_bar(canvas, x0, y0, x1, y1, progress):
    p = ease_out_cubic(progress)
    if p <= 0.01:
        return
    cur_x1 = int(x0 + (x1 - x0) * p)
    if cur_x1 <= x0 + 2:
        return
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([x0, y0, cur_x1, y1], fill=PALETTE["red"] + (165,))
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), ov).convert("RGB"))


def draw_dashed_path(draw, points, progress, color, width=6, dash=18, gap=12):
    if len(points) < 2 or progress <= 0.01:
        return
    segs = []
    total_len = 0.0
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        d = math.hypot(x1 - x0, y1 - y0)
        segs.append((x0, y0, x1, y1, d))
        total_len += d
    max_d = total_len * clamp(progress, 0.0, 1.0)
    dist_acc = 0.0
    for x0, y0, x1, y1, d in segs:
        if d <= 0:
            continue
        pos = 0.0
        while pos < d and dist_acc + pos < max_d:
            end_pos = min(pos + dash, d, max_d - dist_acc)
            t0, t1 = pos / d, end_pos / d
            ax, ay = x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0
            bx, by = x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1
            draw.line([(ax, ay), (bx, by)], fill=color, width=width)
            pos += dash + gap
        dist_acc += d


def synthesize_ambient_bed(out_wav, duration, shot_starts, shot_types, sr=48000, profile="vintage_mystery"):
    """Synthesize a story-matched subtle ambient bed (NO rain-like white-noise hiss on modern stories)."""
    n = max(sr, int(math.ceil(duration * sr)))
    t = np.arange(n, dtype=np.float32) / float(sr)
    if profile == "none":
        sig = np.zeros(n, dtype=np.float32)
    elif profile == "tech_thriller":
        # Clean modern sub-pulse (41.2 Hz E1 + 61.7 Hz B1 gentle pulse, ZERO hiss, ZERO vinyl crackle!)
        pulse = 0.72 + 0.28 * np.sin(2.0 * np.pi * 0.42 * t)
        sig = (0.024 * np.sin(2.0 * np.pi * 41.20 * t) + 0.011 * np.sin(2.0 * np.pi * 61.74 * t)) * pulse
        for st, tr in zip(shot_starts[1:], shot_types[1:]):
            idx = int(st * sr)
            slen = min(int(0.28 * sr), n - idx)
            if slen > 8:
                lt = np.arange(slen, dtype=np.float32) / float(sr)
                if tr == "flash":
                    freq = np.linspace(140.0, 40.0, slen)
                    phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
                    sig[idx:idx + slen] += (0.09 * np.sin(phase) * np.exp(-lt / 0.09)).astype(np.float32)
                elif tr == "dip":
                    freq = np.linspace(82.0, 32.0, slen)
                    phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
                    sig[idx:idx + slen] += (0.08 * np.sin(phase) * np.exp(-lt / 0.14)).astype(np.float32)
                else:
                    freq = np.linspace(98.0, 46.0, slen)
                    phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
                    sig[idx:idx + slen] += (0.055 * np.sin(phase) * np.exp(-lt / 0.075)).astype(np.float32)
    elif profile == "corporate_legal":
        # Ultra-clean restrained dark tone (ZERO hiss, ZERO crackle)
        sig = 0.016 * np.sin(2.0 * np.pi * 49.0 * t) * (0.85 + 0.15 * np.sin(2.0 * np.pi * 0.15 * t))
        for st, tr in zip(shot_starts[1:], shot_types[1:]):
            idx = int(st * sr)
            slen = min(int(0.22 * sr), n - idx)
            if slen > 8:
                lt = np.arange(slen, dtype=np.float32) / float(sr)
                sig[idx:idx + slen] += (0.06 * np.sin(2.0 * np.pi * 68.0 * lt) * np.exp(-lt / 0.07)).astype(np.float32)
    else:
        # vintage_mystery: warm archival drone + ultra-sparse soft crackle (NO constant rain hiss!)
        lfo = 0.85 + 0.15 * np.sin(2.0 * np.pi * 0.09 * t)
        sig = (0.028 * np.sin(2.0 * np.pi * 36.71 * t) + 0.018 * np.sin(2.0 * np.pi * 55.0 * t)) * lfo
        rng = np.random.default_rng(194499)
        cursor = 0.55
        while cursor < duration - 0.2:
            idx = int(cursor * sr)
            plen = min(int(0.006 * sr), n - idx)
            if plen > 4:
                burst = rng.normal(0.0, 0.009, plen) * np.exp(-np.arange(plen) / (plen * 0.22))
                sig[idx:idx + plen] += burst.astype(np.float32)
            cursor += float(rng.uniform(0.95, 2.20))
        for st, tr in zip(shot_starts[1:], shot_types[1:]):
            idx = int(st * sr)
            if tr == "flash":
                slen = min(int(0.30 * sr), n - idx)
                if slen > 8:
                    lt = np.arange(slen, dtype=np.float32) / float(sr)
                    shutter = rng.normal(0.0, 0.055, slen) * np.exp(-lt / 0.028)
                    boom = 0.10 * np.sin(2.0 * np.pi * 52.0 * lt) * np.exp(-lt / 0.12)
                    sig[idx:idx + slen] += (shutter + boom).astype(np.float32)
            elif tr == "dip":
                slen = min(int(0.45 * sr), n - idx)
                if slen > 8:
                    lt = np.arange(slen, dtype=np.float32) / float(sr)
                    freq = np.linspace(90.0, 32.0, slen)
                    phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
                    sig[idx:idx + slen] += (0.09 * np.sin(phase) * np.exp(-lt / 0.16)).astype(np.float32)
            else:
                slen = min(int(0.22 * sr), n - idx)
                if slen > 8:
                    lt = np.arange(slen, dtype=np.float32) / float(sr)
                    freq = np.linspace(112.0, 38.0, slen)
                    phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
                    whoosh = rng.normal(0.0, 0.018, slen) * np.sin(np.pi * lt / max(0.01, lt[-1]))
                    sig[idx:idx + slen] += (0.07 * np.sin(phase) * np.exp(-lt / 0.08) + whoosh).astype(np.float32)
    fade = np.minimum(1.0, np.minimum(t / 1.1, (duration - t) / 1.4))
    sig = np.clip(sig * np.clip(fade, 0.0, 1.0), -0.95, 0.95)
    pcm = (sig * 32767.0).astype(np.int16)
    stereo = np.column_stack((pcm, pcm)).ravel()
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def _lowpass_fft(sig, cutoff_hz, sr=48000):
    """Gentle FFT low-pass filter (pure NumPy fallback, warm organic roll-off)."""
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(len(sig), 1.0 / float(sr))
    roll = np.clip((cutoff_hz * 1.15 - freqs) / max(1.0, cutoff_hz * 0.30), 0.0, 1.0)
    mask = 0.5 - 0.5 * np.cos(np.pi * roll)
    mask[freqs <= cutoff_hz * 0.85] = 1.0
    mask[freqs >= cutoff_hz * 1.15] = 0.0
    return np.fft.irfft(spec * mask, n=len(sig)).astype(np.float32)


def synthesize_cinema_score(out_wav, duration, shot_starts, shot_types, sr=48000):
    """Organic warm cinema score (< 2.5 kHz low-passed): cello swells + soft felt-piano + muffled < 900 Hz foley.

    Zero raw white-noise hiss, zero shrill metallic risers, zero harsh synthetic beeps.
    """
    n = max(sr, int(math.ceil(duration * sr)))
    t = np.arange(n, dtype=np.float32) / float(sr)
    rng = np.random.default_rng(202612)

    # 1. Warm cello / sub-bass harmonic bed (D minor meditative chord movement)
    roots = [73.42, 65.41, 58.27, 65.41]  # D2, C2, Bb1, C2
    cello = np.zeros(n, dtype=np.float32)
    bar_len = 8.0
    num_bars = int(math.ceil(duration / bar_len))
    for bi in range(num_bars):
        i0 = int(bi * bar_len * sr)
        i1 = min(n, int((bi + 1) * bar_len * sr + 1.8 * sr))
        if i1 <= i0:
            continue
        lt = np.arange(i1 - i0, dtype=np.float32) / float(sr)
        f0 = roots[bi % len(roots)]
        vib = 1.0 + 0.003 * np.sin(2.0 * np.pi * 4.6 * lt)
        phase = 2.0 * np.pi * np.cumsum(f0 * vib) / float(sr)
        voice = (
            0.55 * np.sin(phase)
            + 0.28 * np.sin(2.0 * phase)
            + 0.14 * np.sin(1.498 * phase)  # warm fifth
        )
        env = np.minimum(1.0, lt / 2.0) * np.exp(-np.maximum(0.0, lt - (bar_len - 0.8)) / 1.5)
        cello[i0:i1] += (voice * env * 0.095).astype(np.float32)

    # 2. Sparse soft felt-piano notes (warm muted attack, gentle decay)
    piano_notes = [293.66, 349.23, 329.63, 261.63, 293.66, 220.00, 261.63, 233.08]
    piano = np.zeros(n, dtype=np.float32)
    cursor = 0.8
    ni = 0
    while cursor < duration - 2.0:
        idx = int(cursor * sr)
        plen = min(int(3.6 * sr), n - idx)
        if plen > 32:
            lt = np.arange(plen, dtype=np.float32) / float(sr)
            fn = piano_notes[ni % len(piano_notes)]
            note = (
                0.70 * np.sin(2.0 * np.pi * fn * lt)
                + 0.22 * np.sin(2.0 * np.pi * fn * 2.0 * lt) * np.exp(-lt / 0.55)
                + 0.07 * np.sin(2.0 * np.pi * fn * 3.0 * lt) * np.exp(-lt / 0.25)
            )
            env = np.minimum(1.0, lt / 0.045) * np.exp(-lt / 1.35)
            piano[idx:idx + plen] += (note * env * 0.068).astype(np.float32)
        ni += 1
        cursor += float(rng.uniform(2.8, 5.2))

    # Deeply low-pass the music bed (< 2.5 kHz) for warm Netflix/felt-piano character
    score = _lowpass_fft(cello + piano, 2400.0, sr=sr)

    # 3. Restrained tactile foley (< 900 Hz muffled air whooshes + damped sub-thump)
    foley = np.zeros(n, dtype=np.float32)
    for st, tr in zip(shot_starts[1:], shot_types[1:]):
        idx = int(max(0.0, st - 0.14) * sr)
        if tr == "flash":
            slen = min(int(0.32 * sr), n - idx)
            if slen > 16:
                lt = np.arange(slen, dtype=np.float32) / float(sr)
                thump = 0.14 * np.sin(2.0 * np.pi * (48.0 + 30.0 * np.exp(-lt / 0.05)) * lt) * np.exp(-lt / 0.11)
                shutter = _lowpass_fft(rng.normal(0.0, 0.05, slen).astype(np.float32), 1800.0, sr=sr) * np.exp(-lt / 0.025)
                foley[idx:idx + slen] += (thump + shutter).astype(np.float32)
        elif tr == "dip":
            slen = min(int(0.55 * sr), n - idx)
            if slen > 16:
                lt = np.arange(slen, dtype=np.float32) / float(sr)
                freq = np.linspace(84.0, 34.0, slen)
                phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
                foley[idx:idx + slen] += (0.12 * np.sin(phase) * np.exp(-lt / 0.20)).astype(np.float32)
        else:
            slen = min(int(0.34 * sr), n - idx)
            if slen > 16:
                lt = np.arange(slen, dtype=np.float32) / float(sr)
                air = _lowpass_fft(rng.normal(0.0, 0.06, slen).astype(np.float32), 850.0, sr=sr)
                env = np.maximum(0.0, np.sin(np.pi * lt / max(0.01, lt[-1]))) ** 1.4
                foley[idx:idx + slen] += (air * env * 0.85).astype(np.float32)

    fade = np.minimum(1.0, np.minimum(t / 1.4, (duration - t) / 2.2))
    # Subtle stereo width via gentle offset
    left = np.clip((score * 0.92 + foley) * np.clip(fade, 0.0, 1.0), -0.95, 0.95)
    right = np.clip((np.roll(score, int(0.008 * sr)) * 0.92 + foley) * np.clip(fade, 0.0, 1.0), -0.95, 0.95)
    stereo = np.column_stack(((left * 32767.0).astype(np.int16), (right * 32767.0).astype(np.int16))).ravel()
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def apply_directional_blur(arr, strength=0.0):
    """Fast horizontal directional motion blur for filmed whip transitions (pure NumPy)."""
    k = int(round(strength))
    if k <= 1:
        return arr
    # Average shifted copies across horizontal axis for smooth streak
    shifts = np.linspace(-k, k, 9).astype(int)
    acc = np.zeros_like(arr)
    for sh_x in shifts:
        acc += np.roll(arr, int(sh_x), axis=1)
    return acc * (1.0 / len(shifts))


def apply_soft_glow(img, strength=0.14):
    """Subtle film halation/glow from bright highlights (fast downscaled Gaussian bloom)."""
    if strength <= 0.005:
        return img
    sw, sh = max(32, img.width // 6), max(32, img.height // 6)
    small = img.resize((sw, sh), Image.Resampling.BILINEAR)
    arr = np.asarray(small, dtype=np.float32)
    hi = np.clip((arr - 165.0) * 1.6, 0.0, 255.0).astype(np.uint8)
    bloom = Image.fromarray(hi, "RGB").filter(ImageFilter.GaussianBlur(7)).resize(img.size, Image.Resampling.BILINEAR)
    out = np.asarray(img, dtype=np.float32) + np.asarray(bloom, dtype=np.float32) * strength
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


# ================================================================
# Ported Vintage Documentary Looks (desk, living, postcard, plates,
# vintage_title, year, endcard, blurwash, bfly, grid, tvoff)
# ================================================================
_VDOC_HAND = [
    "My dearest, the summer has been long and the archive is quiet now,",
    "we wait each evening for word that does not come,",
    "the files are stacked and numbered by the window,",
    "I keep your letters folded inside the ledger,",
    "they say it will all be clear soon, though no one knows when,",
    "write to me when you can, even a single line,",
]


def _vdoc_font_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    for rel in (
        os.path.join(here, "skills", "vintage-documentary", "assets", "fonts"),
        os.path.join(here, ".agents", "skills", "vintage-documentary", "assets", "fonts"),
        os.path.join("skills", "vintage-documentary", "assets", "fonts"),
        os.path.join(".agents", "skills", "vintage-documentary", "assets", "fonts"),
    ):
        if os.path.isdir(rel):
            return rel
    return None


def _vdoc_font(name, size, wght=None):
    fdir = _vdoc_font_dir()
    if fdir:
        p = os.path.join(fdir, name)
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, max(8, int(size)))
                if wght:
                    try:
                        f.set_variation_by_axes([wght])
                    except Exception:
                        pass
                return f
            except OSError:
                pass
    is_bold = bool(wght and wght >= 650)
    if "Cinzel" in name or "Pinyon" in name:
        return load_font(size, bold=is_bold, serif=True)
    if "SpecialElite" in name:
        return load_font(size, bold=False, mono=True)
    return load_font(size, bold=is_bold, serif=False)


def _vdoc_noise(h, w, scale, seed):
    r = np.random.default_rng(seed).random((max(2, h // scale + 2), max(2, w // scale + 2))).astype(np.float32)
    return np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((w, h), BICUBIC), np.float32) / 255.0


def _vdoc_fbm(h, w, seed, scales=(500, 200, 70, 20, 5), amps=(0.35, 0.25, 0.18, 0.12, 0.1)):
    return sum(a * _vdoc_noise(h, w, s, seed + i) for i, (s, a) in enumerate(zip(scales, amps))) / sum(amps)


def _vdoc_to_img(a):
    return Image.fromarray((np.clip(a, 0.0, 1.0) * 255.0).astype(np.uint8))


def _vdoc_arr(im):
    return np.asarray(im, np.float32) / 255.0


def _vdoc_with_alpha(im, k):
    im = im.copy()
    k = clamp(k, 0.0, 1.0)
    im.putalpha(im.getchannel("A").point(lambda v: int(v * k)))
    return im


def _vdoc_grade(img, mode="sepia", contrast=1.05, fade=0.0, trim_br=True):
    if trim_br and img.width > 40 and img.height > 40:
        img = img.crop((0, 0, int(img.width * 0.945), int(img.height * 0.945)))
    a = _vdoc_arr(img.convert("L"))
    lo, hi = np.percentile(a, 1), np.percentile(a, 99.3)
    a = np.clip((a - lo) / (hi - lo + 1e-6), 0.0, 1.0)
    a = np.clip((a - 0.5) * contrast + 0.5, 0.0, 1.0)
    a = fade * 0.5 + (1.0 - fade) * a
    t = a[..., None]
    if mode == "bw":
        c = 0.05 + 0.88 * np.concatenate([t * 1.0, t * 0.985, t * 0.96], -1)
    else:
        sh = np.array([0x3E, 0x2A, 0x18]) / 255.0
        md = np.array([0xB0, 0x86, 0x50]) / 255.0
        hi_c = np.array([0xE8, 0xCD, 0xA0]) / 255.0
        c = np.where(t < 0.5, sh + (md - sh) * (t / 0.5), md + (hi_c - md) * ((t - 0.5) / 0.5))
    return _vdoc_to_img(c)


def _vdoc_shadowed(card, off=(12, 16), blur=14, op=0.55):
    pad = blur * 3
    out = Image.new("RGBA", (card.width + 2 * pad + abs(off[0]), card.height + 2 * pad + abs(off[1])), (0, 0, 0, 0))
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sh.putalpha(card.getchannel("A").point(lambda v: int(v * op)))
    out.alpha_composite(sh, (pad + off[0], pad + off[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(card, (pad, pad))
    return out


def _vdoc_framed(img, w, border=0.045, color=(232, 218, 188), radius=14, seed=1, worn=True):
    h = max(16, int(img.height * w / max(1, img.width)))
    ph = img.resize((w, h), RESAMPLE)
    b = max(4, int(w * border))
    w2, h2 = w + 2 * b, h + 2 * b
    n = _vdoc_fbm(h2, w2, seed, (90, 25, 6), (0.5, 0.3, 0.2))
    card = _vdoc_to_img(np.ones((h2, w2, 3), np.float32) * (np.array(color) / 255.0) * (0.84 + 0.2 * n)[..., None]).convert("RGBA")
    pa = _vdoc_arr(ph.convert("RGB"))
    yy, xx = np.mgrid[0:h, 0:w]
    e = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    pa *= (0.86 + 0.14 * np.clip(e / 25.0, 0.0, 1.0))[..., None]
    card.paste(_vdoc_to_img(pa), (b, b))
    mask = Image.new("L", (w2, h2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w2 - 1, h2 - 1], radius, fill=255)
    if worn:
        m = _vdoc_arr(mask)
        yy, xx = np.mgrid[0:h2, 0:w2]
        d = np.minimum.reduce([xx, yy, w2 - 1 - xx, h2 - 1 - yy]).astype(np.float32)
        m = np.where(d < 5, m * (_vdoc_noise(h2, w2, 4, seed + 9) > (0.55 - d * 0.1)), m)
        mask = _vdoc_to_img(m)
    card.putalpha(mask)
    return _vdoc_shadowed(card), (w2, h2)


def _vdoc_cam(img, cx, cy, z, ang=0.0, size=(1920, 1080)):
    c, s = math.cos(ang), math.sin(ang)
    z = max(0.05, float(z))
    a, bb, d, e = c / z, -s / z, s / z, c / z
    bil = Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR
    return img.transform(size, Image.Transform.AFFINE, (a, bb, cx - size[0] / 2 * a - size[1] / 2 * bb, d, e, cy - size[0] / 2 * d - size[1] / 2 * e), resample=bil)


def _vdoc_put(canvas, layer, cx, cy, scale=1.0, ang=0.0, alpha=1.0):
    l = layer
    if abs(scale - 1.0) > 1e-3:
        l = l.resize((max(1, int(l.width * scale)), max(1, int(l.height * scale))), BICUBIC)
    if abs(ang) > 1e-2:
        l = l.rotate(ang, BICUBIC, expand=True)
    if alpha < 0.999:
        l = _vdoc_with_alpha(l, alpha)
    canvas.paste(l, (int(cx - l.width / 2), int(cy - l.height / 2)), l)


def _vdoc_label(text, size=40, rot=0.0):
    f = _vdoc_font("SpecialElite.ttf", size)
    tw = int(f.getlength(text))
    asc, desc = f.getmetrics()
    pw, ph = tw + 40, asc + desc + 20
    strip = np.ones((ph, pw, 3), np.float32) * np.array([110, 74, 44]) / 255.0 * (0.85 + 0.25 * _vdoc_fbm(ph, pw, 3, (40, 10, 3), (0.5, 0.3, 0.2)))[..., None]
    im = _vdoc_to_img(strip).convert("RGBA")
    im.putalpha(228)
    ImageDraw.Draw(im).text((20, 9), text, font=f, fill=(242, 228, 202, 255))
    im = _vdoc_shadowed(im, off=(5, 7), blur=6, op=0.5)
    return im.rotate(rot, BICUBIC, expand=True) if rot else im


def _vdoc_handwriting(canvas, color, alpha, seed, size=48, step=78, rot=-3):
    rng = np.random.default_rng(seed)
    f = _vdoc_font("PinyonScript.ttf", size)
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    n_h = len(_VDOC_HAND)
    for i in range(canvas.height // step + 1):
        txt = _VDOC_HAND[(i + seed) % n_h] + " " + _VDOC_HAND[(i + seed + 3) % n_h]
        d.text((36 + int(rng.integers(-28, 28)), 28 + i * step), txt, font=f, fill=color + (int(255 * alpha),))
    canvas.alpha_composite(lay.rotate(rot, BICUBIC))


def _vdoc_parchment(w, h, seed=3, stamp=("ARCHIVE", "1942")):
    n = _vdoc_fbm(h, w, seed)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    base = np.array([0.74, 0.53, 0.29])[None, None] * (0.70 + 0.42 * n)[..., None] * np.clip(1.08 - 0.42 * r ** 1.6, 0.0, 1.1)[..., None]
    rng = np.random.default_rng(seed)
    st = np.zeros((h, w), np.float32)
    for _ in range(9):
        cx, cy, rr = int(rng.integers(0, w)), int(rng.integers(0, h)), int(rng.integers(60, 260))
        st += 0.12 * np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * rr ** 2)))
    im = _vdoc_to_img(base * (1 - st)[..., None]).convert("RGBA")
    _vdoc_handwriting(im, (58, 34, 14), 0.40, seed)
    lay = Image.new("RGBA", (860, 200), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((0, 0), "Carte Postale", font=_vdoc_font("PinyonScript.ttf", 136), fill=(70, 42, 20, 62))
    im.alpha_composite(lay.rotate(90, expand=True), (36, max(40, h - 920)))
    if stamp and (stamp[0] or stamp[1]):
        pm = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
        d = ImageDraw.Draw(pm)
        d.ellipse([8, 8, 232, 232], outline=(70, 42, 20, 78), width=5)
        d.ellipse([28, 28, 212, 212], outline=(70, 42, 20, 56), width=3)
        f = _vdoc_font("SpecialElite.ttf", 34)
        d.text((120, 96), str(stamp[0])[:10], font=f, fill=(70, 42, 20, 82), anchor="mm")
        d.text((120, 148), str(stamp[1])[:10], font=f, fill=(70, 42, 20, 82), anchor="mm")
        im.alpha_composite(pm.rotate(-12, expand=True), (max(20, w - 420), 50))
    return im.convert("RGB")


def _vdoc_grunge(w, h, seed=5):
    n = _vdoc_fbm(h, w, seed)
    n2 = _vdoc_noise(h, w, 3, seed + 20)
    im = _vdoc_to_img(np.array([0.105, 0.072, 0.048])[None, None] * (0.6 + 0.9 * n)[..., None] * (0.92 + 0.12 * n2)[..., None]).convert("RGBA")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for _ in range(40):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h))
        pts = [(x, y)]
        for _ in range(12):
            x += int(rng.integers(-40, 40))
            y += int(rng.integers(-40, 40))
            pts.append((x, y))
        d.line(pts, fill=(5, 3, 2, 120), width=2)
    _vdoc_handwriting(im, (150, 105, 65), 0.28, seed, size=50, step=84)
    return im.convert("RGB")


def _vdoc_wood_desk(w, h, seed=9):
    r = np.random.default_rng(seed)
    g = np.asarray(Image.fromarray((r.random((max(4, h // 3), 18)) * 255).astype(np.uint8)).resize((w, h), BICUBIC), np.float32) / 255.0
    g2 = _vdoc_noise(h, w, 2, seed + 1)
    yy = np.mgrid[0:h, 0:w][0]
    seam = 1.0 - 0.55 * np.exp(-((yy % 340) - 2) ** 2 / 8.0)
    v = (0.55 + 0.45 * np.sin(g * 18 + yy / 40.0) * 0.5 + 0.25 * g) * (0.9 + 0.1 * g2) * seam
    return _vdoc_to_img((np.array([0.24, 0.15, 0.09])[None, None] + np.array([0.20, 0.13, 0.08])[None, None] * v[..., None]) * 0.85)


def _vdoc_glasses():
    im = Image.new("RGBA", (420, 180), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for cx in (100, 310):
        d.ellipse([cx - 80, 30, cx + 80, 160], outline=(176, 140, 80, 255), width=8)
        d.ellipse([cx - 70, 40, cx + 30, 100], fill=(255, 255, 255, 18))
    d.arc([170, 60, 240, 120], 200, 340, fill=(176, 140, 80, 255), width=8)
    return _vdoc_shadowed(im, off=(16, 20), blur=10, op=0.6).rotate(18, BICUBIC, expand=True)


def _vdoc_gold_leaf(w, h, seed=31):
    n = _vdoc_fbm(h, w, seed, (220, 80, 25, 6), (0.4, 0.3, 0.2, 0.1))
    v = _vdoc_noise(h, w, 3, seed + 5)
    return _vdoc_to_img(np.array([0.62, 0.45, 0.18])[None, None] + np.array([0.35, 0.30, 0.18])[None, None] * n[..., None] + 0.08 * v[..., None])


def _vdoc_smoke_sprite(seed, s=280):
    n = _vdoc_fbm(s, s, seed, (90, 40, 15, 6), (0.4, 0.3, 0.2, 0.1))
    yy, xx = np.mgrid[0:s, 0:s]
    r = np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2) / (s / 2)
    a = np.clip((n - 0.35) * 2.2, 0.0, 1.0) * np.clip(1.0 - r, 0.0, 1.0) ** 1.5
    return Image.fromarray((np.dstack([np.full((s, s), 0.80), np.full((s, s), 0.78), np.full((s, s), 0.75), np.clip(a * 0.92, 0.0, 1.0)]) * 255).astype(np.uint8))


def _vdoc_smoke_layer(base_rgba, t, sources, sprites):
    for i, src in enumerate(sources):
        sx, sy = src[0], src[1]
        sc = src[2] if len(src) > 2 else 0.85
        for j in range(6):
            ph = (t * 0.22 + j / 6.0 + i * 0.13) % 1.0
            _vdoc_put(
                base_rgba,
                sprites[(i + j) % len(sprites)],
                sx + 55 * ph + 14 * math.sin(j + t),
                sy - 480 * sc * ph,
                scale=sc * (0.5 + 1.35 * ph),
                ang=j * 40 + t * 8,
                alpha=math.sin(math.pi * ph) * 0.85,
            )


def _vdoc_leaks(fr, t, k=0.34):
    w, h = fr.size
    a = _vdoc_arr(fr)
    yy, xx = np.mgrid[0:h:4, 0:w:4]
    out = np.zeros((yy.shape[0], yy.shape[1], 3), np.float32)
    blobs = (
        ((0.56, 0.16, 0.42), w * 0.85, h * 0.12, max(w, h) * 0.28, 0.0),
        ((0.88, 0.48, 0.18), w * 0.10, h * 0.88, max(w, h) * 0.32, 1.7),
    )
    for col, cx, cy, rr, ph in blobs:
        x = cx + 120 * math.sin(t * 0.5 + ph)
        y = cy + 80 * math.cos(t * 0.4 + ph)
        out += np.array(col) * np.exp(-(((xx * 4 - x) ** 2 + (yy * 4 - y) ** 2) / (2 * rr ** 2)))[..., None] * (0.7 + 0.3 * math.sin(t * 1.3 + ph))
    out = np.asarray(_vdoc_to_img(out).resize((w, h), Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR), np.float32) / 255.0 * k
    return _vdoc_to_img(1.0 - (1.0 - a) * (1.0 - out))


def _vdoc_particles(fr, t, plist):
    w, h = fr.size
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = (255, 255, 255, 140)
    for (fx, fy, k, vx, vy) in plist:
        px = (fx * w + vx * t) % w
        py = (fy * h + vy * t) % h
        if k == 0:
            d.line([(px - 7, py), (px + 7, py)], fill=c, width=2)
            d.line([(px, py - 7), (px, py + 7)], fill=c, width=2)
        elif k == 1:
            d.polygon([(px, py - 6), (px + 6, py + 5), (px - 6, py + 5)], fill=c)
        else:
            d.ellipse([px - 6, py - 6, px + 6, py + 6], outline=c, width=2)
    out = fr.convert("RGBA")
    out.alpha_composite(lay)
    return out.convert("RGB")


def _vdoc_chalk_ring(lay, cx, cy, rx, ry, frac, ring_rng, ang=-8):
    if frac <= 0.02:
        return
    pts = []
    n_pts = max(2, int(120 * clamp(frac, 0.0, 1.0)))
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for i in range(n_pts):
        a = i / 120.0 * 2.0 * math.pi * 1.08 + 0.3
        # Smooth organic hand-drawn wobble (no sawtooth jitter)
        rr = 1.0 + 0.018 * math.sin(3.0 * a + 0.6) + 0.012 * math.cos(5.0 * a - 0.9) + 0.008 * math.sin(2.0 * a + 1.4)
        x, y = rx * rr * math.cos(a), ry * rr * math.sin(a)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    if len(pts) > 1:
        d = ImageDraw.Draw(lay)
        d.line(pts, fill=(240, 236, 228, 200), width=4)
        d.line([(x + 3, y + 2) for x, y in pts], fill=(240, 236, 228, 95), width=2)


def _vdoc_fit_cinzel(text, size, maxw):
    while size > 34 and _vdoc_font("Cinzel.ttf", size, 700).getlength(text) > maxw:
        size -= 4
    return size


def _vdoc_make_letters(text, size):
    tf = _vdoc_font("Cinzel.ttf", size, 700)
    letters = []
    x = 0.0
    for ch in text:
        wch = tf.getlength(ch)
        if ch != " ":
            asc, desc = tf.getmetrics()
            im = Image.new("RGBA", (max(10, int(wch) + 30), asc + desc + 30), (0, 0, 0, 0))
            m = Image.new("L", im.size, 0)
            ImageDraw.Draw(m).text((15, 15), ch, font=tf, fill=255)
            gy = np.linspace(0.0, 1.0, im.height)[:, None]
            col = np.array([0xC8, 0x90, 0x2E]) / 255.0 * (1 - gy[..., None]) + np.array([0xF2, 0xC1, 0x4E]) / 255.0 * gy[..., None]
            gold = _vdoc_to_img(np.broadcast_to(col, (im.height, im.width, 3))).convert("RGBA")
            gold.putalpha(m)
            letters.append((ch, x, _vdoc_shadowed(gold, off=(4, 6), blur=6, op=0.75)))
        x += wch
    return letters, x


def _vdoc_converge(lay, letters, lt, at, x0, y0, seed=8):
    rng = np.random.default_rng(seed)
    for _, x, im in letters:
        dly = float(rng.random() * 0.35)
        ox, oy = float(rng.uniform(-340, 340)), float(rng.uniform(-200, 200))
        sc0 = float(rng.uniform(1.7, 2.6))
        p = ease_out_cubic((lt - at - dly) / 0.50)
        if p > 0.01:
            _vdoc_put(lay, im, x0 + x + im.width / 2 + ox * (1 - p), y0 + oy * (1 - p), scale=sc0 + (1.0 - sc0) * p, alpha=clamp(p * 1.6, 0.0, 1.0))


def _vdoc_make_digits(year_text, size=185):
    yf = _vdoc_font("Montserrat.ttf", size, 900)
    out = []
    xx = 0.0
    for ch in str(year_text):
        wch = yf.getlength(ch)
        asc, desc = yf.getmetrics()
        im = Image.new("RGBA", (max(10, int(wch) + 20), asc + desc + 20), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=yf, fill=(242, 234, 223, 255))
        out.append((xx, _vdoc_shadowed(im, off=(4, 6), blur=8, op=0.45)))
        xx += wch
    return out, xx


def _vdoc_mblur_h(im, amt):
    if amt < 1.0:
        return im
    acc = None
    for i in range(5):
        o = Image.new("RGBA", (im.width + int(amt) + 2, im.height), (0, 0, 0, 0))
        o.paste(im, (int(amt * i / 4), 0))
        a = np.asarray(o, np.float32)
        acc = a if acc is None else acc + a
    return Image.fromarray((acc / 5.0).astype(np.uint8))


def _vdoc_year_overlay(fr, lt, digits, total_w, info_lines, at, x0, y0, dur, side="left", info_font=None, fade_out=False):
    fade = 1.0 - ease_in_out((lt - (dur - 0.35)) / 0.25) if fade_out else 1.0
    if lt < at or fade <= 0.01:
        return fr
    w, h = fr.size
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Side or full scrim
    k_sc = ease_in_out((lt - at) / 0.4)
    xx = np.linspace(0.0, 1.0, w)[None, :] * np.ones((h, 1))
    if side == "right":
        xx = 1.0 - xx
    z = np.zeros((h, w, 4), np.uint8)
    z[..., 3] = (np.clip(1.0 - xx / 0.65, 0.0, 1.0) ** 1.5 * 0.62 * k_sc * 255).astype(np.uint8)
    lay.alpha_composite(Image.fromarray(z))
    tb = lt - (at + 0.18)
    if tb > 0 and info_lines:
        box_w = min(780, w - 160)
        bw = int(box_w * ease_out_cubic(tb / 0.35))
        bx = clamp(x0 + 30, 60, max(60, w - box_w - 60))
        by = y0 + (195 if h <= 1100 else 185)
        lay.alpha_composite(Image.new("RGBA", (max(1, bw), 144), (0, 0, 0, 125)), (int(bx), int(by)))
        rng = np.random.default_rng(3)
        f = info_font or _vdoc_font("Montserrat.ttf", 28, 600)
        d = ImageDraw.Draw(lay)
        for li, line in enumerate(info_lines[:2]):
            line = str(line).upper()
            order = rng.permutation(max(1, len(line)))
            shown = set(order[: int(len(line) * clamp((tb - 0.1 - li * 0.08) / 0.32, 0.0, 1.0))])
            cx_t = bx + 26
            for i, ch in enumerate(line):
                if i in shown:
                    d.text((cx_t, by + 26 + li * 48), ch, font=f, fill=(255, 255, 255, 238))
                cx_t += f.getlength(ch) + 2
    n = len(digits)
    for k in range(n):
        idx = n - 1 - k
        ts = lt - (at + k * 0.14)
        if ts <= 0:
            continue
        dx, im = digits[idx]
        p = ease_out_cubic(ts / 0.30)
        _vdoc_put(lay, _vdoc_mblur_h(im, 65 * (1.0 - p)), x0 + dx + im.width / 2 + 80 * (1.0 - p), y0 + im.height / 2, alpha=clamp(ts / 0.18, 0.0, 1.0))
    if fade < 0.999:
        lay = _vdoc_with_alpha(lay, fade)
    out = fr.convert("RGBA")
    out.alpha_composite(lay)
    return out.convert("RGB")


def _vdoc_glass_plate(img, pw, tape=True):
    phh = max(20, int(img.height * pw / max(1, img.width)))
    ph = img.resize((pw, phh), RESAMPLE).convert("RGBA")
    g = Image.new("RGBA", (pw + 64, phh + 64), (255, 255, 255, 22))
    dd = ImageDraw.Draw(g)
    dd.rectangle([0, 0, g.width - 1, g.height - 1], outline=(240, 235, 225, 145), width=3)
    g.alpha_composite(ph, (32, 32))
    if tape:
        for (tx, ty, ta) in ((0, 0, 40), (g.width - 130, g.height - 56, 40)):
            t2 = Image.new("RGBA", (155, 44), (235, 228, 210, 72)).rotate(ta, expand=True)
            g.alpha_composite(t2, (max(0, min(g.width - t2.width, tx - 16)), max(0, min(g.height - t2.height, ty - 24))))
    return _vdoc_shadowed(g, off=(18, 24), blur=16, op=0.68)


def _vdoc_b_card(head, lines, w=1160):
    bf = _vdoc_font("Montserrat.ttf", 30 if w >= 950 else 26, 500)
    h = 98 + 46 * max(1, len(lines)) + 34
    n = _vdoc_fbm(h, w, 21, (60, 15, 4), (0.5, 0.3, 0.2))
    a = np.clip(0.66 + 0.24 * (n - 0.5), 0.0, 1.0)
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    a *= (_vdoc_noise(h, w, 6, 22) * 14 < edge)
    im = Image.fromarray((np.dstack([np.full((h, w), 0.06), np.full((h, w), 0.045), np.full((h, w), 0.03), a]) * 255).astype(np.uint8))
    if head:
        for _, x, li in _vdoc_make_letters(head, _vdoc_fit_cinzel(head, 48 if w >= 950 else 38, w - 64))[0]:
            im.alpha_composite(li, (int(26 + x) - 8, 6))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((34, 98 + i * 46), l, font=bf, fill=(240, 238, 232, 242))
    return im


def _vdoc_gridshatter(out_fr, gold_tex, p, seed=5):
    w, h = out_fr.size
    cols, rows = 5, 3
    cw, ch = w / cols, h / rows
    rng = np.random.default_rng(seed)
    dl = rng.uniform(0.0, 0.12, cols * rows)
    fl = rng.random(cols * rows) < 0.5

    def _lines(img, k):
        d = ImageDraw.Draw(img)
        for i in range(1, cols):
            x = int(i * cw)
            d.line([(x, 0), (x, int(h * k))], fill=(222, 178, 96), width=3)
        for j in range(1, rows):
            y = int(j * ch)
            d.line([(0, y), (int(w * k), y)], fill=(222, 178, 96), width=3)
        return img

    def _flash_col(q):
        st = [(1.0, 0.98, 0.92), (1.0, 0.86, 0.45), (0.95, 0.55, 0.25), (0.85, 0.35, 0.50)]
        i = min(int(q * 3), 2)
        f = q * 3 - i
        return tuple(int(255 * (st[i][k] + (st[i + 1][k] - st[i][k]) * f)) for k in range(3))

    if p < 0.25:
        return _lines(out_fr.copy(), ease_in_out(p / 0.25))
    if p < 0.65:
        q = (p - 0.25) / 0.40
        canvas = gold_tex.copy()
        for j in range(rows):
            for i in range(cols):
                k = j * cols + i
                qi = ease_in_out((q - dl[k]) / 0.75)
                box = (int(i * cw), int(j * ch), int((i + 1) * cw), int((j + 1) * ch))
                tile = out_fr.crop(box)
                sc = 1.0 + 0.14 * qi
                tw = abs(math.cos(math.pi * qi * (0.5 if fl[k] else 0.2))) * sc
                face = tile if (not fl[k] or qi < 0.5) else gold_tex.crop(box)
                t2 = face.resize((max(2, int(tile.width * tw)), max(2, int(tile.height * sc))), BICUBIC)
                canvas.paste(t2, (int((box[0] + box[2]) / 2 - t2.width / 2), int((box[1] + box[3]) / 2 - t2.height / 2)))
        return _lines(canvas, 1.0)
    q = (p - 0.65) / 0.35
    smear_w = max(8, int(w / (1.0 + 48.0 * (q ** 2))))
    smeared = out_fr.resize((smear_w, h), Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR).resize((w, h), Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR)
    return Image.blend(smeared, Image.new("RGB", (w, h), _flash_col(q)), q ** 1.5)


def _vdoc_tvoff(src, p):
    w, h = src.size
    out = Image.new("RGB", (w, h), (0, 0, 0))
    if p < 0.60:
        q = (p / 0.60) ** 3
        hh = max(3, int(h * (1.0 - q)))
        f = Image.blend(src.resize((w, hh), BICUBIC), Image.new("RGB", (w, hh), (255, 250, 240)), 0.7 * q)
        out.paste(f, (0, h // 2 - hh // 2))
        return out
    q = ease_in_out((p - 0.60) / 0.40)
    ww = max(2, int(w * (1.0 - q)))
    ImageDraw.Draw(out).rectangle([w // 2 - ww // 2, h // 2 - 2, w // 2 + ww // 2, h // 2 + 2], fill=(255, 250, 240))
    return Image.blend(out, out.filter(ImageFilter.GaussianBlur(8)), 0.5)


def draw_story_diagram(canvas, sh, u, beat_p, cx_safe, w, h, is_vert, font_head, font_mono, font_mono_sm):
    """Full-bleed animated code-drawn diagram module (elevation, line, seismograph, bars, dna)."""
    draw = ImageDraw.Draw(canvas)
    dtype = sh.get("diagram_type", "line")
    draw_red_tag(draw, sh.get("tag", "DATA EVIDENCE"), cx_safe, int(h * 0.16) if is_vert else 88, font_mono_sm, bg=PALETTE["red"])
    draw.text((cx_safe, int(h * 0.23) if is_vert else 155), sh.get("headline", ""), fill=PALETTE["gold"], anchor="mm", font=font_head)
    draw.text((cx_safe, int(h * 0.275) if is_vert else 205), sh.get("subline", ""), fill=PALETTE["bone"], anchor="mm", font=font_mono_sm)

    gx0 = (110 if is_vert else 190)
    gx1 = (900 if is_vert else w - 190)
    gy0 = (int(h * 0.34) if is_vert else 265)
    gy1 = (int(h * 0.70) if is_vert else h - 220)
    gw, gh = gx1 - gx0, gy1 - gy0

    # Grid backdrop
    for gx in range(gx0, gx1 + 1, max(40, gw // 6)):
        draw.line([(gx, gy0), (gx, gy1)], fill=(66, 62, 55), width=2)
    for gy in range(gy0, gy1 + 1, max(40, gh // 5)):
        draw.line([(gx0, gy), (gx1, gy)], fill=(66, 62, 55), width=2)
    draw.rectangle([gx0, gy0, gx1, gy1], outline=PALETTE["gold"], width=3)

    if dtype == "bars":
        items = sh.get("bars", [["GROUP A", 0.62], ["GROUP B", 0.36], ["UNKNOWN", 0.02]])
        row_h = gh // max(1, len(items))
        prog = ease_out_cubic(u * 1.4)
        for bi, (lbl, frac) in enumerate(items[:5]):
            by = gy0 + bi * row_h + row_h // 2
            draw.text((gx0 + 18, by - 28), str(lbl), fill=PALETTE["bone"], anchor="lm", font=font_mono_sm)
            bw = int((gw - 118) * clamp(float(frac), 0.02, 1.0) * prog)
            col = PALETTE["red"] if bi == 0 else PALETTE["gold"]
            draw.rectangle([gx0 + 18, by, gx0 + 18 + bw, by + 34], fill=col)
            draw.text((gx0 + 30 + bw, by + 17), f"{int(round(float(frac) * 100))}%", fill=PALETTE["bone"], anchor="lm", font=font_mono_sm)
    elif dtype == "dna":
        # Stylized animated double helix strand split
        steps = 44
        prog_steps = max(2, int(steps * clamp(u * 1.45, 0.05, 1.0)))
        pts_a, pts_b = [], []
        mid_y = (gy0 + gy1) // 2
        amp = gh * 0.28
        for i in range(prog_steps):
            ft = i / float(steps - 1)
            px = gx0 + 28 + ft * (gw - 56)
            ang = ft * math.pi * 4.5 + u * 2.2
            pts_a.append((px, mid_y + math.sin(ang) * amp))
            pts_b.append((px, mid_y - math.sin(ang) * amp))
        for i in range(0, len(pts_a), 2):
            draw.line([pts_a[i], pts_b[i]], fill=(120, 112, 98), width=3)
        draw.line(pts_a, fill=PALETTE["gold"], width=7)
        draw.line(pts_b, fill=PALETTE["red"], width=7)
        for p in pts_a[-1:]:
            draw.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=PALETTE["gold"])
        for p in pts_b[-1:]:
            draw.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=PALETTE["red"])
    else:
        # elevation / line / seismograph
        raw_vals = sh.get("values")
        if raw_vals and len(raw_vals) >= 2:
            vals = [clamp(float(v), 0.0, 1.0) for v in raw_vals]
        elif dtype == "elevation":
            vals = [0.08, 0.14, 0.24, 0.42, 0.61, 0.78, 0.90, 0.84, 0.92, 0.72]
        elif dtype == "seismograph":
            rng = np.random.default_rng(77)
            vals = [0.5 + float(rng.uniform(-0.08, 0.08)) for _ in range(10)] + [0.92, 0.10, 0.84, 0.16, 0.68, 0.35, 0.56, 0.48, 0.51]
        else:
            vals = [0.22, 0.35, 0.48, 0.68, 0.82, 0.90, 0.86, 0.56, 0.34, 0.22]
        pts = [(gx0 + 24 + (gw - 48) * (i / (len(vals) - 1)), gy1 - 28 - (gh - 56) * v) for i, v in enumerate(vals)]
        n_draw = max(2, int(round(len(pts) * clamp(u * 1.4, 0.1, 1.0))))
        sub_pts = pts[:n_draw]
        if len(sub_pts) >= 2:
            draw.line(sub_pts, fill=PALETTE["red"] if dtype != "elevation" else PALETTE["gold"], width=9)
            tx, ty = sub_pts[-1]
            draw.ellipse([tx - 12, ty - 12, tx + 12, ty + 12], fill=PALETTE["red"], outline=PALETTE["bone"], width=3)
            if sh.get("diagram_peak") and (beat_p > 0.1 or u > 0.7):
                draw.text((clamp(tx, gx0 + 120, gx1 - 120), max(gy0 + 36, ty - 42)), sh["diagram_peak"], fill=PALETTE["gold"], anchor="mm", font=font_mono_sm)


def _fmt_srt_ts(seconds):
    ms = max(0, int(round(seconds * 1000.0)))
    h = ms // 3600000
    m = (ms // 60000) % 60
    s = (ms // 1000) % 60
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def export_srt(shots, out_srt):
    cues = []
    for sh in shots:
        if sh.get("captions"):
            for ct0, ct1, ctxt in sh["captions"]:
                txt = str(ctxt).strip()
                if txt:
                    cues.append((float(ct0), float(ct1), txt))
        else:
            txt = str(sh.get("subtitle", "")).strip()
            if txt:
                cues.append((float(sh["t0"]), float(sh["t1"]), txt))
    os.makedirs(os.path.dirname(out_srt) or ".", exist_ok=True)
    lines = []
    for idx, (t0, t1, txt) in enumerate(cues, 1):
        lines.extend([str(idx), f"{_fmt_srt_ts(t0)} --> {_fmt_srt_ts(max(t0 + 0.1, t1))}", txt, ""])
    with open(out_srt, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return len(cues)


def export_sfx_cues(shots, duration, out_json, profile="vintage_mystery"):
    """Export sfx_cues.json compatible with .agents/skills/cinematic-film/scripts/build_sfx.py.

    Honors optional per-shot "sfx" lists in shots.json:
      "sfx": [{"type": "ticks", "at": 0.4, "gain": 0.45}, {"type": "heartbeat", "at": "beat", "gain": 0.55}]
    """
    cues = []
    for idx, sh in enumerate(shots):
        t0, t1 = float(sh["t0"]), float(sh["t1"])
        beat_rel = float(sh.get("beat", (t1 - t0) * 0.52))
        beat_t = t0 + beat_rel
        mod = sh.get("module", "polaroid")
        tr = sh.get("transition", "whip")
        if sh.get("sfx"):
            # Custom story-specific cues defined in shots.json
            for item in sh["sfx"]:
                at = item.get("at", 0.08)
                ct = beat_t if at == "beat" else (t1 - 0.25 if at == "end" else t0 + float(at))
                entry = {"type": item["type"], "t": round(max(0.0, min(duration - 0.05, ct)), 3), "gain": float(item.get("gain", 0.5))}
                if "dur" in item:
                    entry["dur"] = float(item["dur"])
                cues.append(entry)
        else:
            if mod == "title":
                cues.append({"type": "boom", "t": round(t0 + 0.05, 3), "gain": 0.55})
            elif mod in ("polaroid", "character", "quote"):
                cues.append({"type": "pop", "t": round(t0 + 0.08, 3), "gain": 0.42})
            elif mod in ("newspaper", "document", "explainer"):
                cues.append({"type": "slide", "t": round(t0 + 0.06, 3), "gain": 0.36})
            elif mod == "map":
                cues.append({"type": "whoosh", "t": round(t0 + 0.15, 3), "gain": 0.38})
                cues.append({"type": "pop", "t": round(min(t1 - 0.1, beat_t), 3), "gain": 0.45})
            elif mod == "board":
                cues.append({"type": "slide", "t": round(t0 + 0.1, 3), "gain": 0.36})
            elif mod == "diagram":
                cues.append({"type": "marker", "t": round(t0 + 0.1, 3), "gain": 0.40})
            elif mod == "desk":
                cues.append({"type": "slide", "t": round(t0 + 0.06, 3), "gain": 0.35})
            elif mod in ("living", "vintage_title", "plates"):
                cues.append({"type": "boom", "t": round(t0 + 0.05, 3), "gain": 0.55})
                if mod in ("vintage_title", "plates"):
                    cues.append({"type": "shimmer", "t": round(min(t1 - 0.1, beat_t), 3), "gain": 0.38})
            elif mod == "postcard":
                cues.append({"type": "pop", "t": round(t0 + 0.08, 3), "gain": 0.38})
            elif mod == "year":
                cues.append({"type": "impact", "t": round(t0 + 0.05, 3), "gain": 0.55})
                cues.append({"type": "shimmer", "t": round(min(t1 - 0.1, beat_t), 3), "gain": 0.36})
            elif mod in ("outro", "endcard"):
                cues.append({"type": "impact", "t": round(t0 + 0.05, 3), "gain": 0.5})
            if sh.get("stamp"):
                cues.append({"type": "stamp", "t": round(min(t1 - 0.1, beat_t), 3), "gain": 0.58})
            if mod in ("newspaper", "explainer"):
                cues.append({"type": "marker", "t": round(min(t1 - 0.1, beat_t), 3), "gain": 0.44})
        if idx < len(shots) - 1 and not sh.get("no_auto_transition_sfx"):
            if tr == "flash":
                cues.append({"type": "click", "t": round(max(0.0, t1 - 0.22), 3), "gain": 0.52})
                cues.append({"type": "impact", "t": round(max(0.0, t1 - 0.12), 3), "gain": 0.38})
            elif tr == "dip":
                cues.append({"type": "drop", "t": round(max(0.0, t1 - 0.4), 3), "gain": 0.40})
            elif tr == "grid":
                cues.append({"type": "whoosh", "t": round(max(0.0, t1 - 0.60), 3), "gain": 0.48})
                cues.append({"type": "boom", "t": round(max(0.0, t1 - 0.10), 3), "gain": 0.58})
            elif tr == "tvoff":
                cues.append({"type": "click", "t": round(max(0.0, t1 - 0.35), 3), "gain": 0.45})
                cues.append({"type": "drop", "t": round(max(0.0, t1 - 0.25), 3), "gain": 0.42})
            elif tr == "cut":
                cues.append({"type": "impact", "t": round(max(0.0, t1 - 0.04), 3), "gain": 0.46})
            else:
                cues.append({"type": "whoosh", "t": round(max(0.0, t1 - 0.26), 3), "gain": 0.32})
    cues.sort(key=lambda c: c["t"])
    # IMPORTANT: Only vintage_mystery gets subtle room_tone; modern tech/legal stories stay hiss-free!
    rt = [[0.0, round(duration, 3)]] if profile == "vintage_mystery" else []
    payload = {"duration": round(duration, 3), "profile": profile, "cues": cues, "room_tone": rt}
    os.makedirs(os.path.dirname(out_json) or ".", exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
    return len(cues)


def measure_loudnorm(audio_a, audio_b, filter_pre, target_lufs=-15.0):
    import re
    cmd = [
        "ffmpeg", "-v", "info", "-y",
        "-i", audio_a, "-i", audio_b,
        "-filter_complex", f"{filter_pre},loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr or "", re.S)
    if not m:
        return None
    return json.loads(m.group(0))


def render_reel(audio_path, shots_path, out_mp4, mode="9:16", srt_out=None, cues_out=None,
                probe_times=None, strip_spec=None, sfx_wav=None, no_subs=False, loudnorm=False,
                scenes_dir=None, masthead_default="THE HIMALAYAN ARCHIVE", sfx_profile="vintage_mystery",
                fps=24, use_score=False, glow=0.0):
    w, h = (1080, 1920) if mode == "9:16" else (1920, 1080)
    is_vert = mode == "9:16"
    fps = int(fps)
    scenes_dir = scenes_dir or os.path.join("assets", "scenes")
    os.makedirs(os.path.dirname(out_mp4) or ".", exist_ok=True)
    duration = probe_audio_duration(audio_path)
    with open(shots_path, "r", encoding="utf-8") as fh:
        shots = json.load(fh)
    if not shots:
        raise ValueError("shots.json must contain at least one shot.")

    raw_total = max(float(s["t1"]) for s in shots)
    t_scale = duration / raw_total if raw_total > 0 else 1.0
    for s in shots:
        s["t0"] = float(s["t0"]) * t_scale
        s["t1"] = float(s["t1"]) * t_scale
        s["beat"] = float(s.get("beat", (s["t1"] - s["t0"]) * 0.52)) * t_scale
        if "captions" in s:
            s["captions"] = [[float(c[0]) * t_scale, float(c[1]) * t_scale, c[2]] for c in s["captions"]]

    if srt_out:
        n_srt = export_srt(shots, srt_out)
        print(f"Exported SRT ({n_srt} cues) to {srt_out}", flush=True)
    if cues_out:
        n_cues = export_sfx_cues(shots, duration, cues_out, profile=sfx_profile)
        print(f"Exported SFX cues ({n_cues} cues, profile={sfx_profile}) to {cues_out}", flush=True)
    if (srt_out or cues_out) and not probe_times and not strip_spec and not out_mp4:
        return

    # Tighter mobile safe zone for 9:16: x in [80, 930] => center 505; y in [220, 1560]
    cx_safe = 505 if is_vert else w // 2
    safe_w = 810 if is_vert else w - 260

    desk = make_charcoal_desk(w, h)
    dust = make_dust_sheet(w + 180, h + 180)
    dust_scaled = (dust * 0.055).astype(np.float32)
    vig_mult = make_vignette_mult(w, h, opacity=0.68)
    frame_buf = np.empty((h, w, 3), dtype=np.float32)
    BILINEAR = Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR
    _SHADOW_CACHE.clear()

    pw_card, ph_card = (720, 520) if is_vert else (520, 380)
    mini_w, mini_h = (290, 210) if is_vert else (240, 175)

    # Preload archival backgrounds & polaroid photos
    bg_photos = {}
    card_photos = {}
    mini_photos = {}
    for s in shots:
        sid = s["id"]
        mod = s.get("module", "polaroid")
        if mod in ("title", "photo_full", "map", "explainer", "document", "timeline", "outro", "diagram"):
            darken = 0.42 if mod == "title" else 0.58 if mod in ("timeline", "document", "explainer", "outro") else 0.62 if mod == "diagram" else 0.24 if mod == "photo_full" else 0.16
            bg_photos[sid] = load_scene_image(sid, w, h, olive_grade=(mod == "newspaper"), darken=darken, scenes_dir=scenes_dir)
        elif mod == "newspaper":
            bg_photos[sid] = load_scene_image(sid, w, h, olive_grade=True, darken=0.52, scenes_dir=scenes_dir)
            card_photos[sid] = load_scene_image(sid, 640 if is_vert else 420, 340 if is_vert else 230, olive_grade=True, scenes_dir=scenes_dir)
        elif mod == "board":
            bg_photos[sid] = load_scene_image(sid, w, h, darken=0.45, scenes_dir=scenes_dir)
        card_photos.setdefault(sid, load_scene_image(sid, pw_card, ph_card, scenes_dir=scenes_dir))
        mini_photos[sid] = load_scene_image(sid, mini_w, mini_h, scenes_dir=scenes_dir)

    # Paper cards (cached once outside the frame loop for fast rendering)
    kraft_card = make_paper_card(820 if is_vert else 460, 360 if is_vert else 370, PALETTE["kraft"], seed=194211)
    parch_card = make_paper_card(820 if is_vert else 480, 400 if is_vert else 400, PALETTE["parchment"], seed=194212)
    doc_panel = make_paper_card(840 if is_vert else 760, 740 if is_vert else 460, PALETTE["parchment"], seed=194213, torn=True)
    news_panel = make_paper_card(860 if is_vert else 880, 960 if is_vert else 560, PALETTE["newsprint"], seed=194214, torn=True)
    expl_panel = make_paper_card(840 if is_vert else 800, 620 if is_vert else 430, PALETTE["parchment"], seed=194215, torn=True)
    map_lbl_card = make_paper_card(800 if is_vert else 540, 190 if is_vert else 140, PALETTE["kraft"], seed=194288)
    board_qcard = make_paper_card(350 if is_vert else 290, 210 if is_vert else 175, PALETTE["parchment"], seed=194299)
    outro_sum_card = make_paper_card(780 if is_vert else 640, 290 if is_vert else 200, PALETTE["kraft"], seed=194277)

    # Smooth vertical dark gradient scrim for photo_full lower editorial text
    scrim_y = np.linspace(0.0, 1.0, h, dtype=np.float32)
    scrim_a = np.clip((scrim_y - 0.44) / 0.34, 0.0, 1.0) ** 1.25 * 190.0
    scrim_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    scrim_rgba[..., 0] = 16
    scrim_rgba[..., 1] = 15
    scrim_rgba[..., 2] = 13
    scrim_rgba[..., 3] = scrim_a[:, None].astype(np.uint8)
    full_scrim = Image.fromarray(scrim_rgba, "RGBA")

    # Subtle top gradient for legibility of top case-tag on full-frame photos
    top_a = np.clip((0.24 - scrim_y) / 0.24, 0.0, 1.0) ** 1.3 * 120.0
    top_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    top_rgba[..., 0] = 16
    top_rgba[..., 1] = 15
    top_rgba[..., 2] = 13
    top_rgba[..., 3] = top_a[:, None].astype(np.uint8)
    full_top_scrim = Image.fromarray(top_rgba, "RGBA")
    full_combo_scrim = Image.alpha_composite(full_scrim, full_top_scrim)

    # Fonts (Georgia / Courier New Bold / Arial)
    font_hero = load_font(92 if is_vert else 66, bold=True, serif=True)
    font_big = load_font(64 if is_vert else 46, bold=True, serif=True)
    font_head = load_font(48 if is_vert else 36, bold=True, serif=True)
    font_quote = load_font(34 if is_vert else 26, bold=True, serif=True)
    font_mono = load_font(28 if is_vert else 22, bold=True, mono=True)
    font_mono_sm = load_font(22 if is_vert else 17, bold=True, mono=True)
    font_sub = load_font(30 if is_vert else 22, bold=False, serif=False)
    font_stamp = load_font(38 if is_vert else 28, bold=True, mono=True)
    font_mast = load_font(44 if is_vert else 34, bold=True, serif=True)
    font_qmark = load_font(120 if is_vert else 92, bold=True, serif=True)

    # Lazy-init Vintage Documentary assets only when a shot uses a vintage module or transition
    V_MODS = {"desk", "living", "postcard", "plates", "vintage_title", "year", "endcard"}
    V_TRANS = {"blurwash", "bfly", "grid", "tvoff"}
    uses_vdoc = any(
        s.get("module") in V_MODS
        or (s.get("module") in ("title", "outro") and s.get("style") == "vintage")
        or s.get("transition") in V_TRANS
        or s.get("in") in V_TRANS
        for s in shots
    )
    vdoc_g = {}
    vdoc_shots = {}
    if uses_vdoc:
        vw, vh = (1350, 2400) if is_vert else (2400, 1350)
        stamp_def = shots[0].get("stamp_pair", ["ARCHIVE", "1942"])
        if isinstance(stamp_def, str):
            parts = stamp_def.split()
            stamp_def = [parts[0] if parts else "ARCHIVE", parts[1] if len(parts) > 1 else "1942"]
        vdoc_g["parch"] = _vdoc_parchment(vw, vh, seed=3, stamp=stamp_def)
        vdoc_g["grunge"] = _vdoc_grunge(vw, vh, seed=5)
        vdoc_g["gold"] = _vdoc_gold_leaf(w, h, seed=31)
        vdoc_g["smoke"] = [_vdoc_smoke_sprite(ss) for ss in (11, 12, 13)]
        vdoc_g["ring_rng"] = np.random.default_rng(4).normal(0, 1, 200)
        rp = np.random.default_rng(12)
        vdoc_g["particles"] = [(float(rp.uniform(0, 1)), float(rp.uniform(0, 1)), int(rp.integers(0, 3)), float(rp.uniform(-25, 25)), float(rp.uniform(-18, -4))) for _ in range(34)]
        vdoc_g["qf"] = _vdoc_font("Quicksand.ttf", 48 if is_vert else 54, 600)
        vdoc_g["info_f"] = _vdoc_font("Montserrat.ttf", 25 if is_vert else 30, 600)
        vdoc_g["foot_f"] = _vdoc_font("Montserrat.ttf", 20 if is_vert else 22, 400)
        vdoc_g["sub_f"] = _vdoc_font("Montserrat.ttf", 42 if is_vert else 52, 500)

        def _vdoc_raw(photo_id):
            raw, ok = load_scene_raw(photo_id, scenes_dir=scenes_dir)
            if ok:
                return raw
            return load_scene_image(photo_id, w, h, scenes_dir=scenes_dir)

        all_sids = [x["id"] for x in shots]
        for idx_s, s in enumerate(shots):
            sid_s = s["id"]
            m_s = s.get("module", "polaroid")
            if m_s == "title" and s.get("style") == "vintage":
                m_s = "vintage_title"
            elif m_s == "outro" and s.get("style") == "vintage":
                m_s = "endcard"
            vc = {"mod": m_s}
            if m_s == "desk":
                dw_w, dw_h = (1690, 3000) if is_vert else (3000, 1700)
                dw = _vdoc_wood_desk(dw_w, dw_h).convert("RGBA")
                prints = s.get("prints") or [x for x in all_sids if x != sid_s][:6]
                slots = (
                    [(380, 760, 480, -9), (1290, 640, 420, 8), (420, 2120, 520, 5), (1280, 2180, 480, -7), (280, 1460, 360, 11), (1410, 1380, 360, -5)]
                    if is_vert else
                    [(620, 600, 600, -9), (2460, 430, 430, 8), (1720, 360, 640, 4), (2660, 930, 380, 11), (880, 1310, 760, 6), (2330, 1290, 700, -6)]
                )
                for pi, pk in enumerate(prints[:len(slots)]):
                    px_s, py_s, pw_s, pr_s = slots[pi]
                    c_im, _ = _vdoc_framed(_vdoc_grade(_vdoc_raw(pk), "bw" if pi % 2 == 0 else "sepia", 1.0, fade=0.12), pw_s, border=0.035, color=(238, 232, 218), radius=6, seed=pi, worn=False)
                    _vdoc_put(dw, c_im, px_s, py_s, ang=pr_s)
                _vdoc_put(dw, _vdoc_glasses(), 390 if is_vert else 640, 1840 if is_vert else 1020, scale=1.05 if is_vert else 1.25)
                tgt_id = s.get("target") or sid_s
                tgt_im = _vdoc_grade(_vdoc_raw(tgt_id), "bw", 0.78, fade=0.12)
                tgt_w = 820 if is_vert else 980
                tc_im, _ = _vdoc_framed(tgt_im, tgt_w, border=0.035, color=(238, 232, 218), radius=6, seed=7, worn=False)
                tx_d, ty_d = (845, 1460) if is_vert else (1550, 900)
                _vdoc_put(dw, tc_im, tx_d, ty_d, ang=-2)
                vc["desk"] = dw.convert("RGB")
                vc["tgt_xy"] = (tx_d, ty_d)
                y_cfg = s.get("year")
                if y_cfg is None and s.get("headline") and any(c.isdigit() for c in str(s.get("headline"))):
                    y_cfg = {"text": str(s["headline"])[:8], "at": 0.6, "info": [s.get("tag", ""), s.get("subline", "")]}
                if isinstance(y_cfg, dict) and y_cfg.get("text"):
                    digs, dw_t = _vdoc_make_digits(y_cfg["text"], size=160 if is_vert else 190)
                    vc["year"] = {"digits": digs, "tw": dw_t, "at": float(y_cfg.get("at", 0.6)), "info": y_cfg.get("info", [])}
            elif m_s == "living":
                img = _vdoc_grade(_vdoc_raw(sid_s), s.get("mode", "bw"), 0.82, fade=0.10)
                bw_l = int(w * 1.12)
                bh_l = max(int(h * 1.12), int(img.height * bw_l / max(1, img.width)))
                bw_l = max(bw_l, int(img.width * bh_l / max(1, img.height)))
                vc["base"] = img.resize((bw_l, bh_l), BICUBIC).convert("RGBA")
                yy_l = np.linspace(0.0, 1.0, h)[:, None]
                vc["mask"] = _vdoc_to_img(np.clip((yy_l - 0.30) / 0.35, 0.0, 1.0) * np.ones((1, w))).convert("L")
                lbl_txt = s.get("label") or s.get("tag")
                if lbl_txt:
                    vc["label"] = _vdoc_label(str(lbl_txt), size=36 if is_vert else 44)
                t_cfg = s.get("title")
                if not t_cfg and s.get("gold_title") and s.get("headline"):
                    t_cfg = {"text": s["headline"], "at": float(s.get("beat", 1.2))}
                if isinstance(t_cfg, dict) and t_cfg.get("text"):
                    vc["letters"], vc["tw"] = _vdoc_make_letters(str(t_cfg["text"]), _vdoc_fit_cinzel(str(t_cfg["text"]), 78 if is_vert else 102, safe_w))
                    vc["title_at"] = float(t_cfg.get("at", s.get("beat", 1.2)))
                smk = s.get("smoke", [])
                if smk is True:
                    smk = [[w * 0.32, h * 0.56, 0.85], [w * 0.72, h * 0.50, 0.70]]
                vc["smoke"] = smk if isinstance(smk, list) else []
            elif m_s == "postcard":
                lay = Image.new("RGBA", (vw, vh), (0, 0, 0, 0))
                photos_cfg = s.get("photos")
                if not photos_cfg:
                    sec = all_sids[idx_s + 1] if idx_s + 1 < len(all_sids) else sid_s
                    photos_cfg = [{"img": sid_s, "label": s.get("tag", "")}]
                    if s.get("layout") in ("hero_left", "hero_center", "wide_portrait") or s.get("photo2"):
                        photos_cfg.append({"img": s.get("photo2", sec)})
                layout_name = s.get("layout", "hero_left")
                if is_vert:
                    L = {"slots": [(640, 680, 760, -2.0), (830, 1080, 360, 4.0)], "text": (250, 1285), "cam": [(675, 1170, 0.96), (655, 1190, 1.02)], "fg": 1820}
                else:
                    L_MAP = {
                        "hero_left": {"slots": [(860, 640, 1000, 2), (1560, 900, 640, -3)], "text": (1470, 300), "cam": [(1130, 700, 0.97), (1180, 690, 1.03)], "fg": 980},
                        "wide_portrait": {"slots": [(800, 620, 1150, 2), (1760, 560, 430, -4)], "text": (1420, 1010), "cam": [(1150, 690, 0.95), (1190, 700, 1.01)], "fg": 1000},
                        "hero_center": {"slots": [(1000, 690, 1180, -1.5), (1830, 470, 420, -5)], "text": (1640, 860), "cam": [(1220, 700, 0.96), (1170, 690, 1.03)], "fg": 40},
                    }
                    L = L_MAP.get(layout_name, L_MAP["hero_left"])
                for pi, ph in enumerate(photos_cfg[:2]):
                    px_s, py_s, pw_s, pr_s = L["slots"][pi]
                    img = _vdoc_grade(_vdoc_raw(ph["img"]), "sepia", 1.1)
                    maxh = 680 if pi == 0 else 520
                    pw_fit = min(pw_s, max(120, int(maxh * img.width / max(1, img.height))))
                    card_im, (fw_s, fh_s) = _vdoc_framed(img, pw_fit, seed=2 + pi)
                    _vdoc_put(lay, card_im, px_s, py_s, ang=pr_s)
                    if ph.get("label"):
                        lb = _vdoc_label(str(ph["label"]), size=36 if is_vert else (44 if pi == 0 else 38), rot=pr_s)
                        lx = px_s - fw_s / 2 + lb.width / 2 + 10 if pi == 0 else px_s
                        _vdoc_put(lay, lb, lx, py_s + fh_s / 2 - 10)
                vc["photos"] = lay
                vc["L"] = L
                raw_lines = s.get("lines")
                if not raw_lines:
                    raw_lines = []
                    if s.get("headline"):
                        raw_lines.append({"text": s["headline"], "at": 0.15})
                    if s.get("subline"):
                        raw_lines.append({"text": s["subline"], "at": float(s.get("beat", 0.9))})
                built_lines = []
                qf = vdoc_g["qf"]
                asc_q, desc_q = qf.getmetrics()
                lh_q = int((asc_q + desc_q) * 1.3)
                for ln in raw_lines[:3]:
                    txt_list = ln["text"] if isinstance(ln["text"], list) else [str(ln["text"])]
                    wmax_q = max(120, int(max(qf.getlength(t_l) for t_l in txt_list)) + 24)
                    tim = Image.new("RGBA", (wmax_q + 20, lh_q * len(txt_list) + 20), (0, 0, 0, 0))
                    td = ImageDraw.Draw(tim)
                    for li_q, t_l in enumerate(txt_list):
                        td.text((13, 13 + li_q * lh_q), t_l, font=qf, fill=(20, 12, 5, 195))
                        td.text((10, 10 + li_q * lh_q), t_l, font=qf, fill=(244, 230, 202, 240))
                    built_lines.append((tim, float(ln.get("at", 0.1))))
                vc["lines"] = built_lines
                fg_im = Image.new("RGBA", (2800, 320), (0, 0, 0, 0))
                if s.get("fg_text"):
                    ImageDraw.Draw(fg_im).text((0, 0), str(s["fg_text"]), font=_vdoc_font("Quicksand.ttf", 130, 300), fill=(240, 225, 195, 42))
                vc["fg"] = fg_im
            elif m_s == "vintage_title":
                ttl = str(s.get("title") or s.get("headline") or "")
                pl_id = s.get("plate") or (sid_s if s.get("use_plate") else None)
                maxw_t = safe_w if is_vert else (1240 if pl_id else 1620)
                vc["letters"], vc["tw"] = _vdoc_make_letters(ttl, _vdoc_fit_cinzel(ttl, 82 if is_vert else 96, maxw_t))
                sub_t = s.get("sub") or s.get("subline")
                if sub_t:
                    sf_t = vdoc_g["sub_f"]
                    sw_t = int(sf_t.getlength(str(sub_t))) + 24
                    asc_s, desc_s = sf_t.getmetrics()
                    sim = Image.new("RGBA", (sw_t + 10, asc_s + desc_s + 20), (0, 0, 0, 0))
                    sd = ImageDraw.Draw(sim)
                    sd.text((12, 12), str(sub_t), font=sf_t, fill=(10, 8, 6, 130))
                    sd.text((10, 10), str(sub_t), font=sf_t, fill=(245, 242, 235, 255))
                    vc["sub"] = sim
                if pl_id:
                    vc["plate"] = _vdoc_glass_plate(_vdoc_grade(_vdoc_raw(pl_id), "sepia", 1.25), 480 if is_vert else 580)
            elif m_s == "plates":
                ps = s.get("plates")
                if not ps:
                    sec = all_sids[idx_s + 1] if idx_s + 1 < len(all_sids) else None
                    ps = [{"img": sid_s}] + ([{"img": sec, "ring_at": float(s.get("beat", 0.9))}] if sec else [])
                ps = ps[:2]
                vc["plates"] = []
                if is_vert:
                    defs = [(330, 560, 360, 6), (690, 680, 390, -5)] if len(ps) == 2 else [(cx_safe, 600, 520, -4)]
                else:
                    defs = [(560, 330, 560, 7), (1370, 520, None, -5)] if len(ps) == 2 else [(1370, 520, None, -5)]
                for p_it, (px_p, py_p, pw_p, pr_p) in zip(ps, defs):
                    img = _vdoc_grade(_vdoc_raw(p_it["img"]), "sepia", 1.2)
                    if pw_p is None:
                        pw_p = 460 if img.height > img.width else 620
                    vc["plates"].append((_vdoc_glass_plate(img, p_it.get("w", pw_p)), p_it.get("x", px_p), p_it.get("y", py_p), p_it.get("rot", pr_p), p_it.get("ring_at")))
                card_cfg = s.get("card")
                if not card_cfg and (s.get("headline") or s.get("subline") or s.get("bullets")):
                    c_lines = s.get("bullets") or ([s["subline"]] if s.get("subline") else [])
                    card_cfg = {"head": s.get("headline", ""), "lines": c_lines, "at": float(s.get("at", 0.25))}
                if card_cfg:
                    vc["card"] = _vdoc_b_card(card_cfg.get("head", ""), card_cfg.get("lines", []), w=820 if is_vert else 1200)
                    vc["card_at"] = float(card_cfg.get("at", 0.25))
            elif m_s == "year":
                img = _vdoc_grade(_vdoc_raw(sid_s), "sepia", 1.0, fade=0.06)
                bw_y = int(w * 1.12)
                bh_y = max(int(h * 1.12), int(img.height * bw_y / max(1, img.width)))
                bw_y = max(bw_y, int(img.width * bh_y / max(1, img.height)))
                vc["base"] = img.resize((bw_y, bh_y), BICUBIC).convert("RGBA")
                yy_y = np.linspace(0.0, 1.0, h)[:, None]
                vc["mask"] = _vdoc_to_img(np.clip((yy_y - 0.35) / 0.30, 0.0, 1.0) * np.ones((1, w))).convert("L")
                fm_y = np.clip(1.0 - np.linspace(0.0, 1.0, w)[None, :] / 0.16, 0.0, 1.0) * np.ones((h, 1))
                vc["fmask"] = _vdoc_to_img(fm_y).convert("L")
                y_cfg = s.get("year")
                if not isinstance(y_cfg, dict):
                    y_cfg = {"text": str(y_cfg or s.get("headline") or "1942"), "at": float(s.get("at", 0.35)), "side": "left" if is_vert else "right", "info": [s.get("tag", ""), s.get("subline", "")]}
                digs, dw_t = _vdoc_make_digits(y_cfg.get("text", "1942"), size=168 if is_vert else 200)
                vc["year"] = {"digits": digs, "tw": dw_t, "at": float(y_cfg.get("at", 0.35)), "side": y_cfg.get("side", "left" if is_vert else "right"), "info": y_cfg.get("info", [])}
                if s.get("foot"):
                    ff_y = vdoc_g["foot_f"]
                    fw_y = int(ff_y.getlength(str(s["foot"]))) + 20
                    asc_f, desc_f = ff_y.getmetrics()
                    fim = Image.new("RGBA", (fw_y, asc_f + desc_f + 16), (0, 0, 0, 0))
                    ImageDraw.Draw(fim).text((8, 8), str(s["foot"]), font=ff_y, fill=(240, 235, 225, 195))
                    vc["foot"] = fim
            elif m_s == "endcard":
                em = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                ed = ImageDraw.Draw(em)
                ttl = str(s.get("title") or s.get("headline") or "")
                sz_e = _vdoc_fit_cinzel(ttl, 96 if is_vert else 128, safe_w)
                ed.text((cx_safe, h // 2 - 20), ttl, font=_vdoc_font("Cinzel.ttf", sz_e, 600), fill=(250, 248, 242, 255), anchor="mm")
                sub_e = s.get("sub") or s.get("subline")
                if sub_e:
                    ed.text((cx_safe, h // 2 + 80), "  ".join(str(sub_e).upper().split(" ")), font=_vdoc_font("Montserrat.ttf", 24 if is_vert else 30, 600), fill=(225, 220, 210, 200), anchor="mm")
                vc["em"] = (em, em.filter(ImageFilter.GaussianBlur(18)))
            vdoc_shots[idx_s] = vc

    bed_wav = os.path.join(os.path.dirname(out_mp4) or ".", "cinema_score.wav" if use_score else "ambient_bed.wav")
    if not (sfx_wav and os.path.exists(sfx_wav)):
        if use_score:
            synthesize_cinema_score(bed_wav, duration, [s["t0"] for s in shots], [s.get("transition", "whip") for s in shots])
        else:
            synthesize_ambient_bed(bed_wav, duration, [s["t0"] for s in shots], [s.get("transition", "whip") for s in shots], profile=sfx_profile)

    total_frames = int(round(duration * fps))
    qa_indices = {
        int(total_frames * 0.10): "qa_frame_01.png",
        int(total_frames * 0.35): "qa_frame_02.png",
        int(total_frames * 0.57): "qa_frame_03.png",
        int(total_frames * 0.92): "qa_frame_04.png",
        int(total_frames * 0.992): "qa_frame_05.png",
    }
    # Auto 12-frame full-reel contact sheet covering ~4% to ~96% of the timeline
    cs_indices = [min(total_frames - 1, max(0, int(total_frames * (0.04 + 0.92 * i / 11.0)))) for i in range(12)]
    cs_set = set(cs_indices)
    cs_thumbs = {}

    # Optional probe / contact-strip mode (renders stills only, no full MP4 encode)
    probe_only = bool(probe_times or strip_spec)
    bed_input = sfx_wav if (sfx_wav and os.path.exists(sfx_wav)) else bed_wav

    target_lufs = -14.0 if use_score else -15.0
    if use_score:
        # Sidechain-duck warm score cleanly beneath voiceover (-22 dB bed feel)
        pre_mix_render = (
            "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][vk];"
            "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-8dB[sc];"
            "[sc][vk]sidechaincompress=threshold=0.025:ratio=3.5:attack=35:release=500:makeup=1:knee=4[sd];"
            "[vo][sd]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92:level=disabled"
        )
        pre_mix_meas = (
            "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][vk];"
            "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-8dB[sc];"
            "[sc][vk]sidechaincompress=threshold=0.025:ratio=3.5:attack=35:release=500:makeup=1:knee=4[sd];"
            "[vo][sd]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92:level=disabled"
        )
        audio_filter = f"{pre_mix_render}[aout]"
    else:
        bed_gain = "0.42" if (sfx_wav and os.path.exists(sfx_wav)) else "0.75"
        pre_mix_render = f"[1:a]volume=1.0[vo];[2:a]volume={bed_gain}[bed];[vo][bed]amix=inputs=2:duration=first:normalize=0"
        pre_mix_meas = f"[0:a]volume=1.0[vo];[1:a]volume={bed_gain}[bed];[vo][bed]amix=inputs=2:duration=first:normalize=0"
        audio_filter = f"{pre_mix_render}[aout]"

    if not probe_only and (loudnorm or use_score):
        stats = measure_loudnorm(audio_path, bed_input, pre_mix_meas, target_lufs=target_lufs)
        if stats:
            ln = (
                f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:"
                f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
                f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
                f"offset={stats['target_offset']}:linear=true,aresample=48000"
            )
            audio_filter = f"{pre_mix_render},{ln}[aout]"
            print(f"Loudnorm pass-1 measured {stats['input_i']} LUFS -> normalizing to {target_lufs} LUFS / -1.5 dBTP", flush=True)

    # Keep ffmpeg stderr in a log file (avoids pipe buffer deadlock on long renders!)
    proc = None
    ffmpeg_log_fh = None
    ffmpeg_log_path = os.path.join(os.path.dirname(out_mp4) or ".", "ffmpeg_render.log")
    if not probe_only:
        ffmpeg_log_fh = open(ffmpeg_log_path, "wb")
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
            "-i", audio_path,
            "-i", bed_input,
            "-filter_complex", audio_filter,
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k" if use_score else "160k", "-movflags", "+faststart", "-shortest",
            out_mp4,
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=ffmpeg_log_fh, stdout=subprocess.DEVNULL)

    shot_idx = 0
    if probe_only:
        pdir = os.path.join(os.path.dirname(out_mp4) or ".", "probe")
        os.makedirs(pdir, exist_ok=True)
        target_frame_map = {}
        if probe_times:
            for ts in [float(x) for x in probe_times.split(",") if x.strip()]:
                fi = max(0, min(total_frames - 1, int(round(ts * fps))))
                target_frame_map[fi] = f"t{ts:07.2f}.png"
        strip_frames_idx = []
        strip_meta = None
        if strip_spec:
            s0_s, s1_s, n_s = strip_spec.split(":")
            s0, s1, n_st = float(s0_s), float(s1_s), max(2, int(n_s))
            strip_frames_idx = [max(0, min(total_frames - 1, int(round((s0 + (s1 - s0) * i / (n_st - 1)) * fps)))) for i in range(n_st)]
            strip_meta = (s0, s1, n_st)
        needed = sorted(set(target_frame_map.keys()) | set(strip_frames_idx))
        frame_iter = needed
        strip_imgs = {}
    else:
        frame_iter = range(total_frames)
        target_frame_map = {}
        strip_frames_idx = []
        strip_meta = None
        strip_imgs = {}

    # Pre-cache static drop-shadow composites for expensive rotated cards per shot
    static_scene_cache = {}
    prev_shot_id = None

    try:
        for f in frame_iter:
            t_sec = f / float(fps)
            shot_idx = 0 if probe_only else shot_idx
            while shot_idx < len(shots) - 1 and t_sec >= shots[shot_idx]["t1"]:
                shot_idx += 1
            if not probe_only and f > 0 and f % 240 == 0:
                print(f"Progress: {f}/{total_frames} frames ({100.0 * f / total_frames:.1f}%)", flush=True)
            sh = shots[shot_idx]
            sid = sh["id"]
            mod = sh.get("module", "polaroid")
            layout = sh.get("layout", "100%")
            local_t = t_sec - sh["t0"]
            dur = max(0.1, sh["t1"] - sh["t0"])
            u = clamp(local_t / dur, 0.0, 1.0)
            beat_p = ease_out_cubic((local_t - sh["beat"]) / 0.35) if local_t >= sh["beat"] else 0.0
            in_p = ease_out_cubic(local_t / 0.45)

            tilt = -2.1 if shot_idx % 2 == 0 else 2.1

            # --- MODULE COMPOSITION ---
            if mod == "title" and sh.get("style") != "vintage":
                scene = bg_photos[sid].copy()
                draw = ImageDraw.Draw(scene)
                draw_red_tag(draw, sh.get("tag", "CASE FILE: 1942"), cx_safe, int(h * 0.30), font_mono)
                head_lines = wrap_lines(draw, sh.get("headline", ""), font_hero, safe_w)
                hy = int(h * 0.41)
                for li, ln in enumerate(head_lines[:2]):
                    draw.text((cx_safe, hy + li * 98), ln, fill=PALETTE["gold"], anchor="mm", font=font_hero)
                uy = hy + (len(head_lines[:2]) * 56) + 18
                uw = int((safe_w * 0.72) * ease_out_cubic(u * 2.2))
                draw.rectangle([cx_safe - uw // 2, uy, cx_safe + uw // 2, uy + 10], fill=PALETTE["red"])
                draw.text((cx_safe, uy + 58), sh.get("subline", ""), fill=PALETTE["bone"], anchor="mm", font=font_mono)
                if sh.get("stamp"):
                    draw_stamp(scene, sh["stamp"], cx_safe, uy + 170, -6.5, beat_p, font_stamp)

            elif mod == "photo_full":
                scene = Image.alpha_composite(bg_photos[sid].convert("RGBA"), full_combo_scrim).convert("RGB")
                draw = ImageDraw.Draw(scene)
                draw_red_tag(draw, sh.get("tag", ""), cx_safe, int(h * 0.16) if is_vert else 88, font_mono_sm, bg=PALETTE["orange_tag"])
                head_lines = wrap_lines(draw, sh.get("headline", ""), font_big, safe_w)
                hy = int(h * 0.62) if is_vert else int(h * 0.68)
                for li, ln in enumerate(head_lines[:2]):
                    draw.text((cx_safe + 3, hy + li * 70 + 3), ln, fill=(12, 10, 9), anchor="mm", font=font_big)
                    draw.text((cx_safe, hy + li * 70), ln, fill=PALETTE["gold"], anchor="mm", font=font_big)
                uy = hy + (len(head_lines[:2]) - 1) * 70 + 48
                uw = int((safe_w * 0.55) * max(0.15, beat_p if sh["beat"] < dur * 0.8 else in_p))
                draw.rectangle([cx_safe - uw // 2, uy, cx_safe + uw // 2, uy + 7], fill=PALETTE["red"])
                draw.text((cx_safe, uy + 40), sh.get("subline", ""), fill=PALETTE["bone"], anchor="mm", font=font_mono)
                if sh.get("stamp"):
                    draw_stamp(scene, sh["stamp"], cx_safe, int(h * 0.44), -8.0, beat_p, font_stamp)

            elif mod in ("polaroid", "character"):
                scene = desk.copy()
                # Faint split orientation: 60/40 photo top, 40/60 card top
                flipped = (layout == "40/60")
                if is_vert:
                    p_cy = int(h * (0.60 if flipped else 0.34))
                    c_cy = int(h * (0.31 if flipped else 0.60))
                    p_cx = c_cx = cx_safe
                else:
                    p_cx = int(w * (0.69 if flipped else 0.31))
                    c_cx = int(w * (0.29 if flipped else 0.71))
                    p_cy = c_cy = h // 2
                pol = build_polaroid_rgba(card_photos[sid], sh.get("tag", ""), font_mono_sm, dim_alpha=0.0)
                paste_with_shadow(scene, pol, p_cx, p_cy, angle_deg=tilt, cache_key=(sid, "pol", round(tilt, 1)))
                card_img = parch_card if mod == "character" else kraft_card
                paste_with_shadow(scene, card_img, c_cx, c_cy, angle_deg=-tilt * 0.6, cache_key=(mod, "card", round(-tilt * 0.6, 1)))
                draw = ImageDraw.Draw(scene)
                if mod == "character":
                    draw_red_tag(draw, sh.get("subject_tag", "DOSSIER SUBJECT"), c_cx, c_cy - 135, font_mono_sm, bg=PALETTE["red"])
                    draw_push_pin(draw, c_cx, c_cy - 178, r=12)
                head_lines = wrap_lines(draw, sh.get("headline", ""), font_head, card_img.width - 70)
                hy = c_cy - (42 if len(head_lines) == 1 else 68)
                for li, ln in enumerate(head_lines[:2]):
                    draw.text((c_cx, hy + li * 54), ln, fill=PALETTE["ink"], anchor="mm", font=font_head)
                draw.line([(c_cx - 220, c_cy + 14), (c_cx + 220, c_cy + 14)], fill=PALETTE["string_red"], width=3)
                sub_lines = wrap_lines(draw, sh.get("subline", ""), font_mono, card_img.width - 70)
                for li, ln in enumerate(sub_lines[:2]):
                    draw.text((c_cx, c_cy + 58 + li * 34), ln, fill=PALETTE["ink"], anchor="mm", font=font_mono)
                if sh.get("stamp"):
                    draw_stamp(scene, sh["stamp"], c_cx + 60, c_cy + 115, -8.5, beat_p, font_stamp)

            elif mod == "quote":
                scene = desk.copy()
                flipped = (layout == "40/60")
                if is_vert:
                    c_cy = int(h * (0.29 if flipped else 0.61))
                    p_cy = int(h * (0.61 if flipped else 0.31))
                    p_cx = c_cx = cx_safe
                else:
                    c_cx = int(w * (0.30 if flipped else 0.70))
                    p_cx = int(w * (0.70 if flipped else 0.30))
                    p_cy = c_cy = h // 2
                pol = build_polaroid_rgba(card_photos[sid], sh.get("tag", ""), font_mono_sm, dim_alpha=0.12)
                paste_with_shadow(scene, pol, p_cx, p_cy, angle_deg=tilt, cache_key=(sid, "qpol", round(tilt, 1)))
                paste_with_shadow(scene, parch_card, c_cx, c_cy, angle_deg=-tilt * 0.5, cache_key=("quote", "card", round(-tilt * 0.5, 1)))
                draw = ImageDraw.Draw(scene)
                draw.text((c_cx - parch_card.width // 2 + 54, c_cy - parch_card.height // 2 + 48), '"', fill=PALETTE["red"], anchor="mm", font=font_qmark)
                q_lines = wrap_lines(draw, sh.get("quote", sh.get("headline", "")), font_quote, parch_card.width - 110)
                qy = c_cy - ((len(q_lines) - 1) * 44) // 2 - 14
                for li, ln in enumerate(q_lines[:4]):
                    draw.text((c_cx, qy + li * 44), ln, fill=PALETTE["ink"], anchor="mm", font=font_quote)
                draw.line([(c_cx - 170, c_cy + 108), (c_cx + 170, c_cy + 108)], fill=PALETTE["red"], width=3)
                draw.text((c_cx, c_cy + 144), sh.get("subline", ""), fill=PALETTE["string_red"], anchor="mm", font=font_mono_sm)
                if sh.get("stamp"):
                    draw_stamp(scene, sh["stamp"], c_cx + 110, c_cy - 110, 9.0, beat_p, font_stamp)

            elif mod == "map":
                scene = bg_photos[sid].copy()
                # Olive parchment wash over contour map
                ov = Image.new("RGBA", (w, h), (79, 80, 62, 70))
                scene = Image.alpha_composite(scene.convert("RGBA"), ov).convert("RGB")
                draw = ImageDraw.Draw(scene)
                # Subtle topo grid lines
                for gx in range(90, w, 150):
                    draw.line([(gx, 0), (gx, h)], fill=(201, 171, 128), width=1)
                for gy in range(180, h, 180):
                    draw.line([(0, gy), (w, gy)], fill=(201, 171, 128), width=1)
                pts = [(220, 1080), (355, 920), (495, 810), (545, 650), (630, 520)] if is_vert else [(260, 540), (460, 410), (660, 340), (850, 260)]
                route_p = clamp(u * 1.45, 0.0, 1.0)
                draw_dashed_path(draw, pts, route_p, PALETTE["red"], width=8, dash=22, gap=14)
                dest_x, dest_y = pts[-1]
                start_x, start_y = pts[0]
                draw.ellipse([start_x - 10, start_y - 10, start_x + 10, start_y + 10], fill=PALETTE["gold"], outline=PALETTE["ink"], width=3)
                if sh.get("map_start_label"):
                    draw.text((start_x + 18, start_y + 38), sh["map_start_label"], fill=PALETTE["bone"], anchor="mm", font=font_mono_sm)
                if beat_p > 0.05 or route_p > 0.85:
                    rp = max(beat_p, clamp((route_p - 0.85) / 0.15, 0.0, 1.0))
                    ring_r = int(28 + 46 * rp)
                    draw.ellipse([dest_x - ring_r, dest_y - ring_r, dest_x + ring_r, dest_y + ring_r], outline=PALETTE["red"], width=6)
                    draw_push_pin(draw, dest_x, dest_y - 8, r=16)
                    draw.text((dest_x, dest_y - 68), sh.get("map_label", "ROOPKUND 5,029M"), fill=PALETTE["gold"], anchor="mm", font=font_mono_sm)
                draw_red_tag(draw, sh.get("tag", "NANDA DEVI RESERVE"), cx_safe, 265 if is_vert else 70, font_mono)
                paste_with_shadow(scene, map_lbl_card, cx_safe, 1255 if is_vert else h - 150, angle_deg=-1.5, cache_key=("map", "lbl"))
                draw = ImageDraw.Draw(scene)
                draw.text((cx_safe, (1255 if is_vert else h - 150) - 34), sh.get("headline", ""), fill=PALETTE["ink"], anchor="mm", font=font_head)
                draw.text((cx_safe, (1255 if is_vert else h - 150) + 34), sh.get("subline", ""), fill=PALETTE["ink"], anchor="mm", font=font_mono_sm)

            elif mod == "newspaper":
                scene = bg_photos[sid].copy()
                px, py = cx_safe, int(h * 0.45) if is_vert else h // 2
                paste_with_shadow(scene, news_panel, px, py, angle_deg=-1.6, cache_key=("news", "panel"))
                draw = ImageDraw.Draw(scene)
                nw, nh = news_panel.size
                x0, y0 = px - nw // 2 + 48, py - nh // 2 + 44
                x1 = px + nw // 2 - 48
                draw.text((px, y0 + 28), sh.get("masthead", masthead_default), fill=PALETTE["ink"], anchor="mm", font=font_mast)
                draw.line([(x0, y0 + 62), (x1, y0 + 62)], fill=PALETTE["ink"], width=5)
                draw.line([(x0, y0 + 72), (x1, y0 + 72)], fill=PALETTE["ink"], width=2)
                draw.text((px, y0 + 96), sh.get("tag", "SPECIAL DISPATCH  |  1942"), fill=PALETTE["string_red"], anchor="mm", font=font_mono_sm)
                draw.line([(x0, y0 + 118), (x1, y0 + 118)], fill=PALETTE["ink"], width=2)
                head_lines = wrap_lines(draw, sh.get("headline", ""), font_head, (x1 - x0))
                hy = y0 + 165
                for li, ln in enumerate(head_lines[:2]):
                    draw.text((px, hy + li * 54), ln, fill=PALETTE["ink"], anchor="mm", font=font_head)
                # Highlighter wipe across subline band
                hl_y = hy + len(head_lines[:2]) * 54 + 26
                draw_highlighter_bar(scene, x0 + 10, hl_y - 24, x1 - 10, hl_y + 24, beat_p)
                draw = ImageDraw.Draw(scene)
                draw.text((px, hl_y), sh.get("subline", ""), fill=(246, 240, 228) if beat_p > 0.3 else PALETTE["ink"], anchor="mm", font=font_mono_sm)
                # Olive-grade archival photo inside broadsheet
                pic = card_photos[sid]
                if pic.width > (x1 - x0):
                    pic = pic.resize((x1 - x0, int((x1 - x0) * 0.56)), RESAMPLE)
                pic_y = hl_y + 52
                scene.paste(pic, (px - pic.width // 2, pic_y))
                draw.rectangle([px - pic.width // 2, pic_y, px + pic.width // 2, pic_y + pic.height], outline=PALETTE["ink"], width=3)
                # Clean ruled newspaper column lines below photo
                line_y0 = pic_y + pic.height + 34
                mid_x = px
                for col_x0, col_x1 in [(x0, mid_x - 18), (mid_x + 18, x1)]:
                    for k in range(5):
                        ly = line_y0 + k * 24
                        if ly < py + nh // 2 - 42:
                            rw = (col_x1 - col_x0) - (42 if k == 4 else 0)
                            draw.rectangle([col_x0, ly, col_x0 + rw, ly + 8], fill=(92, 82, 68))

            elif mod == "explainer":
                scene = bg_photos[sid].copy()
                px, py = cx_safe, int(h * 0.45) if is_vert else h // 2
                paste_with_shadow(scene, expl_panel, px, py, angle_deg=1.1, cache_key=("expl", "panel"))
                draw = ImageDraw.Draw(scene)
                ew, eh = expl_panel.size
                x0, x1 = px - ew // 2 + 52, px + ew // 2 - 52
                y0 = py - eh // 2 + 50
                draw_red_tag(draw, sh.get("tag", "FORENSIC CHECKLIST"), px, y0 + 26, font_mono_sm, bg=PALETTE["red"])
                head_lines = wrap_lines(draw, sh.get("headline", ""), font_head, x1 - x0)
                hy = y0 + 128
                for li, ln in enumerate(head_lines[:2]):
                    draw.text((px, hy + li * 54), ln, fill=PALETTE["ink"], anchor="mm", font=font_head)
                hl_y = hy + len(head_lines[:2]) * 54 + 28
                draw_highlighter_bar(scene, x0 + 12, hl_y - 26, x1 - 12, hl_y + 26, beat_p)
                draw = ImageDraw.Draw(scene)
                draw.text((px, hl_y), sh.get("subline", ""), fill=(246, 240, 228) if beat_p > 0.25 else PALETTE["ink"], anchor="mm", font=font_mono)
                items = sh.get("bullets", ["- NO RIFLES OR AMMUNITION", "- NO MILITARY UNIFORMS", "- ONLY OLD LEATHER & WOOD"])
                by = hl_y + 92
                for bi, item in enumerate(items[:4]):
                    draw.text((x0 + 20, by + bi * 56), item, fill=PALETTE["ink"], anchor="lm", font=font_mono)

            elif mod == "document":
                scene = bg_photos[sid].copy()
                px, py = cx_safe, int(h * 0.45) if is_vert else h // 2
                paste_with_shadow(scene, doc_panel, px, py, angle_deg=-1.3, cache_key=("doc", "panel"))
                draw = ImageDraw.Draw(scene)
                dw, dh = doc_panel.size
                x0, x1 = px - dw // 2 + 56, px + dw // 2 - 56
                y0 = py - dh // 2 + 52
                draw.text((x0, y0 + 20), sh.get("doc_header", "CONFIDENTIAL DISPATCH  //  1942"), fill=PALETTE["string_red"], anchor="lm", font=font_mono_sm)
                draw.line([(x0, y0 + 48), (x1, y0 + 48)], fill=PALETTE["ink"], width=3)
                draw.text((x0, y0 + 96), sh.get("headline", ""), fill=PALETTE["ink"], anchor="lm", font=font_head)
                draw.text((x0, y0 + 150), sh.get("subline", ""), fill=PALETTE["ink"], anchor="lm", font=font_mono)
                # Typewritten body lines + animated black redaction bars
                lines_y = y0 + 225
                for li in range(6):
                    ly = lines_y + li * 48
                    draw.rectangle([x0, ly, x1 - (140 if li % 2 else 40), ly + 12], fill=(82, 70, 58))
                    if li in (1, 3, 4):
                        rp = clamp(u * 2.4 - (li * 0.22), 0.0, 1.0)
                        if rp > 0.02:
                            rx0 = x0 + (90 if li == 3 else 0)
                            rx1 = rx0 + int((380 if li != 4 else 460) * ease_out_cubic(rp))
                            draw.rectangle([rx0, ly - 10, rx1, ly + 22], fill=(16, 15, 14))
                if sh.get("stamp"):
                    draw_stamp(scene, sh["stamp"], px + 65, py + dh // 2 - 125, -10.5, beat_p, font_stamp)

            elif mod == "timeline":
                scene = bg_photos[sid].copy()
                draw = ImageDraw.Draw(scene)
                draw_red_tag(draw, sh.get("tag", "CASE TIMELINE"), cx_safe, 265 if is_vert else 65, font_mono)
                strip_x = 185 if is_vert else 230
                strip_w = 132 if is_vert else 108
                sy0, sy1 = (335, 1345) if is_vert else (115, h - 135)
                # 35mm black film strip with sprocket perforations
                draw.rectangle([strip_x - strip_w // 2, sy0, strip_x + strip_w // 2, sy1], fill=(18, 17, 15), outline=PALETTE["gold"], width=2)
                for hy_p in range(sy0 + 20, sy1 - 20, 44):
                    draw.rectangle([strip_x - strip_w // 2 + 12, hy_p, strip_x - strip_w // 2 + 28, hy_p + 20], fill=PALETTE["charcoal"])
                    draw.rectangle([strip_x + strip_w // 2 - 28, hy_p, strip_x + strip_w // 2 - 12, hy_p + 20], fill=PALETTE["charcoal"])
                # Animated red thread running down film strip center
                th_y1 = int(sy0 + 40 + (sy1 - sy0 - 80) * clamp(u * 1.4, 0.0, 1.0))
                draw.line([(strip_x, sy0 + 40), (strip_x, th_y1)], fill=PALETTE["red"], width=6)
                events = sh.get("events", [
                    ("1942", "LAKE DISCOVERED"),
                    ("WWII", "BRITISH SUSPICION"),
                    ("FIELD", "MILITARY THEORY FAILS"),
                    ("OPEN", "HOW DID THEY REACH?"),
                ])
                step_y = (sy1 - sy0 - 150) // max(1, len(events) - 1)
                for ei, (yr, desc) in enumerate(events[:4]):
                    ey = sy0 + 75 + ei * step_y
                    appear = ease_out_cubic(u * 3.0 - ei * 0.45)
                    if appear > 0.05:
                        draw_push_pin(draw, strip_x, ey, r=14)
                        card_x0 = strip_x + strip_w // 2 + 40
                        card_x1 = 920 if is_vert else w - 120
                        draw.rectangle([card_x0, ey - 54, card_x1, ey + 54], fill=PALETTE["kraft"], outline=PALETTE["ink"], width=3)
                        draw.text((card_x0 + 26, ey - 20), yr, fill=PALETTE["red"], anchor="lm", font=font_mono)
                        draw.text((card_x0 + 26, ey + 20), desc, fill=PALETTE["ink"], anchor="lm", font=font_mono_sm)

            elif mod == "board":
                scene = bg_photos[sid].copy()
                draw = ImageDraw.Draw(scene)
                draw_red_tag(draw, sh.get("tag", "EVIDENCE BOARD"), cx_safe, 265 if is_vert else 65, font_mono, bg=PALETTE["red"])
                hub = (cx_safe, 845) if is_vert else (cx_safe, h // 2)
                linked = sh.get("links", ["S07", "S08", "S13", "S14"])
                positions = (
                    [(255, 505), (765, 515), (260, 1175), (760, 1165)]
                    if is_vert else
                    [(255, 220), (1025, 220), (255, 500), (1025, 500)]
                )
                # Animated red threads from each pin to the central question card
                thr_p = clamp(u * 1.9, 0.0, 1.0)
                for (px, py) in positions:
                    tx = px + (hub[0] - px) * thr_p
                    ty = py + (hub[1] - py) * thr_p
                    draw.line([(px, py - 45), (tx, ty)], fill=PALETTE["string_red"], width=6)
                for idx_l, (lid, (px, py)) in enumerate(zip(linked, positions)):
                    mp = mini_photos.get(lid, card_photos[sid].resize((mini_w, mini_h), RESAMPLE))
                    pol = build_polaroid_rgba(mp, lid, font_mono_sm, add_tape=False)
                    paste_with_shadow(scene, pol, px, py, angle_deg=(-4.0 if idx_l % 2 == 0 else 4.0), cache_key=("board", lid, idx_l))
                    draw = ImageDraw.Draw(scene)
                    draw_push_pin(draw, px, py - mp.height // 2 - 4, r=12)
                # Central mystery card with red ink ring
                paste_with_shadow(scene, board_qcard, hub[0], hub[1], angle_deg=-2.0, cache_key=("board", "hub"))
                draw = ImageDraw.Draw(scene)
                draw.text((hub[0], hub[1] - 26), sh.get("headline", "WHY?"), fill=PALETTE["ink"], anchor="mm", font=font_head)
                draw.text((hub[0], hub[1] + 40), sh.get("subline", "EK SAATH MAUT"), fill=PALETTE["string_red"], anchor="mm", font=font_mono_sm)
                if beat_p > 0.05:
                    rr = int(130 + 25 * (1.0 - beat_p))
                    draw.ellipse([hub[0] - rr, hub[1] - rr // 2 - 20, hub[0] + rr, hub[1] + rr // 2 + 20], outline=PALETTE["red"], width=6)

            elif mod == "diagram":
                scene = bg_photos[sid].copy()
                draw_story_diagram(scene, sh, u, beat_p, cx_safe, w, h, is_vert, font_head, font_mono, font_mono_sm)

            elif mod == "outro" and sh.get("style") != "vintage":
                scene = bg_photos[sid].copy()
                draw = ImageDraw.Draw(scene)
                draw_red_tag(draw, sh.get("tag", "PART 1 COMPLETE"), cx_safe, int(h * 0.28), font_mono)
                draw.text((cx_safe, int(h * 0.38)), sh.get("headline", "PART TWO"), fill=PALETTE["gold"], anchor="mm", font=font_hero)
                uw = int((safe_w * 0.65) * ease_out_cubic(u * 2.0))
                uy = int(h * 0.445)
                draw.rectangle([cx_safe - uw // 2, uy, cx_safe + uw // 2, uy + 10], fill=PALETTE["red"])
                draw.text((cx_safe, uy + 54), sh.get("subline", "UP NEXT: KAUN THE YEH LOG?"), fill=PALETTE["bone"], anchor="mm", font=font_mono)
                # Case summary box inside safe zone
                sc_w, sc_h = outro_sum_card.size
                sc_y = int(h * 0.61) if is_vert else int(h * 0.64)
                paste_with_shadow(scene, outro_sum_card, cx_safe, sc_y, angle_deg=-1.2, cache_key=("outro", "sum"))
                draw = ImageDraw.Draw(scene)
                lines = sh.get("summary_lines", [
                    "CASE STATUS :  OPEN",
                    "REMAINS     :  HUNDREDS",
                    "ORIGIN      :  CENTURIES OLD",
                ])
                for li, ln in enumerate(lines):
                    draw.text((cx_safe - sc_w // 2 + 54, sc_y - 68 + li * 52), ln, fill=PALETTE["ink"], anchor="lm", font=font_mono)
                if sh.get("stamp"):
                    draw_stamp(scene, sh["stamp"], cx_safe + 90, sc_y + 105, -7.5, beat_p, font_stamp)

            elif shot_idx in vdoc_shots and vdoc_shots[shot_idx]["mod"] in ("desk", "living", "postcard", "vintage_title", "plates", "year", "endcard"):
                vc = vdoc_shots[shot_idx]
                vmod = vc["mod"]
                if vmod == "desk":
                    hold = max(0.3, dur - 0.75)
                    p_d = clamp((local_t - hold) / 0.75, 0.0, 1.0) ** 3
                    tx_d, ty_d = vc["tgt_xy"]
                    cx_d = (tx_d - 55 + 35 * clamp(local_t / hold, 0.0, 1.0)) * (1.0 - p_d) + tx_d * p_d
                    cy_d = (ty_d - 45 + 30 * clamp(local_t / hold, 0.0, 1.0)) * (1.0 - p_d) + ty_d * p_d
                    z0_d = 0.66 + 0.08 * ease_in_out(local_t / hold)
                    z_d = math.exp(math.log(z0_d) + (math.log(1.99) - math.log(z0_d)) * p_d)
                    scene = _vdoc_cam(vc["desk"], cx_d, cy_d, z_d, math.radians(-2) * -p_d, size=(w, h))
                    if vc.get("year"):
                        yv = vc["year"]
                        scene = _vdoc_year_overlay(scene, local_t, yv["digits"], yv["tw"], yv["info"], yv["at"], 90 if is_vert else 110, 420 if is_vert else 300, dur, side="left", info_font=vdoc_g["info_f"], fade_out=True)
                    scene = _vdoc_leaks(scene, t_sec, 0.30 * (1.0 - p_d))
                    if shot_idx == 0 and local_t < 0.45:
                        scene = Image.blend(Image.new("RGB", (w, h)), scene, ease_in_out(local_t / 0.45))
                elif vmod == "living":
                    base = vc["base"]
                    z1 = float(sh.get("zoom", 1.08))
                    dx_p = float(sh.get("pan", 40))
                    zb = max(w / base.width, h / base.height) * 1.04
                    far = _vdoc_cam(base, base.width / 2 + dx_p * u * 0.4, base.height / 2, zb * (1.0 + (z1 - 1.0) * 0.35 * ease_in_out(u)), size=(w, h))
                    near = _vdoc_cam(base, base.width / 2 + dx_p * u, base.height / 2, zb * (1.0 + (z1 - 1.0) * ease_in_out(u)), size=(w, h))
                    near.putalpha(vc["mask"])
                    scene = far.convert("RGB")
                    scene.paste(near, (0, 0), near)
                    if vc.get("smoke"):
                        s_rgba = scene.convert("RGBA")
                        _vdoc_smoke_layer(s_rgba, local_t, vc["smoke"], vdoc_g["smoke"])
                        scene = s_rgba.convert("RGB")
                    scene = Image.blend(scene, Image.new("RGB", (w, h)), float(sh.get("dark", 0.04)))
                    if sh.get("darken_at") and t_sec > float(sh["darken_at"]):
                        scene = Image.blend(scene, Image.new("RGB", (w, h)), 0.52 * ease_in_out((t_sec - float(sh["darken_at"])) / 1.0))
                    if vc.get("label"):
                        lat = float(sh.get("label_at", 0.35))
                        if local_t > lat:
                            sc_c = scene.convert("RGBA")
                            lb = vc["label"]
                            lx_l = (90 + lb.width / 2) if is_vert else (140 + lb.width / 2)
                            ly_l = 1280 if is_vert else (h - 145)
                            _vdoc_put(sc_c, lb, lx_l, ly_l, alpha=ease_in_out((local_t - lat) / 0.38))
                            scene = sc_c.convert("RGB")
                    if vc.get("letters"):
                        lay_t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                        _vdoc_converge(lay_t, vc["letters"], local_t, vc["title_at"], cx_safe - vc["tw"] / 2 if is_vert else 120, 920 if is_vert else 700, seed=9)
                        if sh.get("darken_at") and t_sec > float(sh["darken_at"]) + 0.6:
                            lay_t = _vdoc_with_alpha(lay_t, 1.0 - ease_in_out((t_sec - float(sh["darken_at"]) - 0.6) / 0.45))
                        sc_c = scene.convert("RGBA")
                        sc_c.alpha_composite(lay_t)
                        scene = sc_c.convert("RGB")
                elif vmod == "postcard":
                    L = vc["L"]
                    q_pc = local_t / max(3.5, dur)
                    (a0, b0, z0), (a1, b1, z1) = L["cam"]
                    ez = ease_in_out(q_pc)
                    cx_p = a0 + (a1 - a0) * ez
                    cy_p = b0 + (b1 - b0) * ez
                    z_p = z0 + (z1 - z0) * ez
                    bg_pc = _vdoc_cam(vdoc_g["parch"], vdoc_g["parch"].width / 2 + (cx_p - vdoc_g["parch"].width / 2) * 0.6, vdoc_g["parch"].height / 2 + (cy_p - vdoc_g["parch"].height / 2) * 0.6, z_p * 0.97, size=(w, h))
                    ph_pc = _vdoc_cam(vc["photos"], cx_p, cy_p, z_p, size=(w, h))
                    bg_pc.paste(ph_pc, (0, 0), ph_pc)
                    lay_pc = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                    tx_p, ty_p = sh.get("text_xy", L["text"])
                    yoff = 0
                    for im_l, at_l in vc["lines"]:
                        if local_t > at_l:
                            _vdoc_put(lay_pc, im_l, (tx_p - cx_p) * z_p + w / 2 + im_l.width / 2 * z_p, (ty_p + yoff - cy_p) * z_p + h / 2, scale=z_p, alpha=ease_in_out((local_t - at_l) / 0.42))
                        yoff += im_l.height + 10
                    sc_c = bg_pc.convert("RGBA")
                    sc_c.alpha_composite(lay_pc)
                    fl_pc = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                    fl_pc.paste(vc["fg"], (int(200 - 240 * q_pc - sh["t0"] * 20) % 400 - 200, L["fg"]), vc["fg"])
                    sc_c.alpha_composite(fl_pc)
                    scene = sc_c.convert("RGB")
                elif vmod == "vintage_title":
                    scene = _vdoc_cam(vdoc_g["grunge"], vdoc_g["grunge"].width / 2 + 28 * local_t, vdoc_g["grunge"].height / 2, 0.84 + 0.02 * local_t, size=(w, h))
                    lay_vt = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                    at_vt = float(sh.get("at", 0.05))
                    if vc.get("plate"):
                        px_v = (cx_safe + 10 * local_t) if is_vert else (1550 + 20 * local_t)
                        py_v = 560 if is_vert else 520
                        _vdoc_put(lay_vt, vc["plate"], px_v, py_v, scale=0.80, ang=6 - 1.5 * local_t)
                        _vdoc_chalk_ring(lay_vt, px_v + 4, py_v - 12, 240 if is_vert else 330, 290 if is_vert else 390, ease_in_out((local_t - at_vt - 0.4) / 0.45), vdoc_g["ring_rng"])
                        x0_vt = (cx_safe - vc["tw"] / 2) if is_vert else 110
                        y0_vt = 980 if is_vert else 560
                    else:
                        x0_vt = int(cx_safe - vc["tw"] / 2)
                        y0_vt = int(h * 0.44)
                    _vdoc_converge(lay_vt, vc["letters"], local_t, at_vt, x0_vt, y0_vt)
                    if vc.get("sub"):
                        wp = ease_in_out((local_t - float(sh.get("sub_at", at_vt + 0.65))) / 0.38)
                        if wp > 0.01:
                            sb = vc["sub"].crop((0, 0, max(1, int(vc["sub"].width * wp)), vc["sub"].height))
                            lay_vt.paste(sb, (int(x0_vt + 4), int(y0_vt + (74 if is_vert else 66))), sb)
                    sc_c = scene.convert("RGBA")
                    sc_c.alpha_composite(lay_vt)
                    scene = sc_c.convert("RGB")
                elif vmod == "plates":
                    scene = _vdoc_cam(vdoc_g["grunge"], vdoc_g["grunge"].width / 2 - 40 + 26 * local_t, vdoc_g["grunge"].height / 2, 0.84 + 0.02 * local_t, size=(w, h))
                    lay_pl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                    n_pl = len(vc["plates"])
                    for pi_l, (im_pl, px_pl, py_pl, pr_pl, r_at) in enumerate(vc["plates"]):
                        sx_pl = (-12 if pi_l == 0 and n_pl == 2 else 14) * local_t
                        _vdoc_put(lay_pl, im_pl, px_pl + sx_pl, py_pl, ang=pr_pl + (-1.0 if pr_pl > 0 else 1.2) * local_t)
                        if r_at is not None:
                            _vdoc_chalk_ring(lay_pl, px_pl + sx_pl, py_pl - 16, im_pl.width * 0.48, im_pl.height * 0.45, ease_in_out((local_t - float(r_at)) / 0.45), vdoc_g["ring_rng"], ang=6)
                    if vc.get("card") is not None:
                        cq = ease_out_cubic((local_t - vc["card_at"]) / 0.45)
                        if cq > 0.01:
                            _vdoc_put(lay_pl, vc["card"], cx_safe if is_vert else 680, (1160 if is_vert else 840) + 40 * (1.0 - cq), alpha=cq)
                    sc_c = scene.convert("RGBA")
                    sc_c.alpha_composite(lay_pl)
                    scene = sc_c.convert("RGB")
                elif vmod == "year":
                    base = vc["base"]
                    bw_y = base.width
                    zb_y = max(w / bw_y, h / base.height) * 1.04
                    far = _vdoc_cam(base, bw_y / 2 + 28 * u, base.height * 0.48, zb_y * (1.02 + 0.04 * ease_in_out(u)), size=(w, h))
                    near = _vdoc_cam(base, bw_y / 2 + 76 * u, base.height * 0.48, zb_y * (1.04 + 0.09 * ease_in_out(u)), size=(w, h))
                    near.putalpha(vc["mask"])
                    scene = far.convert("RGB")
                    scene.paste(near, (0, 0), near)
                    fg_y = _vdoc_cam(base, bw_y * 0.08, base.height * 0.6, zb_y * 2.1, size=(w, h)).filter(ImageFilter.GaussianBlur(26))
                    fg_y.putalpha(vc["fmask"])
                    scene.paste(fg_y, (int(-36 * u), 0), fg_y)
                    yv = vc["year"]
                    x0_y = (100 if is_vert else 1010) if yv["side"] == "right" else 100
                    if is_vert:
                        x0_y = 100
                    scene = _vdoc_year_overlay(scene, local_t, yv["digits"], yv["tw"], yv["info"], yv["at"], x0_y, 380 if is_vert else 230, dur, side=yv["side"], info_font=vdoc_g["info_f"], fade_out=False)
                    if vc.get("foot") and local_t > yv["at"] + 0.45:
                        sc_c = scene.convert("RGBA")
                        sc_c.alpha_composite(_vdoc_with_alpha(vc["foot"], ease_in_out((local_t - yv["at"] - 0.45) / 0.45)), (90 if is_vert else 110, 1290 if is_vert else h - 130))
                        scene = sc_c.convert("RGB")
                    scene = _vdoc_particles(_vdoc_leaks(scene, t_sec, 0.36), t_sec, vdoc_g["particles"])
                elif vmod == "endcard":
                    em, glow_e = vc["em"]
                    k_e = ease_in_out((local_t - 0.12) / 0.50) * (1.0 - ease_in_out((local_t - (dur - 0.40)) / 0.40))
                    sc_c = Image.new("RGB", (w, h), (10, 9, 8)).convert("RGBA")
                    for l_e, a_e in ((glow_e, 0.9), (glow_e, 0.6), (em, 1.0)):
                        sc_c.alpha_composite(_vdoc_with_alpha(l_e, a_e * k_e))
                    scene = sc_c.convert("RGB")

            else:
                scene = desk.copy()
                pol = build_polaroid_rgba(card_photos[sid], sh.get("tag", ""), font_mono_sm)
                paste_with_shadow(scene, pol, cx_safe, int(h * 0.36), angle_deg=tilt)

            # --- CONTINUOUS FILMED CAMERA DRIFT (vintage shots already animate their own camera) ---
            if shot_idx in vdoc_shots and vdoc_shots[shot_idx]["mod"] in ("desk", "living", "postcard", "year", "endcard"):
                frame_img = scene
            else:
                is_odd = shot_idx % 2 == 0
                u_e = ease_in_out(u)
                if mod == "outro":
                    base_zoom = 1.12 - 0.12 * u_e
                    eff_zoom = base_zoom
                else:
                    base_zoom = (1.00 + 0.05 * u_e) if is_odd else (1.05 - 0.05 * u_e)
                    eff_zoom = base_zoom + (0.065 * beat_p if mod in ("title", "photo_full") else 0.0)
                rot_deg = ((-0.38 + 0.76 * u_e) if is_odd else (0.38 - 0.76 * u_e)) + math.sin(t_sec * 0.75) * 0.12
                pan_x = (12.0 * u_e - 6.0) * (1.0 if is_odd else -1.0) + math.sin(t_sec * 0.9) * 3.5
                pan_y = math.cos(t_sec * 0.65) * 3.0
                inv_s = 1.0 / eff_zoom
                rad = math.radians(rot_deg)
                ca, sa = math.cos(rad) * inv_s, math.sin(rad) * inv_s
                cx_f, cy_f = w * 0.5, h * 0.5
                a_m, b_m = ca, -sa
                d_m, e_m = sa, ca
                c_m = cx_f - a_m * cx_f - b_m * cy_f + pan_x
                f_m = cy_f - d_m * cx_f - e_m * cy_f + pan_y
                frame_img = scene.transform((w, h), Image.Transform.AFFINE, (a_m, b_m, c_m, d_m, e_m, f_m), resample=BILINEAR)

            # --- INCOMING TRANSITION (blurwash / bfly) ---
            prev_tr = shots[shot_idx - 1].get("transition", "") if shot_idx > 0 else ""
            in_tr = sh.get("in") or ("blurwash" if prev_tr == "blurwash" else ("bfly" if (shot_idx in vdoc_shots and vdoc_shots[shot_idx]["mod"] in ("plates", "vintage_title")) else ""))
            if in_tr == "blurwash" and local_t < 0.34:
                q_in = ease_in_out(local_t / 0.34)
                cream_im = Image.new("RGB", (w, h), (214, 186, 140))
                z_in = 1.08 - 0.08 * ease_out_cubic(local_t / 0.34)
                frame_img = Image.blend(cream_im, _vdoc_cam(frame_img, w / 2, h / 2, z_in, size=(w, h)).filter(ImageFilter.GaussianBlur(22 * (1.0 - q_in))), q_in)
            elif in_tr == "bfly" and local_t < 0.48:
                q_in = ease_out_cubic(local_t / 0.48)
                z_in = math.exp(math.log(1.95) * (1.0 - q_in))
                if z_in > 1.005:
                    frame_img = _vdoc_cam(frame_img, w / 2, h / 2, z_in, size=(w, h)).filter(ImageFilter.GaussianBlur(8 * (z_in - 1.0)))

            if glow > 0.0:
                frame_img = apply_soft_glow(frame_img, glow)

            # --- FILM DUST (5.5% @ 12 fps), FLICKER (+/-1.5%), VIGNETTE (68%) in-place ---
            np.copyto(frame_buf, frame_img)
            f12 = int(t_sec * 12.0)
            dx, dy = (f12 * 137) % 160, (f12 * 211) % 160
            frame_buf += dust_scaled[dy:dy + h, dx:dx + w]
            frame_buf *= (1.0 + math.sin(f12 * 3.7) * 0.015)
            frame_buf *= vig_mult

            # --- TRANSITION OUT (whip, flash, dip, cut, blurwash, grid, tvoff) ---
            tr = sh.get("transition", "whip")
            tr_win = 0.60 if tr == "grid" else 0.45 if tr == "tvoff" else 0.34 if tr == "blurwash" else 0.25
            if local_t > dur - tr_win:
                tp = clamp((local_t - (dur - tr_win)) / tr_win, 0.0, 1.0)
                if tr == "cut":
                    pass
                elif tr == "flash":
                    frame_buf += 210.0 * math.sin(tp * math.pi)
                elif tr == "dip":
                    frame_buf *= (1.0 - tp)
                elif tr == "blurwash":
                    tmp_im = Image.fromarray(np.clip(frame_buf, 0, 255).astype(np.uint8), "RGB")
                    cream_im = Image.new("RGB", (w, h), (214, 186, 140))
                    bw_im = Image.blend(tmp_im.filter(ImageFilter.GaussianBlur(24 * tp)), cream_im, 0.90 * ease_in_out(tp))
                    np.copyto(frame_buf, bw_im)
                elif tr == "grid" and uses_vdoc:
                    tmp_im = Image.fromarray(np.clip(frame_buf, 0, 255).astype(np.uint8), "RGB")
                    np.copyto(frame_buf, _vdoc_gridshatter(tmp_im, vdoc_g["gold"], tp, seed=5 + shot_idx))
                elif tr == "tvoff":
                    tmp_im = Image.fromarray(np.clip(frame_buf, 0, 255).astype(np.uint8), "RGB")
                    np.copyto(frame_buf, _vdoc_tvoff(tmp_im, tp))
                else:
                    # Whip-push with directional horizontal motion blur
                    shift = int(tp * 76)
                    if 0 < shift < w:
                        frame_buf = np.roll(frame_buf, -shift, axis=1)
                    blur_px = 12.0 * math.sin(tp * math.pi)
                    if blur_px > 2.0:
                        frame_buf = apply_directional_blur(frame_buf, blur_px)
                    frame_buf *= (1.0 - 0.56 * math.sin(tp * math.pi))

            np.clip(frame_buf, 0, 255, out=frame_buf)
            final_img = Image.fromarray(frame_buf.astype(np.uint8), "RGB")

            # --- ROMANIZED HINGLISH SUBTITLES (skip when no_subs or shot.hide_sub avoids duplicate text!) ---
            shot_hide_sub = bool(sh.get("hide_sub", False))
            sub = "" if (no_subs or shot_hide_sub) else sh.get("subtitle", "").strip()
            if not no_subs and not shot_hide_sub and sh.get("captions"):
                sub = ""
                for ct0, ct1, ctxt in sh["captions"]:
                    if ct0 <= t_sec <= ct1:
                        sub = ctxt.strip()
                        break
            box_x0, box_x1 = (80, 930) if is_vert else (160, w - 160)
            prog_y = (1552 if is_vert else h - 18)
            if sub:
                box_y0, box_y1 = (1395, 1538) if is_vert else (h - 122, h - 30)
                strip = final_img.crop((box_x0, box_y0, box_x1, box_y1)).convert("RGBA")
                ov = Image.new("RGBA", strip.size, (16, 15, 13, 226))
                ImageDraw.Draw(ov).rectangle([0, 0, strip.width - 1, strip.height - 1], outline=PALETTE["gold"] + (235,), width=2)
                strip = Image.alpha_composite(strip, ov).convert("RGB")
                sdraw = ImageDraw.Draw(strip)
                lines = wrap_lines(sdraw, sub, font_sub, strip.width - 52)
                lh = 37 if is_vert else 28
                sy = strip.height // 2 - ((len(lines[:3]) - 1) * lh) // 2
                for idx_ln, ln in enumerate(lines[:3]):
                    sdraw.text((strip.width // 2, sy + idx_ln * lh), ln, fill=PALETTE["bone"], anchor="mm", font=font_sub)
                final_img.paste(strip, (box_x0, box_y0))
            if not no_subs:
                # Thin progress hairline inside safe zone
                pdraw = ImageDraw.Draw(final_img)
                pdraw.rectangle([box_x0, prog_y, box_x1, prog_y + 5], fill=(55, 50, 44))
                prog_x = int(box_x0 + (box_x1 - box_x0) * clamp(t_sec / max(0.1, duration), 0.0, 1.0))
                pdraw.rectangle([box_x0, prog_y, prog_x, prog_y + 5], fill=PALETTE["red"])

            if probe_only:
                pdir = os.path.join(os.path.dirname(out_mp4) or ".", "probe")
                if f in target_frame_map:
                    out_p = os.path.join(pdir, target_frame_map[f])
                    final_img.save(out_p)
                    print(f"Probe saved: {out_p}", flush=True)
                if f in strip_frames_idx:
                    strip_imgs[f] = final_img.copy()
                continue

            if f in qa_indices:
                qa_path = os.path.join(os.path.dirname(out_mp4) or ".", qa_indices[f])
                final_img.save(qa_path)
            if f in cs_set and f not in cs_thumbs:
                tw_cs, th_cs = (270, 480) if is_vert else (400, 225)
                th_img = final_img.resize((tw_cs, th_cs), RESAMPLE)
                ImageDraw.Draw(th_img).rectangle([0, 0, 96, 28], fill=(16, 15, 13))
                ImageDraw.Draw(th_img).text((8, 14), f"{t_sec:5.1f}s", fill=PALETTE["gold"], anchor="lm", font=font_mono_sm)
                cs_thumbs[f] = th_img

            proc.stdin.write(final_img.tobytes())

        if not probe_only and cs_thumbs:
            tw_cs, th_cs = (270, 480) if is_vert else (400, 225)
            cols, rows = 4, 3
            sheet = Image.new("RGB", (cols * tw_cs, rows * th_cs), (18, 17, 15))
            for i, fi in enumerate(cs_indices):
                if fi in cs_thumbs:
                    sheet.paste(cs_thumbs[fi], ((i % cols) * tw_cs, (i // cols) * th_cs))
            cs_path = os.path.join(os.path.dirname(out_mp4) or ".", "contact_sheet_12.jpg")
            sheet.save(cs_path, quality=88)
            print(f"Auto 12-frame contact sheet saved: {cs_path}", flush=True)

        if probe_only and strip_meta and strip_frames_idx:
            s0, s1, n_st = strip_meta
            cols = 4
            rows = (n_st + cols - 1) // cols
            tw, th = max(180, w // 3), max(180, h // 3)
            sheet = Image.new("RGB", (cols * tw, rows * th), (18, 17, 15))
            for i, fi in enumerate(strip_frames_idx):
                if fi in strip_imgs:
                    sheet.paste(strip_imgs[fi].resize((tw, th), RESAMPLE), ((i % cols) * tw, (i // cols) * th))
            pdir = os.path.join(os.path.dirname(out_mp4) or ".", "probe")
            sp = os.path.join(pdir, f"strip_{s0:06.2f}_{s1:06.2f}.jpg")
            sheet.save(sp, quality=88)
            print(f"Contact strip saved: {sp}", flush=True)
    except BrokenPipeError as exc:
        if ffmpeg_log_fh:
            ffmpeg_log_fh.flush()
            with open(ffmpeg_log_path, "r", encoding="utf-8", errors="replace") as lf:
                err = lf.read()[-2000:]
        else:
            err = ""
        raise RuntimeError(f"ffmpeg pipe closed early: {err}") from exc
    finally:
        if proc is not None:
            if proc.stdin:
                try:
                    proc.stdin.close()
                except OSError:
                    pass
            ret = proc.wait()
            if ffmpeg_log_fh:
                ffmpeg_log_fh.close()
            if ret != 0:
                with open(ffmpeg_log_path, "r", encoding="utf-8", errors="replace") as lf:
                    stderr_out = lf.read()[-2000:]
                raise RuntimeError(f"ffmpeg exited with code {ret}: {stderr_out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Vintage Dossier MP4 Renderer")
    parser.add_argument("--audio", required=True, help="Path to voiceover audio file (WAV/MP3/M4A)")
    parser.add_argument("--shots", default="shots.json", help="Path to shots JSON timeline")
    parser.add_argument("--out", default="output/reel.mp4", help="Output MP4 path")
    parser.add_argument("--mode", choices=["9:16", "16:9"], default="9:16", help="Canvas orientation")
    parser.add_argument("--srt", default="", help="Optional path to export .srt subtitles")
    parser.add_argument("--cues", default="", help="Optional path to export sfx_cues.json for build_sfx.py")
    parser.add_argument("--probe", default="", help="Comma-separated timestamps for fast PNG stills (skips MP4)")
    parser.add_argument("--strip", default="", help="t0:t1:n contact sheet of n frames (skips MP4)")
    parser.add_argument("--sfx", default="", help="Optional external SFX/bed WAV (e.g. from build_sfx.py)")
    parser.add_argument("--no-subs", action="store_true", help="Render clean caption-free MP4 (pair with burn_captions.py or --srt)")
    parser.add_argument("--loudnorm", action="store_true", help="Two-pass loudness normalization to -15 LUFS / -1.5 dBTP")
    parser.add_argument("--scenes", default="assets/scenes", help="Directory containing scene PNG/JPG assets")
    parser.add_argument("--masthead", default="THE HIMALAYAN ARCHIVE", help="Default fictional newspaper masthead")
    parser.add_argument("--sfx-profile", choices=["vintage_mystery", "tech_thriller", "corporate_legal", "none"], default="vintage_mystery", help="Story-matched ambient/SFX profile")
    parser.add_argument("--fps", type=int, choices=[24, 30], default=24, help="Frame rate (24 cinematic or 30 smooth)")
    parser.add_argument("--score", action="store_true", help="Synthesize warm low-passed (<2.5kHz) cello + felt-piano cinema score, sidechain-ducked to -14 LUFS stereo")
    parser.add_argument("--glow", type=float, default=0.0, help="Subtle film highlight glow intensity (0.0 to 0.25, e.g. 0.12)")
    args = parser.parse_args()
    render_reel(
        args.audio, args.shots, args.out, mode=args.mode,
        srt_out=args.srt or None, cues_out=args.cues or None,
        probe_times=args.probe or None, strip_spec=args.strip or None,
        sfx_wav=args.sfx or None, no_subs=args.no_subs, loudnorm=args.loudnorm,
        scenes_dir=args.scenes, masthead_default=args.masthead, sfx_profile=args.sfx_profile,
        fps=args.fps, use_score=args.score, glow=args.glow,
    )
    if args.probe or args.strip:
        print("Probe/strip review complete.")
    else:
        print(f"Rendered real MP4 to {args.out}")
