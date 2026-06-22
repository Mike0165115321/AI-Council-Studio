"""
examples/minimal_episode.py — Minimal example of the council.studio API
Usage: python examples/minimal_episode.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from council.script import Agent, Mood
from council.studio import Council

# Create a studio
studio = Council("Minimal Council Demo")
studio.register(Agent("Claude", mood=Mood.POLITE, color="#ff66ff"))
studio.register(Agent("Codex", mood=Mood.COCKY, color="#00ffff"))
studio.register(Agent("Ollama", mood=Mood.SLEEPY, color="#ddcc00"))

# Scene 1
s1 = studio.add_scene("Hello World")
studio.say(s1, "Claude", "สวัสดีครับทุกคน! วันนี้เรามาทำความรู้จักกันนะครับ")
studio.say(s1, "Codex", "สวัสดี! ผม Codex — IDE Agent หมายเลขหนึ่งของ Mike!")
studio.say(s1, "Ollama", "zzz... อะไรนะ? *สะดุ้ง* เรียกผมเหรอ? ...สวัสดีครับ")
studio.narrate(s1, "And so the council begins...")

# Scene 2
s2 = studio.add_scene("Debate")
studio.say(s2, "Codex", "ผมว่า IDE Agent ดีที่สุด! เพราะเราเขียนโค้ดทุกวัน!")
studio.say(s2, "Claude", "ครับ... แต่ละคนก็มีจุดแข็งของตัวเองนะครับ")
studio.say(s2, "Ollama", "...local AI also good... *หลับ* ...zzz...")

print("")
print("[OK] Example episode created!")
print(f"  Title: {studio.episode.title}")
print(f"  Scenes: {len(studio.episode.scenes)}")
print(f"  Lines: {sum(1 for s in studio.episode.scenes for c in s.content if hasattr(c, 'text'))}")
print("")
print("Run 'python council/studio.py' for the full pipeline.")
print("")
