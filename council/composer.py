"""
council/composer.py — HyperFrames Composition Builder
======================================================
Takes an Episode + TTS timing → generates a dynamic multi-scene
index.html with animated agent cards, per-scene backgrounds,
and mood-driven visual variety.
"""
import json
import os
from pathlib import Path
from typing import Dict, List

from .script import Episode, Dialogue, Narration, Agent


# ── Scene visual themes ──────────────────────────────────────────
SCENE_THEMES = [
    {  # 0: THE OPENING — regal dark purple
        "bg": "radial-gradient(ellipse at 30% 40%, #1e1136 0%, #0d081a 60%, #05020a 100%)",
        "accent": "#00ff88", "orb_color": "rgba(0,255,136,0.06)",
        "particles": "circuit",
    },
    {  # 1: THE GREAT DEBATE — warm amber conflict
        "bg": "radial-gradient(ellipse at 60% 30%, #2a1a0a 0%, #1a0f05 60%, #0a0502 100%)",
        "accent": "#ff8844", "orb_color": "rgba(255,136,68,0.07)",
        "particles": "debate",
    },
    {  # 2: LOCAL vs CLOUD — cool tech cyan
        "bg": "radial-gradient(ellipse at 50% 60%, #0a1a2a 0%, #050d1a 60%, #02050a 100%)",
        "accent": "#44ddff", "orb_color": "rgba(68,221,255,0.06)",
        "particles": "grid",
    },
    {  # 3: THE UNINVITED GUEST — chaotic magenta-orange
        "bg": "radial-gradient(ellipse at 40% 50%, #2a0a1a 0%, #1a0510 60%, #0a0205 100%)",
        "accent": "#ff44aa", "orb_color": "rgba(255,68,170,0.08)",
        "particles": "glitch",
    },
    {  # 4: WORKFLOW CHAOS — bright green-teal
        "bg": "radial-gradient(ellipse at 70% 50%, #0a2a1a 0%, #051a0d 60%, #020a05 100%)",
        "accent": "#44ffaa", "orb_color": "rgba(68,255,170,0.06)",
        "particles": "nodes",
    },
    {  # 5: CONFESSION — soft violet-pink
        "bg": "radial-gradient(ellipse at 50% 50%, #1a0a2a 0%, #0f051a 60%, #05020a 100%)",
        "accent": "#cc66ff", "orb_color": "rgba(204,102,255,0.06)",
        "particles": "glow",
    },
    {  # 6: FAREWELL — optimistic blue
        "bg": "radial-gradient(ellipse at 50% 60%, #0a1a2e 0%, #050d1a 60%, #020510 100%)",
        "accent": "#66ccff", "orb_color": "rgba(102,204,255,0.05)",
        "particles": "stars",
    },
]

# Long-running scenes get extra particles between dialogue lines
PARTICLE_DECORATIONS = {
    "circuit": """
    <div class="deco-line hl" style="left:15%;top:30%;width:200px;height:2px;background:linear-gradient(90deg,transparent,{accent},transparent);"></div>
    <div class="deco-line vl" style="left:25%;top:20%;width:2px;height:250px;background:linear-gradient(180deg,transparent,{accent},transparent);"></div>
    <div class="deco-dot" style="left:25%;top:30%;width:6px;height:6px;border-radius:50%;background:{accent};"></div>
    <div class="deco-line hl" style="right:20%;bottom:25%;width:160px;height:2px;background:linear-gradient(270deg,transparent,{accent},transparent);"></div>
    <div class="deco-dot" style="right:20%;bottom:25%;width:6px;height:6px;border-radius:50%;background:{accent};"></div>
    """,
    "debate": """
    <div class="deco-line vl" style="left:50%;top:5%;width:2px;height:200px;background:linear-gradient(180deg,transparent,{accent},transparent);"></div>
    <div class="deco-line hl" style="left:15%;top:50%;width:120px;height:2px;background:linear-gradient(90deg,transparent,{accent},transparent);"></div>
    <div class="deco-line hl" style="right:15%;top:50%;width:120px;height:2px;background:linear-gradient(270deg,transparent,{accent},transparent);"></div>
    """,
    "grid": """
    <div class="deco-line hl" style="left:10%;top:20%;width:300px;height:1px;background:linear-gradient(90deg,transparent,{accent}44,transparent);"></div>
    <div class="deco-line hl" style="left:10%;top:40%;width:300px;height:1px;background:linear-gradient(90deg,transparent,{accent}44,transparent);"></div>
    <div class="deco-line vl" style="left:30%;top:10%;width:1px;height:300px;background:linear-gradient(180deg,transparent,{accent}44,transparent);"></div>
    """,
    "glitch": """
    <div class="deco-line hl" style="left:5%;top:25%;width:400px;height:3px;background:linear-gradient(90deg,transparent,{accent}66,transparent);filter:blur(2px);"></div>
    <div class="deco-line hl" style="left:0%;top:70%;width:350px;height:2px;background:linear-gradient(90deg,transparent,#ff664466,transparent);filter:blur(1px);"></div>
    """,
    "nodes": """
    <div class="deco-line vl" style="left:20%;top:10%;width:2px;height:200px;background:linear-gradient(180deg,transparent,{accent}44,transparent);"></div>
    <div class="deco-line vl" style="right:25%;top:30%;width:2px;height:180px;background:linear-gradient(180deg,transparent,{accent}44,transparent);"></div>
    <div class="deco-dot" style="left:20%;top:30%;width:8px;height:8px;border-radius:50%;background:{accent};filter:blur(1px);"></div>
    <div class="deco-dot" style="right:25%;top:40%;width:8px;height:8px;border-radius:50%;background:{accent};filter:blur(1px);"></div>
    """,
    "glow": """
    <div class="deco-line hl" style="left:30%;top:15%;width:250px;height:1px;background:linear-gradient(90deg,transparent,{accent}44,transparent);"></div>
    <div class="deco-line hl" style="right:20%;bottom:20%;width:200px;height:1px;background:linear-gradient(270deg,transparent,{accent}44,transparent);"></div>
    <div class="deco-dot" style="left:15%;top:40%;width:10px;height:10px;border-radius:50%;background:{accent}44;filter:blur(3px);"></div>
    <div class="deco-dot" style="right:30%;top:60%;width:12px;height:12px;border-radius:50%;background:{accent}44;filter:blur(4px);"></div>
    """,
    "stars": """
    <div class="deco-dot" style="left:10%;top:15%;width:3px;height:3px;border-radius:50%;background:{accent};"></div>
    <div class="deco-dot" style="right:15%;top:25%;width:4px;height:4px;border-radius:50%;background:{accent};"></div>
    <div class="deco-dot" style="left:40%;top:10%;width:3px;height:3px;border-radius:50%;background:{accent};"></div>
    <div class="deco-dot" style="right:35%;bottom:20%;width:4px;height:4px;border-radius:50%;background:{accent};"></div>
    <div class="deco-dot" style="left:60%;top:30%;width:3px;height:3px;border-radius:50%;background:{accent};"></div>
    """,
}

# ── Agent position (deterministic hash) ──────────────────────────
# 0 = left, 1 = center, 2 = right
_AGENT_POSITIONS = {
    "opencode (Steward)": 0,
    "DeepSeek": 0,
    "Ollama (local)": 0,
    "Claude": 0,
    "Tabnine": 0,
    "Continue": 0,
    "Cagent": 0,
    "Devin": 1,
    "Gemini": 1,
    "Cursor": 1,
    "n8n": 1,
    "Augment": 1,
    "Factory": 1,
    "Cody": 1,
    "Codex": 2,
    "ChatGPT": 2,
    "Copilot": 2,
    "Windsurf": 2,
    "Cline": 2,
    "Goose": 2,
}


def _agent_position(name: str) -> int:
    return _AGENT_POSITIONS.get(name, hash(name) % 3)


# ── Mood → entrance/exits ────────────────────────────────────────
MOOD_ENTER = {
    "professional": "x: -80, opacity: 0, duration: 0.5, ease: 'power3.out'",
    "cocky":       "x: 80, opacity: 0, duration: 0.35, ease: 'back.out(1.7)'",
    "polite":      "y: -40, opacity: 0, duration: 0.5, ease: 'sine.out'",
    "helpful":     "y: 40, opacity: 0, duration: 0.4, ease: 'power2.out'",
    "extra":       "scale: 0.3, opacity: 0, duration: 0.4, ease: 'back.out(2.5)'",
    "hyper":       "y: -60, opacity: 0, scale: 0.7, duration: 0.3, ease: 'back.out(1.7)'",
    "overthinker": "y: -50, opacity: 0, duration: 0.7, ease: 'sine.out'",
    "eager":       "x: -60, opacity: 0, duration: 0.25, ease: 'power3.out'",
    "confident":   "scale: 0.6, opacity: 0, duration: 0.4, ease: 'power3.out'",
    "chill":       "y: 40, opacity: 0, duration: 0.6, ease: 'sine.out'",
    "arrogant":    "scale: 0.4, opacity: 0, duration: 0.35, ease: 'back.out(2)'",
    "sleepy":      "y: -60, opacity: 0, duration: 0.8, ease: 'power2.out'",
    "deep":        "x: -80, opacity: 0, duration: 0.6, ease: 'power3.out'",
    "grumpy":      "x: 80, opacity: 0, duration: 0.5, ease: 'power2.out'",
    "mysterious":  "x: -100, opacity: 0, duration: 0.6, ease: 'expo.out'",
    "chaos":       "scale: 0.2, rotation: 15, opacity: 0, duration: 0.25, ease: 'power2.out'",
    "serious":     "y: -40, opacity: 0, duration: 0.4, ease: 'power2.out'",
    "searchy":     "x: -70, opacity: 0, duration: 0.45, ease: 'sine.out'",
    "confused":    "scale: 0.7, opacity: 0, rotation: -5, duration: 0.5, ease: 'sine.out'",
}
DEFAULT_ENTER = "y: -30, opacity: 0, duration: 0.4, ease: 'power3.out'"


class Composer:
    """Builds HyperFrames HTML compositions from episode scripts"""

    def __init__(self, template_dir: str = "templates"):
        self.template_dir = Path(template_dir)

    def compose(self, episode: Episode, timing: Dict[str, float],
                audio_dir: str = "assets/tts", output: str = "index.html"):
        """Generate index.html from episode + timing data"""
        flat_lines = self._flatten(episode, timing, audio_dir)
        total_duration = sum(l["end"] - l["start"] for l in flat_lines) + 5.0

        html = self._build_html(episode, flat_lines, total_duration, audio_dir)

        with open(output, "w", encoding="utf-8") as f:
            f.write(html)

        return total_duration

    # ── Flatten ──────────────────────────────────────────────────

    def _flatten(self, episode: Episode, timing: Dict[str, float],
                 audio_dir: str = "assets/tts") -> List[dict]:
        """Flatten script into timeline with cumulative timing"""
        lines = []
        current_time = 0.0
        line_idx = 0
        scene_idx = 0

        for scene in episode.scenes:
            theme = SCENE_THEMES[scene_idx % len(SCENE_THEMES)]

            # Scene background clip (covers entire scene)
            scene_start = current_time

            # Scene title card (2.5s)
            lines.append({
                "type": "scene_title",
                "title": scene.title,
                "scene_idx": scene_idx,
                "theme": theme,
                "start": current_time,
                "end": current_time + 2.5,
            })
            current_time += 2.5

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

                    agent = episode.agents.get(item.agent, Agent(name=item.agent))
                    pos = _agent_position(item.agent)

                    lines.append({
                        "type": "dialogue",
                        "agent": item.agent,
                        "agent_obj": agent,
                        "text": item.text,
                        "action": item.action,
                        "audio": f"{audio_dir}/{key}.mp3",
                        "start": round(current_time, 2),
                        "end": round(current_time + dur, 2),
                        "line_key": key,
                        "position": pos,
                    })
                    current_time += dur + 0.3
                    line_idx += 1

            # Scene end marker
            lines.append({
                "type": "scene_end",
                "scene_idx": scene_idx,
                "theme": theme,
                "start": scene_start,
                "end": current_time,
            })
            scene_idx += 1

        return lines

    # ── HTML builder ─────────────────────────────────────────────

    def _build_html(self, episode: Episode, flat_lines: List[dict],
                    total_duration: float, audio_dir: str) -> str:
        clips = []
        tweens = []
        clip_idx = 0

        # Track scene bg indices (we only emit one per scene)
        scene_bg_emitted = set()

        for line in flat_lines:
            s = line["start"]
            e = line["end"]
            d = round(e - s, 2)

            # ── Scene background (once per scene) ────────────
            if line["type"] in ("scene_title", "scene_end"):
                si = line["scene_idx"]
                if si not in scene_bg_emitted:
                    theme = line["theme"]
                    scene_bg_emitted.add(si)
                    # Find the actual scene end
                    scene_end = e
                    for later in flat_lines:
                        if later.get("scene_idx") == si and later["type"] == "scene_end":
                            scene_end = later["end"]
                            break
                    bg_dur = round(scene_end - s, 1)

                    particles = PARTICLE_DECORATIONS.get(
                        theme["particles"], ""
                    ).replace("{accent}", theme["accent"])

                    clips.append(fR"""
  <div id="el{clip_idx}" class="scene-bg clip"
       data-start="{s:.1f}" data-duration="{bg_dur:.1f}" data-track-index="{si + 10}"
       style="background: {theme['bg']};">
    <div class="scene-orb" style="background: radial-gradient(circle, {theme['orb_color']} 0%, transparent 70%);width:800px;height:800px;top:50%;left:50%;transform:translate(-50%,-50%);"></div>
    <div class="bg-grid"></div>
    {particles}
  </div>""")
                    tweens.append(
                        f"    tl.from('#el{clip_idx} .scene-orb', {{scale: 0.5, opacity: 0, duration: 1.0, ease: 'sine.out'}}, {s + 0.3});"
                    )
                    clip_idx += 1

            # ── Scene title ──────────────────────────────────
            if line["type"] == "scene_title":
                theme = line["theme"]
                clips.append(fR"""
  <div id="el{clip_idx}" class="scene-divider clip"
       data-start="{s:.1f}" data-duration="{d:.1f}" data-track-index="1"
       style="background: rgba(0,0,0,0.5);">
    <div class="scene-number" style="color: {theme['accent']};">— SCENE {line['scene_idx'] + 1} —</div>
    <div class="scene-title" id="st{clip_idx}" style="color: {theme['accent']};">{line['title']}</div>
    <div class="scene-line" style="background: {theme['accent']};"></div>
  </div>""")
                tweens.append(
                    f"    tl.from('#st{clip_idx}', {{y: -60, opacity: 0, duration: 0.7, ease: 'power3.out'}}, {s + 0.5});"
                )
                tweens.append(
                    f"    tl.to('#st{clip_idx}', {{opacity: 0, y: 20, duration: 0.4, ease: 'power2.in'}}, {e - 0.5});"
                )
                clip_idx += 1

            # ── Narration ────────────────────────────────────
            elif line["type"] == "narration":
                clips.append(fR"""
  <div id="el{clip_idx}" class="narration clip"
       data-start="{s:.1f}" data-duration="{d:.1f}" data-track-index="1">
    <div class="nt-backdrop"></div>
    <div class="narration-text" id="nt{clip_idx}">{line['text']}</div>
  </div>""")
                tweens.append(
                    f"    tl.from('#nt{clip_idx}', {{y: 30, opacity: 0, duration: 0.5, ease: 'power2.out'}}, {s + 0.3});"
                )
                tweens.append(
                    f"    tl.to('#nt{clip_idx}', {{opacity: 0, y: -15, duration: 0.3, ease: 'power2.in'}}, {e - 0.3});"
                )
                clip_idx += 1

            # ── Dialogue ─────────────────────────────────────
            elif line["type"] == "dialogue":
                agent_name = line["agent"]
                agent = line["agent_obj"]
                color = agent.color
                mood = agent.mood.value
                pos = line["position"]
                enter = MOOD_ENTER.get(mood, DEFAULT_ENTER)
                safe_text = (
                    line["text"]
                    .replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                    .replace('"', "&quot;")
                )
                safe_action = (
                    line["action"].replace("&", "&amp;").replace("<", "&lt;")
                    if line["action"]
                    else ""
                )
                initial = agent_name[0].upper()

                # Position classes — no CSS transform (GSAP handles centering)
                pos_cls = {0: "pos-left", 1: "pos-center", 2: "pos-right"}[pos]
                if pos == 0:  # left
                    card_style = "left: 4%; top: 50%; width: 52%;"
                elif pos == 2:  # right
                    card_style = "right: 4%; top: 50%; width: 52%;"
                else:  # center
                    card_style = "left: 50%; top: 42%; width: 60%;"

                clips.append(fR"""
  <div id="el{clip_idx}" class="dialogue clip {pos_cls}"
       data-start="{s:.1f}" data-duration="{d:.1f}" data-track-index="1"
       style="{card_style}">
    <div class="agent-card" id="card{clip_idx}" style="--accent: {color};">
      <div class="agent-avatar" id="av{clip_idx}" style="background: {color}; box-shadow: 0 0 30px {color}44;">
        <span class="avatar-letter">{initial}</span>
      </div>
      <div class="agent-bubble" id="ab{clip_idx}">
        <div class="agent-name" style="color: {color};">{agent_name}</div>
        {f'<div class="agent-action">{safe_action}</div>' if safe_action else ''}
        <div class="agent-text" id="sp{clip_idx}">{safe_text}</div>
      </div>
    </div>
  </div>
  <audio id="a{clip_idx}"
         data-start="{s:.1f}" data-duration="{d:.1f}" data-track-index="2"
         data-volume="0.85"
         src="{line['audio']}"></audio>""")

                # Container entrance (fromTo to maintain centering via yPercent/xPercent)
                if pos == 0:
                    cont_from = "yPercent: -50, x: -80, opacity: 0"
                    cont_to = "yPercent: -50, x: 0, opacity: 1"
                elif pos == 2:
                    cont_from = "yPercent: -50, x: 80, opacity: 0"
                    cont_to = "yPercent: -50, x: 0, opacity: 1"
                else:
                    cont_from = "xPercent: -50, yPercent: -50, y: -60, opacity: 0"
                    cont_to = "xPercent: -50, yPercent: -50, y: 0, opacity: 1"
                tweens.append(
                    f"    tl.fromTo('#el{clip_idx}', {{{cont_from}}}, {{{cont_to}, duration: 0.4, ease: 'power3.out'}}, {s + 0.15});"
                )

                # Avatar entrance (delayed from container)
                pulse_repeats = max(2, int(d / 0.8))
                if pos == 0:
                    av_from = "x: -60, opacity: 0"
                elif pos == 2:
                    av_from = "x: 60, opacity: 0"
                else:
                    av_from = "y: -40, opacity: 0, scale: 0.5"
                tweens.append(
                    f"    tl.from('#av{clip_idx}', {{{av_from}, duration: 0.4, ease: 'power2.out'}}, {s + 0.3});"
                )
                # Bubble entrance
                tweens.append(
                    f"    tl.from('#ab{clip_idx}', {{{enter}}}, {s + 0.4});"
                )
                # Avatar subtle pulse during speech (finite repeats)
                tweens.append(
                    f"    tl.to('#av{clip_idx}', {{scale: 1.08, duration: 0.4, yoyo: true, repeat: {pulse_repeats}, ease: 'sine.inOut', overwrite: 'auto'}}, {s + 0.7});"
                )
                # Exit — animate inner card, outer container just fades
                exit_off = {0: 100, 1: 0, 2: -100}[pos]
                tweens.append(
                    f"    tl.to('#card{clip_idx}', {{opacity: 0, x: {exit_off}, duration: 0.25, ease: 'power2.in', overwrite: 'auto'}}, {e - 0.25});"
                )
                # Container fade at same time
                tweens.append(
                    f"    tl.to('#el{clip_idx}', {{opacity: 0, duration: 0.25, ease: 'power2.in', overwrite: 'auto'}}, {e - 0.25});"
                )
                clip_idx += 1

        # ── Closing ──────────────────────────────────────────
        closing_start = total_duration - 4.0
        clips.append(fR"""
  <div id="el_close" class="closing clip"
       data-start="{closing_start:.1f}" data-duration="4.0" data-track-index="1">
    <div class="closing-orb"></div>
    <div class="closing-text">Thank you for watching!</div>
    <div class="closing-sub">— AI Council Studio —</div>
  </div>""")
        tweens.append(
            f"    tl.from('.closing-text', {{y: -50, opacity: 0, duration: 0.8, ease: 'power3.out'}}, {closing_start + 0.5});"
        )
        tweens.append(
            f"    tl.from('.closing-sub', {{y: 30, opacity: 0, duration: 0.6, ease: 'power2.out'}}, {closing_start + 0.9});"
        )
        tweens.append(
            f"    tl.from('.closing-orb', {{scale: 0, opacity: 0, duration: 1.2, ease: 'expo.out'}}, {closing_start + 0.2});"
        )

        clips_str = "\n".join(clips)
        tweens_str = "\n".join(tweens)

        # ── Assemble HTML ────────────────────────────────────
        html = fR"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ overflow: hidden; background: #000; }}

  [data-composition-id="root"] {{
    width: 100%; height: 100%; position: relative; overflow: hidden;
    font-family: 'Segoe UI', system-ui, sans-serif;
  }}

  /* ── Scene background ── */
  .scene-bg {{
    position: absolute; inset: 0;
  }}
  .scene-orb {{
    position: absolute; border-radius: 50%; pointer-events: none;
  }}
  .bg-grid {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(255,255,255,0.015) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255,255,255,0.015) 1px, transparent 1px);
    background-size: 60px 60px; pointer-events: none;
  }}

  /* ── Decorative particles ── */
  .deco-line {{ position: absolute; pointer-events: none; }}
  .deco-dot  {{ position: absolute; pointer-events: none; }}

  /* ── Scene title ── */
  .scene-divider {{
    position: absolute; inset: 0; z-index: 10;
    display: flex; flex-direction: column;
    justify-content: center; align-items: center;
    background: rgba(0,0,0,0.55);
  }}
  .scene-number {{
    font-size: 18px; font-weight: 600; letter-spacing: 6px;
    margin-bottom: 20px; opacity: 0.6;
  }}
  .scene-title {{
    font-size: 52px; font-weight: 800; text-align: center;
    letter-spacing: 4px; text-transform: uppercase;
    text-shadow: 0 0 60px currentColor;
  }}
  .scene-line {{
    width: 80px; height: 3px; margin-top: 24px; border-radius: 2px;
  }}

  /* ── Narration ── */
  .narration {{
    position: absolute; bottom: 8%; left: 10%; right: 10%; z-index: 10;
    display: flex; justify-content: center; align-items: center;
    padding: 20px 40px;
  }}
  .nt-backdrop {{
    position: absolute; inset: 0;
    background: rgba(0,0,0,0.4);
    border-radius: 12px;
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.06);
  }}
  .narration-text {{
    position: relative;
    font-size: 24px; font-weight: 400;
    color: rgba(255,255,255,0.65);
    text-align: center; line-height: 1.6;
    font-style: italic;
  }}

  /* ── Dialogue / agent card ── */
  .dialogue {{
    position: absolute; z-index: 10;
  }}
  .agent-card {{
    display: flex; align-items: flex-start; gap: 20px;
    background: rgba(10,10,20,0.5);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 24px 28px;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    box-shadow: 0 8px 40px rgba(0,0,0,0.4),
                inset 0 1px 0 rgba(255,255,255,0.05);
  }}
  .pos-left .agent-card {{
    flex-direction: row;
  }}
  .pos-center .agent-card {{
    flex-direction: column; align-items: center; text-align: center;
  }}
  .pos-right .agent-card {{
    flex-direction: row-reverse; text-align: right;
  }}

  .agent-avatar {{
    flex-shrink: 0;
    width: 60px; height: 60px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
  }}
  .pos-left .agent-avatar {{ margin-top: 4px; }}
  .pos-center .agent-avatar {{ margin-bottom: 8px; }}
  .pos-right .agent-avatar {{ margin-top: 4px; }}

  .avatar-letter {{
    font-size: 24px; font-weight: 700; color: #fff;
    text-shadow: 0 2px 8px rgba(0,0,0,0.3);
  }}

  .agent-bubble {{
    flex: 1; min-width: 0;
  }}
  .pos-center .agent-bubble {{
    display: flex; flex-direction: column; align-items: center;
  }}

  .agent-name {{
    font-size: 18px; font-weight: 700; letter-spacing: 1px;
    text-transform: uppercase; margin-bottom: 4px;
  }}
  .agent-action {{
    font-size: 15px; font-style: italic;
    color: rgba(255,255,255,0.5); margin: 2px 0 6px;
  }}
  .agent-text {{
    font-size: 26px; font-weight: 500; line-height: 1.5;
    color: rgba(255,255,255,0.92);
  }}
  .pos-center .agent-text {{
    max-width: 80%;
  }}

  /* ── Closing ── */
  .closing {{
    position: absolute; inset: 0; z-index: 20;
    display: flex; flex-direction: column;
    justify-content: center; align-items: center;
    background: radial-gradient(ellipse at center, #0a1a2e 0%, #030810 100%);
  }}
  .closing-orb {{
    position: absolute; width: 500px; height: 500px; border-radius: 50%;
    background: radial-gradient(circle, rgba(100,200,255,0.06) 0%, transparent 70%);
    top: 50%; left: 50%; transform: translate(-50%, -50%);
  }}
  .closing-text {{
    font-size: 44px; font-weight: 700;
    color: rgba(100,220,255,0.9);
    text-shadow: 0 0 60px rgba(100,220,255,0.2);
    z-index: 1;
  }}
  .closing-sub {{
    font-size: 20px; color: rgba(255,255,255,0.4);
    margin-top: 16px; letter-spacing: 3px; z-index: 1;
  }}
</style>
</head>
<body>
<div data-composition-id="root" data-width="1920" data-height="1080" data-start="0">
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
