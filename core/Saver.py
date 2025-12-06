import json
import os
from dataclasses import asdict
from models.Dataclasses import ProjectState, MergedScene
from typing import List, Optional  # <<< ДОДАТИ ЦЕЙ ІМПОРТ

class Saver:
    def __init__(self, filepath="project_state.json"):
        self.filepath = filepath

    def save(self, scen_ptr: int, sub_ptr: int, scenes: List[MergedScene]):
        state = ProjectState(
            scenario_pointer=scen_ptr,
            subtitles_pointer=sub_ptr,
            processed_scenes_data=[asdict(s) for s in scenes]
        )
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(asdict(state), f, indent=2, ensure_ascii=False)

    def load(self) -> dict:
        if not os.path.exists(self.filepath):
            return None
        with open(self.filepath, 'r', encoding='utf-8') as f:
            return json.load(f)