# Vintage Dossier — Documentary Skill for Gemini & AI Coding Agents

> **Agent skill for researching, scripting, sound-designing, and rendering Vintage Dossier documentary MP4 reels (9:16 & 16:9) directly in Gemini, Antigravity, Claude Code, Codex, and Cursor.**

<p align="center">
  <img src="examples/hero-showcase.webp" alt="Vintage Dossier code-rendered 9:16 documentary reel frames: Roopkund shoreline discovery, The Himalayan Archive olive-grade newspaper, redacted Nvidia briefing dossier with UNCHARGED stamp, and red-thread evidence board." width="100%" />
</p>

<table>
  <tr>
    <td width="50%"><img src="examples/roopkund-example.webp" alt="Roopkund Skeleton Lake (1942) Part 1 — 18 shots using vintage_mystery SFX profile: Polaroid split, shoreline silhouette, THE HIMALAYAN ARCHIVE broadsheet, and outro dossier card." width="100%" /></td>
    <td width="50%"><img src="examples/nvidia-example.webp" alt="Nvidia Crisis (2026) Part 1 — 14 shots using tech_thriller SFX profile: $5.8T Polaroid split, THE SILICON ARCHIVE newspaper, redacted briefing document, and red-thread evidence board." width="100%" /></td>
  </tr>
  <tr>
    <td><sub><strong>Roopkund Skeleton Lake (1942) — Part 1:</strong> Historical mystery, 18 shots, <code>vintage_mystery</code> SFX profile, <code>shots.json</code>.</sub></td>
    <td><sub><strong>Nvidia Crisis (2026) — Part 1:</strong> Modern tech &amp; legal investigation, 14 shots, clean hiss-free <code>tech_thriller</code> SFX profile, <code>shots_nvidia.json</code>.</sub></td>
  </tr>
</table>

Create researched, narrated, **H.264/AAC MP4 documentary reels** (`9:16` vertical `1080×1920` or `16:9` HD `1280×720`) entirely from code.

---

## Features at a Glance

- **Retention-Built Scripting & Approval Gate** — asks **YouTube (`16:9`) vs Instagram (`9:16`)** and target duration first, splits Instagram stories into **~1.5-minute (`~85–95 s`) parts**, writes every script with **Hook → Story → Twist + Follow/Subscribe CTA**, and pauses for your **review & approval** before voiceover/visual production.
- **Automated Pre-Script Research (`research_dossier.py`) & Viral Topic Finder (`viral-topic-research.md`)** — builds `research/<slug>/research.md`, `sources.json`, and `photos_candidates.json`, plus a 2-stage YouTube viral topic scorer (Top 5 ranked by 6 factors → full verified 8–12 min script + Fact-Check List + YouTube Pack).
- **Filmed Motion, Diagrams & Organic Cinema Score** — smooth ease-in/ease-out handheld breathing camera drift, **directional motion blur** on fast whips, subtle **soft film glow** (`--glow`), **dramatic finale pull-back**, animated **`diagram` module** (`elevation`, `line`, `seismograph`, `bars`, `dna`), **`30 fps` & true `1920×1080` YouTube HD**, warm low-passed **`< 2.5 kHz` cello + felt-piano score** (`--score`, sidechain-ducked to **`-14 LUFS`**), and auto **`contact_sheet_12.jpg`** QA.
- **Full Vintage Dossier Renderer (`render_dossier.py`)** — 20 visual modules (`title`, `photo_full`, `polaroid`, `character`, `map`, `newspaper`, `explainer`, `document`, `quote`, `timeline`, `board`, `diagram`, `outro`, **plus ported `vintage-documentary` looks for both `9:16` & `16:9`:** `desk`, `living`, `postcard`, `vintage_title`, `plates`, `year`, `endcard`) and vintage transitions (`cut`, `blurwash`, `bfly`, `grid`, `tvoff`).
- **Hybrid Real-First + AI-Fallback Visuals** — prioritizes real Wikimedia Commons / Library of Congress archival photos and user uploads first, falling back to monochrome AI plates only where real archive photos do not exist (never fake AI portraits of real living people).
- **Story-Matched Sound Design (No Generic Rain Noise)** — built-in SFX profiles (`vintage_mystery`, `tech_thriller`, `corporate_legal`, `none`) plus per-shot custom `"sfx": [...]` cues exported directly to `build_sfx.py` (`17` procedural cue types + two-pass `-15 LUFS / -1.5 dBTP` loudness normalization).
- **Fast Preview Before Full Render** — `--probe` exports individual PNG stills and `--strip` creates a 4-column transition contact sheet without encoding the entire MP4.
- **Flexible Subtitles** — baked mobile-safe captions (`x: 60–960, y: 220–1600` on `9:16`), separate `.srt` export (`--srt`), clean caption-free MP4 (`--no-subs`), or second-pass `burn_captions.py` (`highlighter`, `clean`, `paper`, `redbar`).
- **Real H.264/AAC MP4 Only** — pipes raw RGB24 frames directly to `ffmpeg` `stdin` (`libx264 -crf 23 -preset medium -pix_fmt yuv420p -c:a aac -movflags +faststart`) with deadlock-free stderr file logging.

---

## Quick Install (Use Directly in Gemini Tasks & Agents)

> Repository: https://github.com/mohammadarsh/documentary-reel-skill

### 1. Gemini CLI Extension
```bash
gemini extensions install https://github.com/mohammadarsh/documentary-reel-skill
```

### 2. Google Antigravity / Any Agent (`npx skills`)
```bash
npx skills add mohammadarsh/documentary-reel-skill
```

### 3. Manual Clone (Works Everywhere)
```bash
git clone https://github.com/mohammadarsh/documentary-reel-skill.git
cd documentary-reel-skill
pip install -r requirements.txt
```

Verify everything is ready (Python, NumPy, Pillow, Skia, SciPy, FFmpeg codecs/filters, fonts, and RAM worker limits):
```bash
python skills/cinematic-film/scripts/check_setup.py
```

*(On Windows, use `python` instead of `python3` if `python3` points to the Microsoft Store alias.)*

### Prerequisites
- **Python 3.9+** (`pillow`, `numpy`, `skia-python`, optional `scipy`)
- **`ffmpeg` and `ffprobe`** on your `PATH` (full build with `libx264`, `loudnorm`, and `sidechaincompress`)
  - **Windows:** `winget install Gyan.FFmpeg`
  - **macOS:** `brew install ffmpeg`
  - **Ubuntu/Debian:** `sudo apt install ffmpeg`
- **Fonts:** Windows uses `Georgia`, `Courier New Bold`, and `Arial` out of the box. On Linux/macOS, fetch open-licensed condensed/handwriting fonts with:
  ```bash
  python skills/cinematic-film/scripts/get_fonts.py --project my-project
  ```
- **Optional:** `pip install faster-whisper edge-tts` for automated timestamp alignment from your recorded voiceover WAV and optional TTS generation.

---

## Repository Layout

```text
.
├── README.md                          # Complete setup & usage guide
├── examples/                          # Showcase frames used in this README
│   ├── hero-showcase.webp
│   ├── roopkund-example.webp
│   └── nvidia-example.webp
├── LICENSE                            # MIT License
├── gemini-extension.json              # Gemini CLI extension manifest
├── requirements.txt                   # Python dependencies
├── render_dossier.py                  # Vintage Dossier 24 fps MP4 renderer
├── research_dossier.py                # Automated pre-script research builder
├── shots.json                         # Sample Roopkund 18-shot timeline manifest
├── shots_nvidia.json                  # Sample Nvidia Crisis 14-shot manifest with custom SFX
├── roopkund_script.md                 # Sample 5-part Hinglish historical mystery script
├── jensen_huang_script.md             # Sample 5-part Hinglish investigative tech/legal script
├── skills/
│   ├── crime-doc-dossier-editor/      # Main Vintage Dossier skill (SKILL.md)
│   ├── cinematic-film/                # Companion Skia engine + 16 pipeline scripts
│   └── vintage-documentary/           # Companion 16:9 sepia/archival history engine (4 looks, piano+strings+taiko score)
└── .agents/
    └── skills/                        # Auto-loaded workspace mirror for Antigravity
```

*(Generated outputs, recordings, and downloaded scene images are excluded via `.gitignore`.)*

---

## End-to-End Gemini Task Workflow

Paste any of these prompts directly inside a Gemini task or Antigravity conversation once the skill is installed:

### Step 1 — Research & Fact-Check
> `"Use research_dossier.py and crime-doc-dossier-editor to research <YOUR TOPIC>, save sources to research/, and verify key dates and claims before writing."`

CLI equivalent:
```bash
python research_dossier.py --topic "Roopkund"
```
Outputs `research/<slug>/research.md`, `sources.json`, and `photos_candidates.json`.

### Step 2 — Write Script & Lint Beats
> `"Write a 5-part Hinglish Vintage Dossier script on <YOUR TOPIC> with calm, close-mic investigative delivery and spelled-out numbers for TTS. Lint Part 1 with make_beats.py."`

```bash
python skills/cinematic-film/scripts/make_beats.py --project projects/my-topic
```

### Step 3 — Voiceover Prompt Template
Paste this into your TTS tool when recording `Voice/<topic>_part1.wav`:
```text
Calm, deep, close-mic Indian male investigative documentary narrator.
Conversational Hinglish, slow steady pace (0.92x), warm dry studio voice.
Serious, neutral, and curious — never loud, hyped, or dramatic.
Take short natural pauses before key dates, numbers, and turning points.
```

### Step 4 — Align Shots, Match SFX, Preview & Render MP4
> `"Use crime-doc-dossier-editor to align shots to Voice/my_part1.wav, generate matching monochrome archival visuals (no AI portraits of real living people), choose a story-matched SFX profile, probe key frames, and render a 1080x1920 24 fps H.264/AAC MP4."`

CLI commands:
```bash
# 1) Export SRT + custom SFX cue list + fast PNG preview stills (no full MP4 encode yet)
python render_dossier.py \
  --audio Voice/nvidia_part1.wav \
  --shots shots_nvidia.json \
  --scenes assets/scenes_nvidia \
  --masthead "THE SILICON ARCHIVE" \
  --sfx-profile tech_thriller \
  --srt output/nvidia_part1.srt \
  --cues output/nvidia_part1_cues.json \
  --probe "5,39.5,51,103.5,112,116.5" \
  --out output/nvidia_part1.mp4

# 2) Synthesize bespoke 17-cue SFX track from the cue list (zero rain hiss!)
python skills/cinematic-film/scripts/build_sfx.py --project my_sfx_project

# 3) Full 24 fps H.264/AAC MP4 render with two-pass -15 LUFS loudness normalization
python render_dossier.py \
  --audio Voice/nvidia_part1.wav \
  --shots shots_nvidia.json \
  --scenes assets/scenes_nvidia \
  --masthead "THE SILICON ARCHIVE" \
  --sfx-profile tech_thriller \
  --sfx my_sfx_project/audio/sfx.wav \
  --loudnorm \
  --out output/nvidia_part1.mp4
```

---

## `render_dossier.py` CLI Reference

| Flag | Default | Description |
|---|---|---|
| `--audio` | *(required)* | Input voiceover file (`WAV` / `MP3` / `M4A`) |
| `--shots` | `shots.json` | Shot timeline JSON manifest |
| `--out` | `output/reel.mp4` | Output H.264/AAC `.mp4` path |
| `--mode` | `9:16` | `9:16` (`1080×1920`) or `16:9` (`1920×1080` Full HD) |
| `--fps` | `24` | `24` (classic film) or `30` (smooth social motion) |
| `--score` | off | Synthesize warm `< 2.5 kHz` cello + felt-piano score & `< 900 Hz` muffled whooshes, sidechain-ducked to `-14 LUFS` stereo |
| `--glow` | `0.0` | Subtle highlight film glow intensity (`0.0–0.25`, e.g. `0.12`) |
| `--scenes` | `assets/scenes` | Folder containing scene images (`S01.png` / `N01.png`, etc.) |
| `--masthead` | `THE HIMALAYAN ARCHIVE` | Default fictional newspaper masthead |
| `--sfx-profile` | `vintage_mystery` | `vintage_mystery`, `tech_thriller`, `corporate_legal`, or `none` |
| `--sfx` | `""` | External SFX WAV (e.g. generated by `build_sfx.py`) |
| `--loudnorm` | off | Two-pass `-15 LUFS / -1.5 dBTP` loudness normalization |
| `--srt` | `""` | Export timed `.srt` subtitle file scaled to exact audio length |
| `--cues` | `""` | Export `sfx_cues.json` for `build_sfx.py` |
| `--probe` | `""` | Comma-separated timestamps for fast PNG stills (`output/probe/`) |
| `--strip` | `""` | `t0:t1:n` 4-column contact sheet JPG of a move/transition |
| `--no-subs` | off | Render clean caption-free MP4 (pair with `--srt` or `burn_captions.py`) |

---

## Story-Matched SFX Profiles

Never reuse the same background noise across unrelated genres:

| Profile | Best For | Sound Character |
|---|---|---|
| `vintage_mystery` | Historical mysteries, true crime, archaeology | Warm low archival drone + ultra-sparse soft crackle + shutter hits |
| `tech_thriller` | Modern tech, AI, cybersecurity, geopolitical stories | Clean pulsing sub-bass tone — **zero rain hiss, zero vinyl crackle** |
| `corporate_legal` | Court cases, boardroom scandals, financial probes | Restrained dark room bed — **zero hiss, zero crackle** |
| `none` | Pure voiceover + custom per-shot cues only | Silent bed; only your shot-level `"sfx"` hits fire |

For exact cue-by-cue control, add an `"sfx"` array inside any shot in `shots.json` (supported types from `build_sfx.py`: `whoosh`, `pop`, `slide`, `marker`, `pencil`, `tick`, `snip`, `click`, `stamp`, `impact`, `boom`, `ticks`, `shimmer`, `drop`, `riser`, `heartbeat`, `clock`):

```json
"sfx": [
  {"type": "ticks", "at": 0.45, "gain": 0.40},
  {"type": "heartbeat", "at": 5.2, "gain": 0.50},
  {"type": "stamp", "at": "beat", "gain": 0.58}
]
```

---

## Standing Editing & Editorial Rules

1. **Platform & length first:** Always asks YouTube (`16:9`) vs Instagram (`9:16`) and desired duration; Instagram stories automatically split into **~1.5-minute (`~85–95 s`) parts**.
2. **Hook → Story → Twist + CTA:** Every script (and every Instagram part) opens with a scroll-stopping hook and ends with a twist/cliffhanger + follow/subscribe CTA.
3. **Mandatory script approval:** Every generated script is shown for user review and approval before voiceover, image generation, or rendering begins.
4. **Layout pacing:** ~70% full-frame (`100%`) / ~30% split (`60/40` & `40/60`), never two splits back-to-back, opening and closing on `100%`.
5. **Mobile `9:16` safe zone:** Keep essential text, pins, stamps, and subtitles inside `x: 80–930`, `y: 220–1560` on `1080×1920` while photos/maps bleed edge-to-edge.
6. **Never static + fast hook clock:** Switch opening-8s beats every `2–3.5 s` (`2.5–4.5 s` body beats), smooth ease-in/out handheld breathing drift, directional motion blur on whips, dramatic finale pull-back, and auto `contact_sheet_12.jpg` QA before delivery.
7. **Never repeat text:** Set `"hide_sub": true` on shots where a newspaper, quote, document, or diagram already displays the spoken words.
8. **Honest visuals:** Never generate fake AI portraits of real living people or real newspaper logos. Use licensed public-domain/CC photos (credited in `credits.md`), silhouettes, or fictional mastheads.
9. **Typography safety:** Default to Romanized Hinglish / English with `Georgia`, `Courier New Bold`, and `Arial` when Pillow lacks `libraqm`/HarfBuzz Devanagari shaping.
10. **AI corner trim:** Automatically trims `5.5%` off bottom and right edges before framing scene images into Polaroids.
11. **Social media finishing (Cover/Thumbnail → Post Text):** Every finished video concludes with a platform-matched **Cover Photo (`1080×1920` Reel cover) or Thumbnail (`1280×720` YouTube `16:9`)**, followed immediately by copy-ready, emoji-free **`TITLE` / `CAPTION` / `HASHTAGS`** post text saved as `<Topic>_PartX_Post_Text.txt` (`references/social-media-delivery.md`).

---

## Easy Guide for Non-Technical Users (Use Directly in Gemini)

No coding or editing software experience needed. Just paste these prompts into **Gemini / Google Antigravity** (or any AI assistant with this skill loaded) one step at a time:

1. **Install the skill once** (ask your assistant or paste one line in terminal):
   ```bash
   gemini extensions install https://github.com/mohammadarsh/documentary-reel-skill
   ```
   *(Using Google Antigravity? Just open this repository folder, or run `npx skills add mohammadarsh/documentary-reel-skill` once.)*

2. **Step 1 — Pick a topic, platform & length (with script approval):**
   > `"Research <YOUR TOPIC> and write a documentary script in conversational Hinglish."`
   - The AI automatically asks whether this is for **YouTube (`16:9`)** or **Instagram Reels (`9:16`)** and how long you want it.
   - For **Instagram**, it splits the story into **~1.5-minute parts** so viewers stick around and follow your page.
   - Every script opens with a strong **Hook**, ends with a **Twist + Follow/Subscribe CTA**, and pauses for **your review & approval** before moving forward.

3. **Step 2 — Make your voiceover audio:**
   - Copy the script into your favorite voiceover/TTS tool (e.g., ElevenLabs, Google AI Studio, or record your own voice).
   - Paste the voiceover style prompt your assistant gave you.
   - Save the audio file inside the `Voice/` folder as `my_story_part1.wav` (or `.mp3`).

4. **Step 3 — Let the AI build & render your complete MP4 video:**
   > `"Use the crime-doc-dossier-editor skill to create a 9:16 documentary reel from Voice/my_story_part1.wav. Generate matching black-and-white archival visuals, match the sound effects to the story mood (no rain hiss for modern stories), preview key frames, and render a final MP4 inside output/."`

5. **Download & post your video:**
   - Open the `output/` folder and grab your finished **`.mp4`** video (ready for Instagram Reels, YouTube Shorts, or X — plus an optional **`.srt`** subtitle file for YouTube).

**Tips for beginners:**
- Want **horizontal YouTube video** instead of vertical Reels? Just say `"make it 16:9 YouTube format"`.
- Want **pure English or Hindi** instead of Hinglish? Just say `"write it in English"` (or `"Hindi"`).
- Want to **check the look before rendering**? Say `"show me preview frames first"`.

---

## License

Released under the **MIT License** — see [LICENSE](LICENSE) for full copyright and permission notices (including third-party MIT components under `skills/cinematic-film/`).
