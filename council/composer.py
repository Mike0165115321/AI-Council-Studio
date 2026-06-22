"""
council/composer.py — HyperFrames Composition Builder
======================================================
Takes an Episode + TTS timing → generates index.html ready for render.
"""
import json
import os
from pathlib import Path
from typing import Dict, List

from .script import Episode, Dialogue, Narration, Agent


class Composer:
    """Builds HyperFrames HTML compositions from episode scripts"""

    def __init__(self, template_dir: str = "templates"):
        self.template_dir = Path(template_dir)

    def compose(self, episode: Episode, timing: Dict[str, float],
                audio_dir: str = "assets/tts", output: str = "index.html"):
        """Generate index.html from episode + timing data
        
        Args:
            episode: Episode object
            timing: dict of line_key -> duration (seconds)
            audio_dir: relative path to TTS audio files
            output: output HTML path
        """
        # Flatten all dialogue lines with timing
        flat_lines = self._flatten(episode, timing, audio_dir)
        total_duration = sum(l["end"] - l["start"] for l in flat_lines) + 5.0

        html = self._build_html(episode, flat_lines, total_duration, audio_dir)

        with open(output, "w", encoding="utf-8") as f:
            f.write(html)

        return total_duration

    def _flatten(self, episode: Episode, timing: Dict[str, float],
                 audio_dir: str = "assets/tts") -> List[dict]:
        """Flatten script into timeline with cumulative timing"""
        lines = []
        current_time = 0.0
        line_idx = 0

        for scene in episode.scenes:
            # Scene title card (2 seconds)
            lines.append({
                "type": "scene_title",
                "title": scene.title,
                "start": current_time,
                "end": current_time + 2.0,
            })
            current_time += 2.0

            for item in scene.content:
                if isinstance(item, Narration):
                    for line in item.lines:
                        dur = max(1.5, len(line) * 0.04)
                        lines.append({
                            "type": "narration",
                            "text": line,
                            "start": current_time,
                            "end": current_time + dur,
                        })
                        current_time += dur + 0.5

                elif isinstance(item, Dialogue):
                    key = f"line_{line_idx:04d}"
                    dur = timing.get(key, max(2.0, len(item.text) * 0.06))
                    
                    lines.append({
                        "type": "dialogue",
                        "agent": item.agent,
                        "text": item.text,
                        "action": item.action,
                        "audio": f"{audio_dir}/{key}.mp3",
                        "start": round(current_time, 2),
                        "end": round(current_time + dur, 2),
                        "line_key": key,
                    })
                    current_time += dur + 0.3
                    line_idx += 1

        return lines

    def _build_html(self, episode: Episode, flat_lines: List[dict],
                    total_duration: float, audio_dir: str) -> str:
        """Generate the full index.html"""
        # Mood → animation style mapping
        mood_enter = {
            "hyper": "y: -30, opacity: 0, scale: 0.8, duration: 0.3, ease: 'back.out(1.7)'",
            "chaos": "x: 60, opacity: 0, duration: 0.2, ease: 'power3.out'",
            "sleepy": "y: -40, opacity: 0, duration: 0.8, ease: 'power2.out'",
            "deep": "y: -30, opacity: 0, duration: 0.6, ease: 'power3.out'",
            "chill": "y: -30, opacity: 0, duration: 0.6, ease: 'sine.out'",
            "grumpy": "x: -50, opacity: 0, duration: 0.5, ease: 'power3.out'",
            "mysterious": "x: -60, opacity: 0, duration: 0.6, ease: 'expo.out'",
            "arrogant": "scale: 0.5, opacity: 0, duration: 0.4, ease: 'back.out(2)'",
            "eager": "y: -20, opacity: 0, duration: 0.25, ease: 'power2.out'",
            "overthinker": "y: -40, opacity: 0, duration: 0.7, ease: 'sine.out'",
        }
        default_enter = "y: -30, opacity: 0, duration: 0.4, ease: 'power3.out'"

        # Build HTML parts
        clips = []
        tweens = []
        clip_idx = 0

        for line in flat_lines:
            s = line["start"]
            e = line["end"]
            d = round(e - s, 2)

            if line["type"] == "scene_title":
                clips.append(f"""
  <div id="el{clip_idx}" class="scene-divider clip"
       data-start="{s:.1f}" data-duration="{d:.1f}" data-track-index="0">
    <div class="scene-title" id="st{clip_idx}">{line['title']}</div>
  </div>""")
                tweens.append(f"    tl.from('#st{clip_idx}', {{y: -50, opacity: 0, duration: 0.6, ease: 'power3.out'}}, {s + 0.3});")
                tweens.append(f"    tl.to('#st{clip_idx}', {{opacity: 0, duration: 0.3, ease: 'power2.in'}}, {e - 0.3});")

            elif line["type"] == "narration":
                clips.append(f"""
  <div id="el{clip_idx}" class="narration clip"
       data-start="{s:.1f}" data-duration="{d:.1f}" data-track-index="0">
    <div class="narration-text" id="nt{clip_idx}">{line['text']}</div>
  </div>""")
                tweens.append(f"    tl.from('#nt{clip_idx}', {{y: -20, opacity: 0, duration: 0.4, ease: 'power2.out'}}, {s + 0.2});")
                tweens.append(f"    tl.to('#nt{clip_idx}', {{opacity: 0, duration: 0.2, ease: 'power2.in'}}, {e - 0.2});")

            elif line["type"] == "dialogue":
                agent_name = line["agent"]
                agent = episode.agents.get(agent_name, Agent(name=agent_name))
                color = agent.color
                mood = agent.mood.value
                enter = mood_enter.get(mood, default_enter)
                safe_text = line["text"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', '&quot;')

                clips.append(f"""
  <div id="el{clip_idx}" class="dialogue clip"
       data-start="{s:.1f}" data-duration="{d:.1f}" data-track-index="0">
    <div class="speaker-tag" id="st{clip_idx}" style="color:{color}">{agent_name}</div>
    <div class="speech-text" id="sp{clip_idx}">{safe_text}</div>
  </div>
  <audio id="a{clip_idx}"
         data-start="{s:.1f}" data-duration="{d:.1f}" data-track-index="1"
         data-volume="0.85"
         src="{line['audio']}"></audio>""")
                
                # Entrance
                tweens.append(f"    tl.from('#st{clip_idx}', {{{enter}}}, {s + 0.15});")
                tweens.append(f"    tl.from('#sp{clip_idx}', {{y: 20, opacity: 0, duration: 0.4, ease: 'power2.out'}}, {s + 0.35});")
                # Exit
                tweens.append(f"    tl.to('#st{clip_idx}', {{opacity: 0, y: -15, duration: 0.15, ease: 'power2.in', overwrite: 'auto'}}, {e - 0.15});")
                tweens.append(f"    tl.to('#sp{clip_idx}', {{opacity: 0, y: -10, duration: 0.15, ease: 'power2.in', overwrite: 'auto'}}, {e - 0.15});")

            clip_idx += 1

        # Closing
        closing_start = total_duration - 4.0
        clips.append(f"""
  <div id="el_close" class="closing clip"
       data-start="{closing_start:.1f}" data-duration="4.0" data-track-index="0">
    <div class="closing-text">Thank you for watching!</div>
    <div class="closing-sub">-- AI Council Studio --</div>
  </div>""")
        tweens.append(f"    tl.from('.closing-text', {{y: -40, opacity: 0, duration: 0.7, ease: 'power3.out'}}, {closing_start + 0.5});")
        tweens.append(f"    tl.from('.closing-sub', {{y: 20, opacity: 0, duration: 0.5, ease: 'power2.out'}}, {closing_start + 0.8});")

        # Assemble HTML
        clips_str = "\n".join(clips)
        tweens_str = "\n".join(tweens)

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ overflow: hidden; }}
  [data-composition-id="root"] {{
    width: 100%; height: 100%;
    background: radial-gradient(ellipse at center, #1a1a2e 0%, #0f0f1a 100%);
    font-family: 'Segoe UI', system-ui, sans-serif;
    position: relative; overflow: hidden;
  }}
  .bg-grid {{
    position: absolute; inset: 0;
    background-image: linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
                      linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
    background-size: 40px 40px; pointer-events: none;
  }}
  .bg-orb {{
    position: absolute; width: 600px; height: 600px; border-radius: 50%;
    background: radial-gradient(circle, rgba(100,100,255,0.08) 0%, transparent 70%);
    top: 50%; left: 50%; transform: translate(-50%, -50%); pointer-events: none;
  }}
  .dialogue {{
    position: absolute; inset: 0; display: flex; flex-direction: column;
    justify-content: center; align-items: center; padding: 60px 80px; text-align: center;
  }}
  .speaker-tag {{
    font-size: 24px; font-weight: 700; letter-spacing: 2px;
    text-transform: uppercase; margin-bottom: 24px; opacity: 0;
  }}
  .speech-text {{
    font-size: 36px; font-weight: 500; line-height: 1.5;
    max-width: 1600px; opacity: 0;
  }}
  .narration {{
    position: absolute; inset: 0; display: flex; flex-direction: column;
    justify-content: center; align-items: center; padding: 60px 100px;
  }}
  .narration-text {{
    font-size: 28px; font-weight: 400; color: rgba(255,255,255,0.6);
    text-align: center; line-height: 1.6; opacity: 0;
  }}
  .scene-divider {{
    position: absolute; inset: 0; display: flex; justify-content: center;
    align-items: center; background: rgba(0,0,0,0.4);
  }}
  .scene-title {{
    font-size: 48px; font-weight: 700; color: rgba(255,255,255,0.8);
    text-align: center; letter-spacing: 4px; opacity: 0;
  }}
  .closing {{
    position: absolute; inset: 0; display: flex; flex-direction: column;
    justify-content: center; align-items: center; padding: 60px; text-align: center;
    background: radial-gradient(ellipse at center, #16213e 0%, #0a0a15 100%);
  }}
  .closing-text {{ font-size: 40px; font-weight: 700; color: rgba(100,255,150,0.9); opacity: 0; }}
  .closing-sub {{ font-size: 22px; color: rgba(255,255,255,0.5); margin-top: 20px; opacity: 0; }}
</style>
</head>
<body>
<div data-composition-id="root" data-width="1920" data-height="1080" data-start="0">
  <div class="bg-grid"></div>
  <div class="bg-orb"></div>
{clips_str}
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{tweens_str}
    window.__timelines["root"] = tl;
  </script>
</div>
</body>
</html>"""
        return html
