"""
council/player.py — Terminal Player for AI Council
===================================================
Plays episodes in the terminal with text animation + optional TTS audio.
"""
import os
import random
import sys
import time
from typing import Optional

from .script import Episode, Dialogue, Narration, Mood
from .tts import TTS


# ANSI Colors
class C:
    G = "\033[92m"; Y = "\033[93m"; C = "\033[96m"
    R = "\033[91m"; M = "\033[95m"; B = "\033[94m"
    W = "\033[97m"; BO = "\033[1m"; DI = "\033[2m"
    RE = "\033[0m"


MOOD_COLORS = {
    "professional": C.G, "cocky": C.C, "polite": C.M,
    "helpful": C.G, "extra": C.B, "hyper": C.Y,
    "overthinker": C.C, "eager": C.M, "confident": C.G,
    "chill": C.C, "arrogant": C.M, "sleepy": C.Y,
    "deep": C.C, "grumpy": C.R, "mysterious": C.R,
    "chaos": C.Y, "serious": C.M, "searchy": C.G,
    "confused": C.M,
}

THINKING_PHRASES = {
    "professional": ["กำลังประมวลผล...", "วิเคราะห์ข้อมูล...", "ครับ..."],
    "cocky": ["*หัวเราะ*", "ง่ายมาก", "อีกแล้ว..."],
    "polite": ["ขอโทษนะครับ...", "คือ...", "อืม..."],
    "helpful": ["Let me think...", "Alright!", "So..."],
    "hyper": ["คิดเร็วๆ!", "ตอบเลย!", "เร็ว!",],
    "sleepy": ["zzz...", "Zzz...", "*เครื่องร้อน*"],
    "deep": ["*คิดลึก*", "Hmm...", "วิเคราะห์แล้ว..."],
    "grumpy": ["*บ่น*", "สมัยก่อน...", "เฮอ..."],
    "chaos": ["HONK?", "???"],
}


def _mood_color(mood: str) -> str:
    return MOOD_COLORS.get(mood, C.W)


def _thinking(mood: str, duration: float):
    """Show thinking animation"""
    if duration <= 0:
        return
    phrases = THINKING_PHRASES.get(mood, THINKING_PHRASES["professional"])
    color = _mood_color(mood)
    start = time.time()
    while time.time() - start < duration:
        phrase = random.choice(phrases)
        dots = "." * random.randint(2, 4)
        sys.stdout.write(f"\r  {color}{C.DI}{phrase}{dots}{C.RE}   ")
        sys.stdout.flush()
        time.sleep(random.uniform(0.3, 0.6))
    sys.stdout.write(f"\r{' ' * 40}\r")
    sys.stdout.flush()


def _slow_print(text: str, speed: float = 0.02):
    """Print text character by character"""
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(speed * random.uniform(0.7, 1.3))
    sys.stdout.write("\n")
    sys.stdout.flush()


def play(episode: Episode, tts: Optional[TTS] = None):
    """Play episode in terminal with optional TTS"""
    print(f"\n  {C.BO}{C.W}{'='*55}{C.RE}")
    print(f"  {C.BO}{C.W}   {episode.title}{C.RE}")
    print(f"  {C.BO}{C.W}{'='*55}{C.RE}\n")

    line_idx = 0

    for scene in episode.scenes:
        print(f"\n  {C.DI}--- {scene.title} ---{C.RE}\n")
        time.sleep(1.0)

        for item in scene.content:
            if isinstance(item, Narration):
                for line in item.lines:
                    print(f"  {C.DI}{line}{C.RE}")
                    time.sleep(0.4)
                continue

            if isinstance(item, Dialogue):
                agent = episode.agents.get(item.agent)
                mood = agent.mood.value if agent else "professional"
                color = _mood_color(mood)

                # Think
                think_time = random.uniform(0.3, 1.5)
                _thinking(mood, think_time)

                # Speaker tag
                print(f"  {C.BO}{color}[ {item.agent} ]{C.RE}")

                if item.action:
                    print(f"  {color}{C.DI}{item.action}{C.RE}")

                # Speak
                key = f"line_{line_idx:04d}"
                if tts and tts.available:
                    audio_path = f"{tts.cache_dir}/{key}.mp3"
                    if os.path.exists(audio_path):
                        proc = tts.play(audio_path)
                        _slow_print(item.text, speed=0.008)
                        tts.wait(proc)
                    else:
                        _slow_print(item.text, speed=0.025)
                else:
                    _slow_print(item.text, speed=0.025)

                line_idx += 1
                time.sleep(0.3)

    print(f"\n  {C.G}{C.BO}{'='*55}{C.RE}")
    print(f"  {C.G}{C.BO}   -- End of Episode --{C.RE}")
    print(f"  {C.G}{C.BO}{'='*55}{C.RE}\n")



