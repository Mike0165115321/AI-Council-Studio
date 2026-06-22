# AI Council Studio

> **AI Agents Council Meeting** - A full video production pipeline that brings 20+ AI agents to life in a fictional council meeting, complete with TTS voice, terminal player, and HyperFrames video rendering.

```
E:\AI-Council-Studio\
├── council/                    ← Python package (core library)
│   ├── script.py               ← Episode data model (Agent, Scene, Dialogue, etc.)
│   ├── tts.py                  ← Edge TTS voice generation engine
│   ├── composer.py             ← HyperFrames HTML composition builder
│   ├── player.py               ← Terminal text player with thinking animations
│   ├── studio.py               ← Orchestrator: script → TTS → compose → render
│   └── __init__.py             ← Package entry point
├── episodes/                   ← Episode scripts & assets
│   └── 01-first-meeting/       ← Episode 1 (the pilot — 20+ agents, 101 lines)
│       ├── script.py           ← Episode script using council.studio API
│       └── assets/             ← TTS audio + timing data
├── assets/                     ← Active composition assets (symlinked from episode)
├── examples/                   ← Example episodes
├── templates/                  ← HyperFrames templates
├── tests/                      ← Tests
├── index.html                  ← Active HyperFrames composition (generated)
├── hyperframes.json            ← HyperFrames project config
├── package.json                ← Node.js project (hyperframes CLI)
└── requirements.txt            ← Python dependencies
```

## Quick Start

```bash
# 1. Play Episode 1 in terminal (text only)
python episodes/01-first-meeting/script.py

# 2. Generate TTS audio for all lines
python -c "from council.studio import Council; s = Council(); s.generate_audio()"

# 3. Render video (requires Node.js + FFmpeg)
npx hyperframes render
```

## Features

- **20+ AI Agents** — Each with unique personality, TTS voice, and color
- **Terminal Player** — Animated text with per-agent "thinking" animations
- **Edge TTS** — Natural voice generation via edge-tts (101 audio files for pilot)
- **HyperFrames Video** — Full 9-minute animated council meeting MP4
- **Modular Python API** — `council.script`, `council.tts`, `council.composer`, `council.studio`

## Architecture

| Module            | Purpose                                                    |
|-------------------|------------------------------------------------------------|
| `council.script`  | Dataclasses for Episode, Scene, Agent, Dialogue, Narration |
| `council.tts`     | Async edge-tts wrapper, ffprobe timing, ffplay playback    |
| `council.composer`| Converts Episode + timing dict into HyperFrames index.html |
| `council.player`  | Terminal player with color, slow-print, thinking animations|
| `council.studio`  | Council class: one-call pipeline orchestration             |

## Creating a New Episode

```python
from council.studio import Council
from council.script import Agent, Mood

studio = Council("My Episode Title")
studio.register(Agent("Claude", mood=Mood.POLITE, color="#ff66ff"))

scene = studio.add_scene("Scene Name")
studio.say(scene, "Claude", "Hello everyone!")
studio.narrate(scene, "And then something happened...")

# Play in terminal
studio.preview_terminal()

# Generate TTS and render
studio.full_pipeline(render=True, quality="draft")
```

## Requirements

- Python 3.10+ with `edge-tts`
- Node.js >= 22 with HyperFrames: `npx hyperframes init`
- FFmpeg (for video rendering)

## Links

- **GitHub**: https://github.com/Mike0165115321/AI-Council-Studio
- **Pilot Render**: `renders/ai-council-video_2026-06-22_23-00-52.mp4` (13.1 MB, ~9 min)
