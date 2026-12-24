---
name: crime-doc-dossier-editor
description: Master editing, autonomous visual generation, and video production skill for "Vintage Dossier" crime, mystery, history, and investigative documentary videos. Use whenever the user asks for a Vintage Dossier edit plan, shot-by-shot documentary plan, or a rendered HD MP4 documentary video from a script and voiceover audio (defaulting to conversational Hinglish, with Hindi and English also supported). Automatically generates cohesive per-scene visuals without per-image approval prompts, synthesizes fallback textures/audio when needed, and renders strictly real H.264/AAC MP4 videos via Python and ffmpeg.
---

# Crime Doc Dossier Editor (Vintage Dossier — Antigravity Edition)

Create shot-by-shot edit plans or render complete 24 fps "Vintage Dossier" documentary MP4 videos (9:16 vertical or 16:9 HD) directly inside Google Antigravity from a script, voiceover audio, and automatically generated per-scene visuals.

## When to Use

  - The user asks to build a Vintage Dossier edit plan, Hinglish voiceover script, or shot list for a true-crime, mystery, history, or investigative explainer story (Indian or worldwide).
  - The user provides a script and voiceover audio (WAV/MP3/M4A/OGG) and asks to render a finished MP4 documentary video (1080x1920 vertical 9:16 or 1280x720 / 1920x1080 16:9).
  - The user wants archival photo sets, documentary anime plates, red-thread boards, vintage newspaper scenes, or timeline layouts in this aesthetic.
  - The user asks for Instagram Reel captions, YouTube Shorts descriptions, post text, titles, or hashtags for documentary, history, mystery, or multi-part explainer videos (see `references/social-media-delivery.md`).

## Standing User Preferences (Apply to EVERY Story Automatically)

1.  **Language & Voice Default:** Write all stories, narration scripts, subtitles, and series pitches in natural, conversational **Hinglish** (urban Indian tone blending everyday English terms with clear Hindi; spell out numbers/dates for TTS clarity) unless the user explicitly asks for pure Hindi or English. Match narration direction to a calm, deep, close-mic investigative archivist (0.9x-0.95x pace, dry mic, deliberate pauses; never loud news-anchor hype or horror whispering).
2.  **Hybrid Real-First + AI-Fallback Visuals (NO Approval Prompts):** Combine real archival photographs with cohesive AI fallback plates for best documentary realism:
    - **Priority 1 — Real Photos First:** Check any user-supplied photos first, then search **Wikimedia Commons** (`images.py` / `fetch_commons.py`) and **Library of Congress** leads (`research_dossier.py`) for real Public Domain / CC photos of real people, places, buildings, newspapers, and events (saving credits to `credits.json` / `credits.md`).
    - **Priority 2 — AI Fallback Only for Gaps:** For beats where no usable real archival photo exists (reconstructions, dramatic silhouettes, remote landscapes, abstract concepts — **never** fake AI portraits of real living people), automatically generate cohesive scene visuals via `image-generator` without pausing for per-image approval.
    - Save/normalize every beat's asset into `assets/scenes/S01.png` through `SNN.png` so real photos and AI plates blend under the same archival grade.
    - **Default style (Photorealistic Archival):** End every AI fallback prompt with `black and white archival photograph, film grain, scratches, soft vignette, no text, no watermark`.
    - **Optional style (Documentary Anime):** Only if the user requests anime/illustrated visuals, keep all scenes consistent and end every prompt with `moody monochrome vintage documentary anime illustration, muted sepia ink wash, atmospheric lighting, no text, no watermark`.
3.  **Strict Real MP4-Only Output:** Every rendered video deliverable MUST be a genuine H.264 + AAC `.mp4` (`libx264`, `-crf 23`, `-preset medium`, `-pix_fmt yuv420p`, `-c:a aac -b:a 160k`, `-movflags +faststart`). Never substitute or fall back to `.webm`.
4.  **Self-Healing Assets:** If `assets/textures/`, `assets/elements/`, or `assets/overlays/` are not present in the workspace, automatically generate matching procedural textures (`charcoal_desk_bg.jpg`, `parchment_aged.jpg`, `kraft_card.jpg`, `evidence_board_grey.jpg`, `dust_scratches.png`, `vignette_black.png`) via Python/Pillow/NumPy or generate transparent-background PNG cutouts via the built-in image generator before rendering.
5.  **Ask Platform & Duration First (Before Scripting):** Before writing ANY new script, ask the user two things if not already specified:
    - **Platform:** **YouTube (`16:9` HD)** or **Instagram Reels (`9:16` vertical)**?
    - **Length / Parts:** How long should the video be?
      - **YouTube (`16:9`):** Match the requested single-video duration (e.g., 5 min, 8 min, 10 min, 12 min) divided into ~60–180 s chapters.
      - **Instagram (`9:16`):** **Break the story into sequential parts where EACH part is ~1.5 minutes (`~85–95 seconds`, ~200–230 spoken words at `0.90x–0.95x` pace)** so every reel holds retention and pulls viewers to follow the page for the next part.
6.  **Mandatory Script Structure — Hook → Story → Twist + CTA:** EVERY script (and **every single Instagram part**) MUST follow this retention arc:
    - **Opening Hook (first 3–5 s):** Start immediately with a shocking fact, date, contradiction, or vivid cold-open moment. Never open with generic intros like *"Aaj hum baat karenge..."* or *"Hello dosto"*.
    - **Rising Story Body:** Tight, suspenseful investigative beats with one clear central question and escalating stakes.
    - **Closing Twist + CTA (final 8–12 s):** End with an unexpected reveal, unanswered paradox, or cliffhanger twist — immediately followed by a natural, crisp **Call to Action (CTA)** (for Instagram: *"Agla part miss na ho isliye page ko follow karo — Part Two mein milte hain."* / *"Follow for Part X"*; for YouTube: subscribe + next mystery tease).
7.  **Mandatory Script Review & Approval Gate:** After writing any script (before moving to voiceover generation, scene image generation, or video rendering), **ALWAYS show the complete script to the user for review and WAIT for explicit approval or edits.** Once the user approves the script, proceed smoothly (still generating per-scene images without per-image approval prompts).
8.  **Next-Level Cinema Motion, Pacing & Score Standards:**
    - **Fast Hook Pacing:** In the opening **8 seconds**, switch visual/motion beats every **2–3.5 seconds** (never hold one static opening shot for 7–8+ s). Keep the rest of the reel moving at tight **2.5–4.5 s** beats.
    - **Filmed Motion (Never Static):** Ease smoothly in and out on every move, keep a gentle handheld breathing pan drift during holds, add **directional motion blur** on fast whips, subtle **soft film glow** (`--glow 0.12`), and end with a **slow dramatic finale pull-back** revealing the connected evidence world. Prefer the companion `cinematic-film` Skia engine for single-world continuous camera glides.
    - **Full-Bleed Framing + Story Diagrams:** Fill 100% of the screen edge-to-edge with photos/maps/spreads/diagrams (avoid trapping every beat inside tiny boxes). Use the `diagram` module (`elevation`, `line`, `seismograph`, `bars`, `dna`) for animated data moments.
    - **Never Repeat Phrases:** Show every spoken phrase once on screen. Set `"hide_sub": true` on shots where a document, newspaper, quote, or diagram already displays those exact words.
    - **Optional Real Photos & Style Refs:** Right after presenting the Beat Table for approval, invite the user to attach **2–4 real photos** or **2–3 style reference screenshots** (optional).
    - **Tighter `9:16` Text Safe Zone:** Keep essential text inside **`x: 80–930`, `y: 220–1560`** while photos/maps bleed full edge-to-edge.
    - **Warm Organic Cinema Score (`--score`):** Prefer the deeply low-passed (`< 2.5 kHz`) **warm cello + soft felt-piano** score with **muffled air whooshes (`< 900 Hz`)**, soft paper brush, quiet shutter click, and damped sub-thump — sidechain-ducked smoothly to **`-14 LUFS` stereo**. Strictly avoid raw unfiltered white-noise hiss or shrill metallic risers.
    - **12-Frame Contact Sheet QA:** Automatically inspect the generated **`contact_sheet_12.jpg`** (4×3 grid covering the whole reel) before delivering any final MP4.
9.  **Mandatory Social Media Finishing (Cover/Thumbnail → Post Text):** Always finish every completed video package for its target social media platform by (a) creating the **Cover Photo (`1080×1920`, centered in the `1:1`/`4:5` grid safe zone for Instagram Reels / Shorts)** or **Thumbnail (`1280×720` for YouTube `16:9`)** first, and (b) immediately generating copy-ready, emoji-free **Social Media Post Text** (`TITLE`, `CAPTION`, `HASHTAGS` saved as `output/<Topic>_PartX_Post_Text.txt` and displayed) following `references/social-media-delivery.md`. Also follow `references/social-media-delivery.md` directly whenever the user asks for Reel captions, Shorts descriptions, titles, or hashtags.

## Visual Aesthetic and Palette

A detective's case file on a dark charcoal desk: sepia and black-and-white archival photos, torn kraft and parchment paper, masking tape, 35mm film strips, red push-pins, and red thread. Black is the vignette, and Evidence red is the only saturated accent (under 5% of the frame; no pink, neon, or modern flat UI).

  - **Charcoal desk:** `#252525` (main background)
  - **Ink brown:** `#3A2D22` (text on paper)
  - **Antique gold:** `#C9AB80` (headlines on charcoal)
  - **Bone text:** `#D6CEC2` (dates and body text on charcoal)
  - **Evidence red:** `#C8282C` (highlighter bars, ink rings, stamps, tags)
  - **String red:** `#B01F26` (red threads between pins, bylines)
  - **Olive grade:** `#4F503E` (newspaper shadow tint)

## Bundled Kit Assets (Optional Drop-In Paths)

When present inside this skill directory or project folder, prefer these real kit assets; otherwise auto-generate procedural equivalents:

  - `assets/textures/`: `charcoal_desk_bg.jpg`, `parchment_aged.jpg`, `kraft_card.jpg`, `ivory_photo_paper.jpg`, `orange_crumpled.jpg`, `newsprint_grey.jpg`, `grid_paper.jpg`, `evidence_board_grey.jpg`
  - `assets/elements/`: `torn_parchment_panel_tall.png`, `torn_kraft_note_large.png`, `torn_kraft_note_small.png`, `torn_newsprint_clipping.png`, `torn_letter_white.png`, `torn_label_orange.png`, `torn_name_card_white.png`, `masking_tape.png`, `push_pin_red.png`, `polaroid_frame_white.png`, `polaroid_frame_cream_aged.png`, `film_strip_35mm.png`, `ink_ring_red.png`, `ink_arrow_red.png`, `ink_underline_red.png`, `highlighter_bar_red.png`, `redaction_bar_black.png`, `stamp_frame_red_blank.png`
  - `assets/overlays/`: `vignette_black.png`, `dust_scratches.png`, `halftone_tile.png`
  - `assets/scenes/`: Auto-generated per-scene visuals `S01.png` through `SNN.png`

## Core Editing Rules

1.  **Chapters & Parts:** Break YouTube scripts into 60 to 180 second chapters answering one central question each, opening and closing on a 100% full-frame shot. For **Instagram Reels (`9:16`)**, always split the story into **~1.5 minute (`~85–95 s`) parts**, each opening with a strong **Hook** and closing with a **Twist + Follow CTA**.
2.  **Layout ratio:** Aim for ~70% full-frame (100%) shots and ~30% split shots (60/40). Never place two split shots back to back; alternate sides (`60/40` then `40/60`).
3.  **Never static:** Every shot has continuous camera drift (push 100 to 104% or pull 104 to 100%, alternating shot to shot, with subtle 0.3 to 0.5 degree rotation).
    - **16:9 YouTube:** Trigger a motion beat every 7 to 15 seconds (push-in to 112%, highlighter wipe, pin drop, thread draw, stamp slam, or photo focus dim).
    - **9:16 Vertical Reels:** Trigger a motion beat every 3 to 5 seconds, stack splits vertically (`60/40` = photo top 60%, text bottom 40%; `40/60` reversed), enlarge text by ~20%, and keep all critical text inside the mobile safe zone (`x: 60-960`, `y: 220-1600` on `1080x1920`).
4.  **Photo treatment:** Convert every photo to B&W with 20 to 35% sepia tint (default 28%), lifted blacks (~8%), soft drop shadow, and slight rotation (-6 to +6 degrees). Always trim 5 to 6% from bottom and right edges before framing into Polaroids to keep corners clean. Never generate fake photos of real living people or real newspaper logos; use fictional mastheads (e.g. `THE BOMBAY ARCHIVE`, `THE HIMALAYAN ARCHIVE`).
5.  **Modules:** Chapter title (100%), Character intro (60/40), Case-file profile (60/40), Photo slides/gallery (100%: Drop-in, Deal, Flip-through, or Zoom-through), Newspaper with olive grade (100%), Explainer article with red highlighter wipe (100%), Document/redaction/stamp (100%), Map with pin and ink ring (100%), Timeline along 35mm film strip and red thread (100%), Connection board with red threads (100%), Quote card (60/40), Diagram (`elevation`/`line`/`seismograph`/`bars`/`dna`), Outro case summary (100%), **plus ported Vintage Documentary looks (`9:16` & `16:9`)**: `desk` (wooden desk push-in), `living` (2.5D parallax + smoke + typewriter strip), `postcard` (aged parchment + postmark + handwriting), `vintage_title` (dark grunge + converging gold `Cinzel`), `plates` (taped glass plates + chalk ring), `year` (motion-blurred digits + light leaks + particles), and `endcard` (glowing `Cinzel` end card).
6.  **Transitions:** Use Whip-push + charcoal film bridge (10.1) for most cuts inside a chapter, Flash + shutter (10.4) for shocking reveals, Black dip through vignette (10.10) between acts, or **ported Vintage transitions**: `cut` (hard cut), `blurwash` (cream blur wash), `bfly` (3D fly-in), `grid` (5×3 gold-leaf shatter), and `tvoff` (CRT collapse). Avoid flat modern cross-dissolves.
7.  **Overlays:** Apply `dust_scratches.png` subtly (5 to 6% additive blend, offset at 12 fps so it never overpowers text), subtle exposure flicker (+/-1.5%), and `vignette_black.png` (65 to 72% opacity) on every frame.

## Workflow A: Shot-by-Shot Edit Plan

When the user asks for a script or edit plan (without rendering video):

0.  **Platform, length & approval gate:** If platform/duration are unspecified, ask **YouTube (`16:9`) or Instagram (`9:16`)** and target length first (Instagram automatically splits into **~1.5 min / ~85–95 s parts**). Present the completed script (**Hook → Body → Twist + CTA**) and **pause for user review & approval** before building final scene visuals or rendering.
1.  **Story map:** Chapter/part number, title, central question, duration, opening module, closing module.
2.  **Hinglish voiceover script:** TTS-ready with spelled-out numbers/dates, calm investigative delivery cues, labeled **Hook**, **Body**, **Twist**, and **Follow/Subscribe CTA**.
3.  **Shot list table:** Columns for `#`, `TC in`, `Dur`, `Layout`, `Module`, `On-screen text`, `Scene Asset (S01..SNN)`, `Build-in animation`, `Camera (drift + beat)`, `Transition out`, `SFX`.
4.  **Build notes:** Layer stack, Z-depths, and keyframe timing (at 24 fps) for complex shots (maps, timelines, connection boards, olive-grade newspapers).
5.  **Scene image prompts:** Complete cohesive prompts for `S01` through `SNN`, ending with the active style suffix.
6.  **QA pass:** Confirm 70/30 layout split, alternating splits, motion clock, safe zones (if 9:16), red-only accent (<5%), and fictional mastheads.

## Workflow B: Direct Autonomous HD MP4 Rendering (Antigravity Pipeline)

When the user provides a script and voiceover audio (e.g., `roopkund_part1.wav`) and asks to build the video:

1.  **Verify tools:** Run `ffprobe -version`, `ffmpeg -version`, and check Python packages (`pillow`, `numpy`, and optionally `opencv-python`). Install missing Python libraries cleanly with `pip install pillow numpy` if permitted.
2.  **Measure exact audio duration:** Read exact length in seconds with `ffprobe` and write `shots.json` mapping every scene (`S01`..`SNN`), timestamp range (`t0`, `t1`), layout, module, headline, Hinglish subtitle, transition, and motion beat timestamp to exact voiceover timing.
3.  **Generate ALL scene visuals automatically (NO per-image approval):** Generate `assets/scenes/S01.png` through `assets/scenes/SNN.png` sequentially or in parallel using the built-in image generator, matching every beat of the narration. Generate matching aspect ratios (`3:4` or `4:3` for Polaroids/cards, `9:16` for vertical full-frame backgrounds).
4.  **Prepare kit assets:** Use files in `assets/textures/`, `assets/elements/`, and `assets/overlays/` if present; otherwise let the Python renderer build procedural charcoal desk, aged parchment, kraft card, halftone, dust/scratches, and vignette layers automatically.
5.  **Synthesize vintage audio bed:** Never download external sound URLs. Synthesize a subtle warm drone (36.7 Hz / 55 Hz low-passed), sparse vinyl crackle, and timed transition whooshes/booms/stamps in pure NumPy into `output/ambient_bed.wav`, then mix cleanly beneath the voiceover (`amix=inputs=2:duration=first:normalize=0`).
6.  **Render 24 fps MP4 via stdin pipe:** Pipe raw RGB24 frames directly from Python into `ffmpeg` (`-c:v libx264 -crf 23 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart`) to `output/reel.mp4` at `1080x1920` (9:16) or `1280x720` (16:9). Do not write thousands of temporary PNG frames to disk.
7.  **Visual QA inspection:** Automatically export 4 keyframe PNGs (`output/qa_frame_01.png` to `output/qa_frame_04.png` across ~10%, 35%, 65%, 90% of the timeline) and visually inspect them to confirm crisp typography, no clipped corners or tofu glyphs, balanced safe zones, subtle dust, and consistent sepia treatment before reporting completion.
8.  **Social Media Delivery (Cover/Thumbnail + Post Text):** After QA passes, always generate the platform-matched **Cover Photo / Thumbnail** (`1080×1920` Reel cover or `1280×720` YouTube thumbnail), then write and save the emoji-free **Post Text** (`TITLE`, `CAPTION`, `HASHTAGS`) as `output/<Topic>_PartX_Post_Text.txt` and display it using `references/social-media-delivery.md`.

## Starter Project Folder Layout

    my-dossier-reel/
    ├── .agents/skills/crime-doc-dossier-editor/
    │   └── SKILL.md
    ├── assets/
    │   ├── scenes/          # Auto-generated S01.png .. SNN.png
    │   ├── textures/        # Optional real JPG kit textures
    │   ├── elements/        # Optional transparent PNG cutouts
    │   └── overlays/        # Optional dust_scratches.png, vignette_black.png
    ├── output/
    │   ├── reel.mp4
    │   └── qa_frame_01.png .. qa_frame_04.png
    ├── voiceover.wav        # Input Hinglish voiceover
    ├── shots.json           # Scene timing + text manifest
    └── render_dossier.py    # Starter Python + ffmpeg renderer below

## Sample `shots.json` Schema

    [
      {
        "id": "S01",
        "t0": 0.0,
        "t1": 4.2,
        "layout": "100%",
        "module": "title",
        "tag": "CASE FILE: 1942",
        "headline": "ROOPKUND",
        "subline": "BARF KE NEECHE KA RAAZ",
        "subtitle": "1942. Second World War apne peak par tha.",
        "stamp": "",
        "transition": "whip",
        "beat": 2.2
      },
      {
        "id": "S02",
        "t0": 4.2,
        "t1": 9.0,
        "layout": "60/40",
        "module": "polaroid",
        "tag": "UTTARAKHAND HIMALAYA",
        "headline": "5,000 METER ELEVATION",
        "subline": "NANDA DEVI GAME RESERVE",
        "subtitle": "Uttarakhand ke Himalaya mein kareeb 5,000 meter oonchai par...",
        "stamp": "PATROL LOG",
        "transition": "flash",
        "beat": 2.6
      }
    ]

## Starter Python + `ffmpeg` Renderer (`render_dossier.py`)

Save the script below as `render_dossier.py` inside the project folder and run:

    pip install pillow numpy
    python render_dossier.py --audio voiceover.wav --shots shots.json --out output/reel.mp4

Complete runnable starter code (1080x1920 vertical 9:16 at 24 fps; pass `--mode 16:9` for 1280x720):

    import argparse
    import json
    import math
    import os
    import subprocess
    import wave
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    PALETTE = {
        "charcoal": (37, 37, 37),
        "ink": (58, 45, 34),
        "gold": (201, 171, 128),
        "bone": (214, 206, 194),
        "red": (200, 40, 44),
        "string_red": (176, 31, 38),
        "olive": (79, 80, 62),
        "parchment": (228, 216, 193),
        "kraft": (184, 154, 114),
        "polaroid": (234, 226, 210),
        "orange_tag": (159, 98, 42),
    }

    FPS = 24
    RESAMPLE = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
    BICUBIC = Image.Resampling.BICUBIC if hasattr(Image, "Resampling") else Image.BICUBIC


    def clamp(val, lo, hi):
        return lo if val < lo else hi if val > hi else val


    def ease_out_cubic(t):
        t = clamp(t, 0.0, 1.0)
        return 1.0 - (1.0 - t) ** 3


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


    def load_font(size, bold=False, serif=False):
        candidates = []
        if serif:
            candidates = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
                "C:\\Windows\\Fonts\\georgiab.ttf" if bold else "C:\\Windows\\Fonts\\georgia.ttf",
                "/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Georgia.ttf",
            ]
        else:
            candidates = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                "C:\\Windows\\Fonts\\courbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
                "/System/Library/Fonts/Supplemental/Courier New Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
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
        noise = rng.normal(0.0, 6.5, (h, w, 1)).astype(np.float32)
        arr = np.clip(base + noise, 0, 255).astype(np.uint8)
        return Image.fromarray(arr, "RGB")


    def make_paper_card(w, h, color_rgb, seed=194402):
        rng = np.random.default_rng(seed)
        base = np.full((h, w, 3), color_rgb, dtype=np.float32)
        grain = rng.normal(0.0, 5.5, (h, w, 1)).astype(np.float32)
        arr = np.clip(base + grain, 0, 255).astype(np.uint8)
        img = Image.fromarray(arr, "RGB")
        draw = ImageDraw.Draw(img)
        draw.rectangle([2, 2, w - 3, h - 3], outline=(58, 45, 34), width=3)
        return img


    def make_dust_sheet(w, h):
        rng = np.random.default_rng(194405)
        arr = np.zeros((h, w, 3), dtype=np.float32)
        img = Image.fromarray(arr.astype(np.uint8), "RGB")
        draw = ImageDraw.Draw(img)
        for _ in range(380):
            x = int(rng.integers(0, w))
            y = int(rng.integers(0, h))
            val = int(rng.integers(140, 240))
            r = int(rng.integers(1, 3))
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(val, val - 8, val - 18))
        for _ in range(14):
            x = int(rng.integers(0, w))
            y0 = int(rng.integers(0, h // 4))
            y1 = int(rng.integers(h // 2, h))
            val = int(rng.integers(120, 220))
            draw.line([(x, y0), (x + int(rng.integers(-3, 4)), y1)], fill=(val, val - 5, val - 12), width=1)
        return np.asarray(img, dtype=np.float32)


    def make_vignette_mult(w, h, opacity=0.68):
        yy, xx = np.ogrid[:h, :w]
        cy, cx = h / 2.0, w / 2.0
        dist = np.sqrt(((xx - cx) / (w * 0.62)) ** 2 + ((yy - cy) / (h * 0.62)) ** 2)
        alpha = np.clip((dist - 0.35) / 0.95, 0.0, 1.0) ** 1.5
        return (1.0 - alpha * opacity)[..., None].astype(np.float32)


    def apply_archival_treatment(img, target_w, target_h, trim_br=True, sepia=0.28):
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
        lum = 20.4 + lum * 0.86
        sr = np.clip(lum * 1.09, 0, 255)
        sg = np.clip(lum * 0.98, 0, 255)
        sb = np.clip(lum * 0.83, 0, 255)
        out = np.stack([
            lum * (1.0 - sepia) + sr * sepia,
            lum * (1.0 - sepia) + sg * sepia,
            lum * (1.0 - sepia) + sb * sepia,
        ], axis=-1)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


    def load_scene_image(scene_id, pw, ph):
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            path = os.path.join("assets", "scenes", f"{scene_id}{ext}")
            if os.path.exists(path):
                try:
                    return apply_archival_treatment(Image.open(path), pw, ph, trim_br=True)
                except OSError:
                    break
        plate = make_paper_card(pw, ph, (74, 68, 60), seed=abs(hash(scene_id)) % 99999)
        draw = ImageDraw.Draw(plate)
        font = load_font(max(24, pw // 14), bold=True, serif=False)
        draw.text((pw // 2, ph // 2), f"ARCHIVAL PLATE {scene_id}", fill=PALETTE["bone"], anchor="mm", font=font)
        return apply_archival_treatment(plate, pw, ph, trim_br=False)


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


    def draw_polaroid(canvas, photo, cx, cy, angle_deg, caption, font_cap, dim_alpha=0.0):
        pw, ph = photo.size
        pad = int(pw * 0.048)
        bot = int(pw * 0.13)
        fw, fh = pw + pad * 2, ph + pad + bot
        frame = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        fd = ImageDraw.Draw(frame)
        fd.rectangle([0, 0, fw - 1, fh - 1], fill=PALETTE["polaroid"] + (255,), outline=(58, 45, 34, 140), width=3)
        frame.paste(photo.convert("RGBA"), (pad, pad))
        if dim_alpha > 0.01:
            overlay = Image.new("RGBA", (pw, ph), (18, 16, 14, int(255 * clamp(dim_alpha, 0.0, 0.7))))
            frame.alpha_composite(overlay, (pad, pad))
        if caption:
            fd.text((fw // 2, fh - bot // 2), caption, fill=PALETTE["ink"] + (255,), anchor="mm", font=font_cap)
        rotated = frame.rotate(angle_deg, resample=BICUBIC, expand=True)
        canvas.paste(rotated, (int(cx - rotated.width // 2), int(cy - rotated.height // 2)), rotated)


    def draw_stamp(canvas, text, cx, cy, angle_deg, progress, font_stamp):
        if progress <= 0.01:
            return
        p = clamp(progress, 0.0, 1.0)
        scale = 1.9 - 0.9 * (p / 0.35) if p < 0.35 else 1.0
        alpha = int(235 * clamp(p * 2.5, 0.0, 1.0))
        tmp = Image.new("RGBA", (620, 150), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        bbox = td.textbbox((0, 0), text, font=font_stamp)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        bw, bh = tw + 56, th + 38
        x0, y0 = (620 - bw) // 2, (150 - bh) // 2
        td.rectangle([x0, y0, x0 + bw, y0 + bh], outline=PALETTE["red"] + (alpha,), width=7)
        td.rectangle([x0 + 10, y0 + 10, x0 + bw - 10, y0 + bh - 10], outline=PALETTE["red"] + (alpha,), width=2)
        td.text((310, 75), text, fill=PALETTE["red"] + (alpha,), anchor="mm", font=font_stamp)
        scaled = tmp.resize((max(1, int(620 * scale)), max(1, int(150 * scale))), RESAMPLE)
        rotated = scaled.rotate(angle_deg, resample=BICUBIC, expand=True)
        canvas.paste(rotated, (int(cx - rotated.width // 2), int(cy - rotated.height // 2)), rotated)


    def synthesize_ambient_bed(out_wav, duration, shot_starts, sr=48000):
        n = max(sr, int(math.ceil(duration * sr)))
        t = np.arange(n, dtype=np.float32) / float(sr)
        sig = 0.032 * np.sin(2.0 * np.pi * 36.71 * t) + 0.022 * np.sin(2.0 * np.pi * 55.0 * t)
        rng = np.random.default_rng(194499)
        cursor = 0.3
        while cursor < duration - 0.1:
            idx = int(cursor * sr)
            plen = min(int(0.014 * sr), n - idx)
            if plen > 4:
                burst = rng.normal(0.0, 0.018, plen) * np.exp(-np.arange(plen) / (plen * 0.25))
                sig[idx:idx + plen] += burst.astype(np.float32)
            cursor += float(rng.uniform(0.32, 0.72))
        for st in shot_starts[1:]:
            idx = int(st * sr)
            slen = min(int(0.22 * sr), n - idx)
            if slen > 8:
                lt = np.arange(slen, dtype=np.float32) / float(sr)
                freq = np.linspace(110.0, 38.0, slen)
                phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
                sig[idx:idx + slen] += (0.08 * np.sin(phase) * np.exp(-lt / 0.08)).astype(np.float32)
        fade = np.minimum(1.0, np.minimum(t / 1.2, (duration - t) / 1.2))
        sig = np.clip(sig * np.clip(fade, 0.0, 1.0), -0.95, 0.95)
        pcm = (sig * 32767.0).astype(np.int16)
        stereo = np.column_stack((pcm, pcm)).ravel()
        with wave.open(out_wav, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(stereo.tobytes())


    def render_reel(audio_path, shots_path, out_mp4, mode="9:16"):
        w, h = (1080, 1920) if mode == "9:16" else (1280, 720)
        is_vert = mode == "9:16"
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
            s["beat"] = float(s.get("beat", (s["t1"] - s["t0"]) * 0.55)) * t_scale

        desk = make_charcoal_desk(w, h)
        dust = make_dust_sheet(w + 180, h + 180)
        vig_mult = make_vignette_mult(w, h, opacity=0.68)
        pw, ph = (740, 535) if is_vert else (540, 390)
        photos = {s["id"]: load_scene_image(s["id"], pw, ph) for s in shots}
        kraft_card = make_paper_card(850 if is_vert else 460, 340 if is_vert else 360, PALETTE["kraft"])

        font_hero = load_font(96 if is_vert else 66, bold=True, serif=True)
        font_head = load_font(52 if is_vert else 38, bold=True, serif=True)
        font_mono = load_font(34 if is_vert else 24, bold=True, serif=False)
        font_sub = load_font(30 if is_vert else 22, bold=False, serif=False)
        font_stamp = load_font(38 if is_vert else 28, bold=True, serif=False)

        bed_wav = os.path.join(os.path.dirname(out_mp4) or ".", "ambient_bed.wav")
        synthesize_ambient_bed(bed_wav, duration, [s["t0"] for s in shots])

        total_frames = int(round(duration * FPS))
        qa_indices = {
            int(total_frames * 0.10): "qa_frame_01.png",
            int(total_frames * 0.35): "qa_frame_02.png",
            int(total_frames * 0.65): "qa_frame_03.png",
            int(total_frames * 0.90): "qa_frame_04.png",
        }

        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
            "-i", audio_path,
            "-i", bed_wav,
            "-filter_complex", "[1:a]volume=1.0[vo];[2:a]volume=0.85[bed];[vo][bed]amix=inputs=2:duration=first:normalize=0[aout]",
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest",
            out_mp4,
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        shot_idx = 0
        try:
            for f in range(total_frames):
                t_sec = f / float(FPS)
                while shot_idx < len(shots) - 1 and t_sec >= shots[shot_idx]["t1"]:
                    shot_idx += 1
                sh = shots[shot_idx]
                local_t = t_sec - sh["t0"]
                dur = max(0.1, sh["t1"] - sh["t0"])
                u = clamp(local_t / dur, 0.0, 1.0)
                beat_p = ease_out_cubic((local_t - sh["beat"]) / 0.35) if local_t >= sh["beat"] else 0.0

                scene = desk.copy()
                draw = ImageDraw.Draw(scene)
                cx_safe = int(w * 0.472) if is_vert else w // 2
                tilt = -2.2 if shot_idx % 2 == 0 else 2.0

                if sh.get("module") == "title":
                    tag_text = sh.get("tag", "CASE FILE")
                    tw = draw.textlength(tag_text, font=font_mono) + 48
                    ty = int(h * 0.29)
                    draw.rectangle([cx_safe - tw // 2, ty - 32, cx_safe + tw // 2, ty + 32], fill=PALETTE["orange_tag"])
                    draw.text((cx_safe, ty), tag_text, fill=PALETTE["bone"], anchor="mm", font=font_mono)
                    draw.text((cx_safe, int(h * 0.40)), sh.get("headline", ""), fill=PALETTE["gold"], anchor="mm", font=font_hero)
                    uw = int((w * 0.56) * ease_out_cubic(u * 1.8))
                    uy = int(h * 0.45)
                    draw.rectangle([cx_safe - uw // 2, uy, cx_safe + uw // 2, uy + 10], fill=PALETTE["red"])
                    draw.text((cx_safe, int(h * 0.51)), sh.get("subline", ""), fill=PALETTE["bone"], anchor="mm", font=font_mono)
                else:
                    p_cy = int(h * 0.33) if is_vert else h // 2
                    p_cx = cx_safe if is_vert else int(w * 0.33)
                    draw_polaroid(scene, photos[sh["id"]], p_cx, p_cy, tilt, sh.get("tag", ""), font_mono, dim_alpha=beat_p * 0.2)
                    c_cx = cx_safe if is_vert else int(w * 0.76)
                    c_cy = int(h * 0.61) if is_vert else h // 2
                    card = kraft_card.rotate(-tilt * 0.5, resample=BICUBIC, expand=True)
                    scene.paste(card, (c_cx - card.width // 2, c_cy - card.height // 2))
                    draw.text((c_cx, c_cy - 52), sh.get("headline", ""), fill=PALETTE["ink"], anchor="mm", font=font_head)
                    draw.text((c_cx, c_cy + 26), sh.get("subline", ""), fill=PALETTE["ink"], anchor="mm", font=font_mono)
                    if sh.get("stamp"):
                        draw_stamp(scene, sh["stamp"], c_cx, c_cy + 105, -7.0, beat_p, font_stamp)

                is_odd = shot_idx % 2 == 0
                base_zoom = (1.02 + 0.04 * u) if is_odd else (1.06 - 0.04 * u)
                eff_zoom = base_zoom + (0.06 * beat_p if sh.get("module") == "title" else 0.0)
                rot_deg = (-0.35 + 0.70 * u) if is_odd else (0.35 - 0.70 * u)
                sw, sh_h = max(w + 2, int(round(w * eff_zoom))), max(h + 2, int(round(h * eff_zoom)))
                big = scene.resize((sw, sh_h), RESAMPLE).rotate(rot_deg, resample=BICUBIC, expand=False)
                left, top = (sw - w) // 2, (sh_h - h) // 2
                frame_img = big.crop((left, top, left + w, top + h))

                arr = np.asarray(frame_img, dtype=np.float32)
                f12 = int(t_sec * 12.0)
                dx, dy = (f12 * 137) % 160, (f12 * 211) % 160
                arr += dust[dy:dy + h, dx:dx + w] * 0.055
                flicker = math.sin(f12 * 3.7) * 0.015
                arr *= (1.0 + flicker)
                arr *= vig_mult

                if local_t > dur - 0.25:
                    tp = (local_t - (dur - 0.25)) / 0.25
                    if sh.get("transition") == "flash":
                        arr += 215.0 * math.sin(tp * math.pi)
                    elif sh.get("transition") == "dip":
                        arr *= (1.0 - tp)
                    else:
                        arr *= (1.0 - 0.65 * math.sin(tp * math.pi))

                final_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
                sub = sh.get("subtitle", "").strip()
                if sub:
                    sdraw = ImageDraw.Draw(final_img)
                    box_x0, box_x1 = (70, 950) if is_vert else (140, w - 140)
                    box_y0, box_y1 = (1440, 1568) if is_vert else (h - 115, h - 28)
                    sdraw.rectangle([box_x0, box_y0, box_x1, box_y1], fill=(18, 17, 15), outline=PALETTE["gold"], width=2)
                    lines = wrap_lines(sdraw, sub, font_sub, (box_x1 - box_x0) - 52)
                    lh = 36 if is_vert else 28
                    sy = (box_y0 + box_y1) // 2 - ((len(lines) - 1) * lh) // 2
                    for idx, ln in enumerate(lines[:3]):
                        sdraw.text(((box_x0 + box_x1) // 2, sy + idx * lh), ln, fill=PALETTE["bone"], anchor="mm", font=font_sub)

                if f in qa_indices:
                    qa_path = os.path.join(os.path.dirname(out_mp4) or ".", qa_indices[f])
                    final_img.save(qa_path)

                proc.stdin.write(final_img.tobytes())
        except BrokenPipeError as exc:
            err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
            raise RuntimeError(f"ffmpeg pipe closed early: {err}") from exc
        finally:
            if proc.stdin:
                proc.stdin.close()
            stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
            ret = proc.wait()
            if ret != 0:
                raise RuntimeError(f"ffmpeg exited with code {ret}: {stderr_out}")


    if __name__ == "__main__":
        parser = argparse.ArgumentParser(description="Vintage Dossier MP4 Renderer")
        parser.add_argument("--audio", required=True, help="Path to voiceover audio file (WAV/MP3/M4A)")
        parser.add_argument("--shots", default="shots.json", help="Path to shots JSON timeline")
        parser.add_argument("--out", default="output/reel.mp4", help="Output MP4 path")
        parser.add_argument("--mode", choices=["9:16", "16:9"], default="9:16", help="Canvas orientation")
        args = parser.parse_args()
        render_reel(args.audio, args.shots, args.out, mode=args.mode)
        print(f"Rendered real MP4 to {args.out}")

## Gotchas

  - **Devanagari tofu boxes:** When rendering Hindi Devanagari text with `NotoSerifDevanagari` or `NotoSansDevanagari`, avoid Unicode symbols missing from the font (such as bullet dots, arrows, or mixed lowercase Latin letters like `1920s`). Use plain `-` or `|` separators and Devanagari phrases (e.g., `1920 का दशक`) instead.
  - **Heavy dust overlays:** High opacity on `dust_scratches.png` inflates MP4 file size and distracts from text; keep additive intensity around 5 to 6%.
  - **Vertical 9:16 safe zones:** Platform UI covers top ~220 px, bottom ~320 px, and right ~120 px on `1080x1920`. Keep headlines, stamps, pins, and subtitles inside `x: 60-960`, `y: 220-1600`, enlarge text by ~20%, and trigger a motion beat every 3 to 5 seconds.
  - **AI corner watermarks / sparkles:** Always crop 5 to 6% off the bottom and right edges before placing any generated scene image inside a Polaroid or broadsheet frame.
  - **Memory & ffmpeg safety:** Stream RGB24 bytes directly to `ffmpeg` `stdin` rather than saving thousands of intermediate PNG frames to disk, and always inspect the 4 exported QA PNGs before handing the MP4 to the user.

## Companion Toolkit & Cinematic-Film Upgrades (Additive, MIT)

This workspace also includes the companion [cinematic-film](../cinematic-film/SKILL.md) skill (from `Moh4696/cinematic-skill`, MIT License, Copyright (c) 2026 exploraX). Nothing in `crime-doc-dossier-editor` was removed; use these additive tools whenever a story benefits from them:

| Capability Added | Script / Path | When to Use |
| --- | --- | --- |
| **Environment & font audit** | `.agents/skills/cinematic-film/scripts/check_setup.py` | Verify Python, `skia-python`, `numpy`, `pillow`, `scipy`, `ffmpeg` (`libx264`, `loudnorm`, `sidechaincompress`), fonts, and RAM worker limits |
| **Open-licensed font fetcher** | `.agents/skills/cinematic-film/scripts/get_fonts.py` | Fetch `Bebas Neue` (`cond`) and `Homemade Apple` (`hand`) TTFs into `<project>/fonts/` |
| **Script & beat-table linter** | `.agents/skills/cinematic-film/scripts/make_beats.py` | Generate `beats.md` and catch chronology regressions, lines > 22 words, missing heroes, digits left in spoken TTS text, and duplicated typed+spoken phrases |
| **Whole-take TTS & splitter** | `.agents/skills/cinematic-film/scripts/tts_say.py`, `split_takes.py`, `build_narration.py` | Generate scratch tracks, split section takes into per-line clips via silence DP with LPS anomaly flags, and assemble `-16 LUFS` narration (`--target` tempo solving within `0.90-1.15x`) |
| **Public-domain archive fetcher** | `.agents/skills/cinematic-film/scripts/fetch_commons.py` | Search/download Wikimedia Commons archival images, refuse non-free licences, and auto-write `credits.md` |
| **Real vector projected maps** | `.agents/skills/cinematic-film/scripts/make_map.py` | Build projected TopoJSON/GeoJSON boundaries (`albers`, `equirect`, `mercator`) for real country/state maps with place coordinates |
| **Board texture & grade generator** | `.agents/skills/cinematic-film/scripts/prep_assets.py` | Generate tileable `cork.png`, `cork_dark.png`, `slate.png`, `charcoal.png`, `paper.png`, `studio.png`, `night.png`, `blueprint.png`, and `relief.png` |
| **17-cue procedural SFX engine** | `.agents/skills/cinematic-film/scripts/build_sfx.py` | Synthesize `whoosh`, `pop`, `slide`, `marker`, `pencil`, `tick`, `snip`, `click`, `stamp`, `impact`, `boom`, `ticks`, `shimmer`, `drop`, `riser`, `heartbeat`, `clock`, plus `room_tone` |
| **Sidechain & LUFS mixer** | `.agents/skills/cinematic-film/scripts/mix_soundtrack.py` | Mix voice + SFX + optional score with sidechain ducking, 2.4 kHz presence EQ dip, two-pass `-15 LUFS / -1.5 dBTP` loudness normalization, and `--stems` verification |
| **4-style captions & SRT export** | `.agents/skills/cinematic-film/scripts/captions.py`, `burn_captions.py` | Burn second-pass `highlighter`, `clean`, `paper`, or `redbar` captions in parallel or export `.srt` without re-rendering video |
| **Skia continuous-camera engine** | `.agents/skills/cinematic-film/scripts/engine.py`, `render.py` | Alternative one-world continuous-camera Skia engine (`wall`, `slate`, `charcoal`, `paper`, `studio`, `blueprint`, `night`) with memory-safe parallel workers, `--probe`, `--strip`, and `--cues` |
| **Vintage/Sepia 16:9 history engine** | `.agents/skills/vintage-documentary/SKILL.md`, `scripts/render.py`, `scripts/sound.py` | Dedicated 16:9 (`1920x1080`, 30 fps) archival sepia documentary engine: `desk` photo push-in, 2.5D `living` photos with smoke, `postcard` parchment + postmark, `title`/`plates` glass plates + chalk rings + 3D `bfly` fly-in, `year` digits + light leaks + `grid` shatter, CRT `tvoff` endcard, `faster-whisper` word timestamps (`transcribe.py`), and 70 BPM D-minor piano/strings/taiko score |
| **Viral history topic & script master** | `.agents/skills/vintage-documentary/references/viral-topic-research.md` | 2-stage YouTube producer workflow: Stage 1 scores 20 real history topics on 6 viral factors and outputs Top 5 (waits for `1–5` or `MORE`); Stage 2 writes the verified 8–12 min chaptered script, Fact-Check List, and YouTube Pack |

### New Optional Flags Added to `render_dossier.py`

All original flags continue to work identically. New additive options:

- `--srt output/captions.srt` — export timed `.srt` subtitles scaled to the exact audio duration.
- `--cues output/sfx_cues.json` — export cue list compatible with `cinematic-film`'s `build_sfx.py`.
- `--probe 10,45,80` — render fast PNG stills to `output/probe/` without encoding the full MP4.
- `--strip 44:54:12` — render a 4-column contact sheet JPG of a transition/camera move to `output/probe/`.
- `--sfx path/to/sfx.wav` — swap in an external synthesized SFX bed (e.g. from `build_sfx.py`).
- `--no-subs` — output a clean caption-free MP4 (ideal for YouTube + `--srt`, or second-pass `burn_captions.py`).
- `--scenes <dir>` — load scene images from a story-specific folder (default: `assets/scenes`).
- `--masthead "<NAME>"` — set the fictional newspaper masthead (e.g., `THE SILICON ARCHIVE`).
- `--sfx-profile vintage_mystery|tech_thriller|corporate_legal|none` — **standing rule:** ALWAYS match sound design to the story genre! Never use rain-like hiss or vinyl crackle on modern tech, finance, corporate, or legal stories (`tech_thriller` / `corporate_legal` are crisp and hiss-free). Combine with per-shot `"sfx": [...]` cues in `shots.json` + `.agents/skills/cinematic-film/scripts/build_sfx.py` for bespoke story-matched audio.
- `--fps 24|30` — render at classic `24 fps` or silky smooth `30 fps` (and `--mode 16:9` now outputs true **`1920×1080` Full HD**).
- `--score` — synthesize a warm, deeply low-passed (`< 2.5 kHz`) **cello + soft felt-piano cinema score** with muffled `< 900 Hz` air whooshes and damped sub-thumps, sidechain-ducked beneath the voiceover to **`-14 LUFS` stereo**.
- `--glow 0.12` — add subtle cinematic highlight halation/glow (`0.0–0.25`).
- Per-shot JSON extras: `"hide_sub": true` (avoid duplicate subtitles over newspapers/quotes/documents), `"module": "diagram"` with `"diagram_type": "elevation"|"line"|"seismograph"|"bars"|"dna"`.
- Full renders automatically export **`contact_sheet_12.jpg`** (4×3 timestamped QA sheet covering the entire reel).

### Automated Pre-Script Research System (`research_dossier.py`)

Before drafting a new story or `script.json`, build a structured research dossier (no API keys required):

```powershell
python research_dossier.py --topic "Your Topic Here"
```

This creates `research/<slug>/` with:
- `research.md` — summary, chronological timeline leads, external reference URLs, peer-reviewed Crossref DOI papers, Library of Congress primary-source leads (when reachable), Wikimedia Commons image leads (`FREE` vs `CHECK`), and a fact-check gate checklist.
- `sources.json` — machine-readable research archive.
- `photos_candidates.json` — free-license Commons candidates ready to plug into `.agents/skills/cinematic-film/scripts/fetch_commons.py get`.