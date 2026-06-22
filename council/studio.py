"""
council/studio.py — Main Orchestrator for AI Council Studio
============================================================
One-stop class to create, test, and render AI Council episodes.

Usage:
  from council.studio import Council
  
  studio = Council("My Episode")
  studio.register(Agent("Claude", mood=Mood.POLITE))
  scene = studio.add_scene("Opening")
  studio.say(scene, "Claude", "Hello everyone!")
  studio.render("output.mp4")
"""
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

from .script import Episode, Scene, Agent, Dialogue, Narration, Mood
from .tts import TTS
from .composer import Composer


class Council:
    """Full Council episode production pipeline"""

    def __init__(self, title: str, work_dir: str = "."):
        self.episode = Episode(title=title)
        self.work_dir = Path(work_dir)
        self.tts = TTS(cache_dir=str(self.work_dir / "assets" / "tts"))
        self.composer = Composer(template_dir=str(self.work_dir / "templates"))
        self._scene = None

    def register(self, agent: Agent) -> "Council":
        """Register an agent"""
        self.episode.register_agent(agent)
        return self

    def add_scene(self, title: str) -> Scene:
        """Add a new scene and set as current"""
        self._scene = self.episode.add_scene(title)
        return self._scene

    def say(self, scene, agent_name: str, text: str, action: str = ""):
        """Add a dialogue line"""
        self.episode.add_line(scene, agent_name, text, action)

    def narrate(self, scene, *lines: str):
        """Add narration"""
        self.episode.narrate(scene, *lines)

    def preview_terminal(self):
        """Play episode in terminal (text + optional TTS)"""
        from .player import play
        play(self.episode, tts=self.tts)

    def generate_audio(self, status_cb=None):
        """Generate all TTS audio for the episode"""
        # Flatten all dialogue lines
        lines = []
        line_idx = 0
        for scene in self.episode.scenes:
            for item in scene.content:
                if isinstance(item, Dialogue):
                    agent = self.episode.agents.get(item.agent)
                    voice = agent.tts_voice if agent else "th-TH-NiwatNeural"
                    lines.append((f"line_{line_idx:04d}", item.text, voice))
                    line_idx += 1

        self.tts.generate_batch(lines, status_cb=status_cb)
        self.tts.save_timing(str(self.work_dir / "assets" / "timing.json"))

    def build_composition(self) -> float:
        """Build HyperFrames index.html. Returns total duration."""
        timing_path = str(self.work_dir / "assets" / "timing.json")
        if not os.path.exists(timing_path):
            raise FileNotFoundError(
                "Timing data not found! Run generate_audio() first "
                "or place timing.json in assets/"
            )
        with open(timing_path, "r", encoding="utf-8") as f:
            timing = json.load(f)

        duration = self.composer.compose(
            episode=self.episode,
            timing=timing,
            audio_dir="assets/tts",
            output=str(self.work_dir / "index.html"),
        )
        return duration

    def render(self, output: str = None, quality: str = "draft", fps: int = 30):
        """Render the episode to MP4 using HyperFrames CLI
        
        Args:
            output: output MP4 path (default: renders/{title}_timestamp.mp4)
            quality: draft | standard | high
            fps: 24 | 30 | 60
        """
        if output:
            cmd = f'npx hyperframes render --quality {quality} --fps {fps} --output "{output}"'
        else:
            cmd = f'npx hyperframes render --quality {quality} --fps {fps}'
        
        print(f"  Rendering: {cmd}")
        result = subprocess.run(cmd, shell=True, cwd=str(self.work_dir))
        return result.returncode

    def lint(self):
        """Lint the composition"""
        subprocess.run("npx hyperframes lint", shell=True, cwd=str(self.work_dir))

    def preview(self):
        """Open preview in browser"""
        subprocess.run("npx hyperframes preview", shell=True, cwd=str(self.work_dir))

    def full_pipeline(self, render: bool = True, quality: str = "draft"):
        """Run the full production pipeline:
        1. Generate TTS audio
        2. Build composition
        3. Lint
        4. Render (optional)
        """
        print(f"\n  {'='*50}")
        print(f"  AI Council Studio — {self.episode.title}")
        print(f"  {'='*50}\n")

        print("  [1/4] Generating TTS audio...")
        self.generate_audio(status_cb=lambda s: print(f"    {s}"))

        print("  [2/4] Building HyperFrames composition...")
        duration = self.build_composition()
        print(f"    Duration: {duration:.1f}s ({duration/60:.1f} min)")

        print("  [3/4] Linting...")
        self.lint()

        if render:
            print("  [4/4] Rendering MP4...")
            self.render(quality=quality)
        else:
            print("  [4/4] Skipped (no render flag)")

        print(f"\n  ✅ Done!\n")
