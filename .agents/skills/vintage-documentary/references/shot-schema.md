# shots.json schema

```json
{
 "title": "Japan 1945",
 "voiceover": "voiceover.mp3",          // relative to the project folder
 "duration": 31.9,                       // last word end + ~1.9 s
 "stamp": ["TOKYO", "1945"],             // two words on the parchment postmark (≤9 chars each)
 "music": {"epic_from": 22.0,            // drums + brass build from here (omit for a calm film)
           "silence": [[13.25, 13.85]]}, // music drops out (before a big title hit)
 "music_db": 0,                          // optional bed level offset in dB
 "shots": [ ... ]                         // in time order
}
```

Every shot has:
- `type`: one of the types below
- `start`: the voiceover word time when this shot begins. A shot ends where the next one starts; the first shot starts at 0.
- `in`: the transition into this shot:
  - `cut`: hard cut with an impact sound. Use it on strong words and to go into `living`.
  - `blurwash`: soft cream blur, about 0.65 s centred on `start`. Use it into and out of `postcard` scenes.
  - `bfly`: the previous shot shrinks away, then a 3D fly-in on dark paper with a whoosh and hit. Use it into `title` and `plates`.
  - `grid`: gold grid-shatter, then an orange flash and crash. It starts 1.12 s before `start`. Use it once, at the film's turning point, into `year`.
  - `tvoff`: old-TV switch-off, starting 0.45 s before `start`. Use it only into `endcard`.
- `ambience`: optional. `"wind"` (the default for `living`), `"fire"`, `"battle"` (wind plus distant artillery), `"radio"` (static), or `"none"`.

Images are referred to by key; the file is `img/<key>.jpg`. Every image is graded to sepia or black-and-white automatically.

## desk (look D): the opening hook only
```json
{"type": "desk", "start": 0.0,
 "prints": ["k1","k2","k3","k4","k5","k6"],   // up to 6 photos scattered on the desk
 "target": "k7",                               // the photo the camera pushes into at the end
 "year": {"text": "1945", "at": 1.95, "info": ["15 August 1945 · 12:00 noon", "The whole nation waits"]}}
```
- Length: 3–4 s.
- The year arrives digit by digit on the left, then the info box scrambles in. `year` is optional.
- Follow it with a `living` shot of the same image as `target`, using `"in": "cut"`. That gives the "into the photo" effect.

## living (look D): a 2.5D moving photograph with smoke
```json
{"type": "living", "start": 3.55, "in": "cut", "image": "k7",
 "label": "Ryōgoku, Tokyo, 1945", "label_at": 4.0,     // typewriter caption, bottom left (optional)
 "smoke": [[560, 620, 0.9], [1380, 560, 0.7]],         // [x, y, scale] smoke sources in screen px; [] for none
 "zoom": 1.08, "pan": 40, "dark": 0.04, "mode": "bw",  // mode: "bw" or "sepia"
 "title": {"text": "TO THE LAST MAN", "at": 27.25},    // optional gold letters, lower left
 "darken_at": 28.5}                                    // optional fade towards black (use on the last shot)
```
- Length: 2–5 s.
- Works best with wide landscape photos: cities, battlefields, crowds. Put smoke over fires or ruins, or leave it out for calm scenes.

## postcard (look A): framed sepia photos on parchment
```json
{"type": "postcard", "start": 6.25, "in": "blurwash", "layout": "hero_left",
 "photos": [{"img": "k1", "label": "Imperial Japanese Army"}, {"img": "k2"}],  // 1-2 photos, label optional
 "lines": [{"text": ["Farmers put down", "their tools."], "at": 6.3},           // cream text, stacks downward
           {"text": "Soldiers stood still.", "at": 7.76}],
 "fg_text": "an entire nation stood still",   // optional faint drifting foreground words
 "text_xy": [1470, 300]}                     // optional override of where the text block starts (world px)
```
- Length: 2–4 s.
- Layouts:
  - `hero_left`: big photo on the left, small one lower right, text top right.
  - `hero_center`: big photo in the middle, small one top right, text lower right.
  - `wide_portrait`: a wide image on the left and a portrait on the right, text lower right.
- Keep each line of `lines` to 22 characters or fewer, with at most 2 entries.

## title (look B): chapter or claim card on dark grunge paper
```json
{"type": "title", "start": 13.8, "in": "bfly", "title": "FOR THE FIRST TIME", "sub": "in history",
 "at": 13.85, "sub_at": 14.62, "plate": "k3"}   // plate optional: a taped glass photo on the right with a hand-drawn ring
```
- Length: 1.5–2.5 s.
- `title` is 2–5 words in capitals; the gold letters fly together. `sub` wipes in with a shimmer sound.

## plates (look B): one or two glass-plate photos plus a gold info card
```json
{"type": "plates", "start": 15.75, "in": "bfly",
 "plates": [{"img": "k4"}, {"img": "k5", "ring_at": 17.85}],   // ring_at: draw a ring around it on that word
 "card": {"head": "THE JEWEL VOICE BROADCAST", "at": 16.05,
          "lines": ["Recorded the night before, it would be the first time", "ordinary Japanese had ever heard their Emperor speak."]}}
```
- Length: 2.5–3.5 s.
- `card.lines` can have up to 3 lines of about 55 characters each. Plates can override `x`, `y`, `w` and `rot`.

## year (look C): full-screen photo with a big year and light leaks
```json
{"type": "year", "start": 22.17, "in": "grid", "image": "k8",
 "year": {"text": "1942", "at": 22.85, "side": "right",
          "info": ["Singapore falls · 15 February 1942", "The most feared empire in Asia"]},
 "foot": "Japanese soldiers celebrate the fall of Singapore, 16 February 1942."}   // small caption, optional
```
- Length: 2.5–4 s.
- `side`: `"right"` puts the year in the middle-right, `"left"` at the left edge.
- Each info line should be 40 characters or fewer.

## endcard: always last
```json
{"type": "endcard", "start": 30.35, "in": "tvoff", "title": "AUGUST 1945", "sub": "The surrender of Japan"}
```

## Sound is automatic
The sound script places all of these from the shots, so you never time them by hand:
- an impact on every `cut`
- a whoosh and boom on every `bfly`
- a whoosh, crash and boom on `grid`
- a soft reverse swish on `blurwash`
- a shimmer on title subtitles and plate rings
- a boom when a `living` title lands
- a zap on `tvoff`
- a pad under the end card
