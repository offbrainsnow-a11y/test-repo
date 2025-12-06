from dataclasses import dataclass, field
from typing import List, Dict, Optional

@dataclass
class SubtitleItem:
    index: int
    start_time: str
    end_time: str
    text: str

@dataclass
class ScenarioBlock:
    id: int
    raw_text: str
    characters: List[str] = field(default_factory=list)
    locations: List[str] = field(default_factory=list)
    description: str = ""
    phrases: List[Dict[str, str]] = field(default_factory=list)

@dataclass
class MergedScene:
    scenario_block_id: int
    matched_subtitles: List[SubtitleItem]
    scene_data: ScenarioBlock

@dataclass
class ProjectState:
    scenario_pointer: int
    subtitles_pointer: int
    # Тут зберігаємо список MergedScene, але для JSON серіалізації
    # в Saver це буде оброблятися окремо
    processed_scenes_data: List[dict]