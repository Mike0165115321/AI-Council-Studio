"""
council/tts.py — TTS Engine for AI Council
===========================================
Generates speech audio using edge-tts with per-agent voice profiles.
Plays via ffplay. Caches generated audio for reuse.
"""
import asyncio
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

try:
    import edge_tts
except ImportError:
    edge_tts = None


class TTS:
    """Text-to-Speech engine for council episodes"""

    def __init__(self, cache_dir: str = "assets/tts"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._timing = {}  # line_key -> duration

    @property
    def available(self) -> bool:
        """Check if TTS dependencies are installed"""
        if edge_tts is None:
            return False
        try:
            subprocess.run(["ffplay", "-version"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
            return True
        except Exception:
            return False

    def _get_duration(self, file_path: str) -> float:
        """Get audio duration in seconds using ffprobe"""
        try:
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", file_path],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip())
        except Exception:
            pass
        return 0.0

    async def _generate(self, text: str, voice: str, output_path: str) -> bool:
        """Generate TTS audio asynchronously"""
        if not text.strip():
            return False
        try:
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_path)
            return os.path.exists(output_path) and os.path.getsize(output_path) > 100
        except Exception as e:
            print(f"  [TTS Error] {e}", file=sys.stderr)
            return False

    def generate(self, text: str, voice: str, line_key: str) -> Optional[str]:
        """Generate TTS audio file. Returns path if successful."""
        output_path = str(self.cache_dir / f"{line_key}.mp3")
        
        # Return cached if exists
        if os.path.exists(output_path) and os.path.getsize(output_path) > 100:
            duration = self._get_duration(output_path)
            if duration > 0:
                self._timing[line_key] = duration
                return output_path
        
        # Generate new
        asyncio.run(self._generate(text, voice, output_path))
        
        duration = self._get_duration(output_path)
        if duration > 0:
            self._timing[line_key] = duration
            return output_path
        return None

    def generate_batch(self, lines: list, status_cb=None):
        """Generate TTS for multiple lines
        
        Args:
            lines: list of (line_key, text, voice) tuples
            status_cb: optional callback(status_string)
        """
        total = len(lines)
        for i, (key, text, voice) in enumerate(lines):
            if status_cb:
                status_cb(f"TTS: {i+1}/{total} — {text[:40]}...")
            self.generate(text, voice, key)

    def get_duration(self, line_key: str) -> float:
        """Get cached duration for a line"""
        return self._timing.get(line_key, 1.0)

    def play(self, file_path: str) -> subprocess.Popen:
        """Play audio via ffplay (non-blocking)"""
        if not os.path.exists(file_path):
            return None
        try:
            return subprocess.Popen(
                ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet",
                 "-volume", "80", file_path],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
        except Exception:
            return None

    def wait(self, proc: subprocess.Popen, timeout: float = 30.0):
        """Wait for playback to finish"""
        if proc is None:
            return
        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            try:
                proc.kill()
            except Exception:
                pass

    def save_timing(self, path: str):
        """Save timing data to JSON"""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._timing, f, indent=2)

    def load_timing(self, path: str):
        """Load timing data from JSON"""
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                self._timing = json.load(f)
