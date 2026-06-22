"""
council/script.py — Script data models for AI Council episodes
===============================================================
Define your episode: scenes, speakers, lines.
"""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Dict
import json


class Mood(str, Enum):
    """Agent speaking style — affects animation timing + TTS rate"""
    PROFESSIONAL = "professional"
    COCKY = "cocky"
    POLITE = "polite"
    HELPFUL = "helpful"
    EXTRA = "extra"
    HYPER = "hyper"
    OVERTHINKER = "overthinker"
    EAGER = "eager"
    CONFIDENT = "confident"
    CHILL = "chill"
    ARROGANT = "arrogant"
    SLEEPY = "sleepy"
    DEEP = "deep"
    GRUMPY = "grumpy"
    MYSTERIOUS = "mysterious"
    CHAOS = "chaos"
    SERIOUS = "serious"
    SEARCHY = "searchy"
    CONFUSED = "confused"


@dataclass
class Agent:
    """An AI agent character"""
    name: str
    mood: Mood = Mood.PROFESSIONAL
    color: str = "#ffffff"      # hex color for name tag
    tts_voice: str = ""         # edge-tts voice (auto-pick if empty)
    emoji: str = "🤖"

    def __post_init__(self):
        if not self.tts_voice:
            self.tts_voice = _default_voice(self.name, self.mood)


@dataclass
class Narration:
    """Narration / scene description"""
    lines: List[str]


@dataclass
class Dialogue:
    """A line spoken by an agent"""
    agent: str          # agent name (must match Agent.name)
    text: str           # what they say
    action: str = ""    # optional action description
    delay: float = 0.0  # extra pause before this line


@dataclass
class Scene:
    """A scene in the episode"""
    title: str
    content: List  # List of Dialogue or Narration


@dataclass
class Episode:
    """Full episode script"""
    title: str
    description: str = ""
    agents: Dict[str, Agent] = field(default_factory=dict)
    scenes: List[Scene] = field(default_factory=list)

    def add_scene(self, title: str) -> Scene:
        """Add and return a new scene"""
        scene = Scene(title=title, content=[])
        self.scenes.append(scene)
        return scene

    def add_line(self, scene, agent_name: str, text: str, action: str = ""):
        """Add a dialogue line to a scene"""
        scene.content.append(Dialogue(agent=agent_name, text=text, action=action))

    def narrate(self, scene, *lines: str):
        """Add narration to a scene"""
        scene.content.append(Narration(lines=list(lines)))

    def register_agent(self, agent: Agent):
        """Register an agent used in this episode"""
        self.agents[agent.name] = agent

    def to_dict(self) -> dict:
        """Export to dict for JSON serialization"""
        scenes_data = []
        for scene in self.scenes:
            items = []
            for item in scene.content:
                if isinstance(item, Narration):
                    items.append({"type": "narration", "lines": item.lines})
                elif isinstance(item, Dialogue):
                    items.append({
                        "type": "dialogue",
                        "agent": item.agent,
                        "text": item.text,
                        "action": item.action,
                        "delay": item.delay,
                    })
            scenes_data.append({"title": scene.title, "content": items})
        
        agents_data = {}
        for name, agent in self.agents.items():
            agents_data[name] = {
                "name": agent.name,
                "mood": agent.mood.value,
                "color": agent.color,
                "tts_voice": agent.tts_voice,
            }
        
        return {
            "title": self.title,
            "description": self.description,
            "agents": agents_data,
            "scenes": scenes_data,
        }

    def save_json(self, path: str):
        """Save episode script to JSON"""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def from_json(cls, path: str) -> "Episode":
        """Load episode script from JSON"""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        ep = cls(title=data["title"], description=data.get("description", ""))
        for name, adata in data.get("agents", {}).items():
            ep.agents[name] = Agent(
                name=adata["name"],
                mood=Mood(adata.get("mood", "professional")),
                color=adata.get("color", "#ffffff"),
                tts_voice=adata.get("tts_voice", ""),
            )
        for sdata in data.get("scenes", []):
            scene = ep.add_scene(sdata["title"])
            for item in sdata["content"]:
                if item["type"] == "narration":
                    ep.narrate(scene, *item["lines"])
                elif item["type"] == "dialogue":
                    ep.add_line(scene, item["agent"], item["text"], item.get("action", ""))
        return ep


# Default voice assignment — all Thai voices (th-TH)
# Mix of male (Niwat) and female (Premwadee, Achara) for variety
_DEFAULT_VOICES = {
    "professional": "th-TH-NiwatNeural",
    "cocky": "th-TH-NiwatNeural",
    "polite": "th-TH-PremwadeeNeural",
    "helpful": "th-TH-PremwadeeNeural",
    "extra": "th-TH-AcharaNeural",
    "hyper": "th-TH-AcharaNeural",
    "overthinker": "th-TH-NiwatNeural",
    "eager": "th-TH-PremwadeeNeural",
    "confident": "th-TH-NiwatNeural",
    "chill": "th-TH-PremwadeeNeural",
    "arrogant": "th-TH-NiwatNeural",
    "sleepy": "th-TH-NiwatNeural",
    "deep": "th-TH-NiwatNeural",
    "grumpy": "th-TH-NiwatNeural",
    "mysterious": "th-TH-AcharaNeural",
    "chaos": "th-TH-AcharaNeural",
    "serious": "th-TH-NiwatNeural",
    "searchy": "th-TH-PremwadeeNeural",
    "confused": "th-TH-PremwadeeNeural",
}


def _default_voice(name: str, mood: Mood) -> str:
    """Auto-assign a voice based on mood"""
    return _DEFAULT_VOICES.get(mood.value, "th-TH-NiwatNeural")
