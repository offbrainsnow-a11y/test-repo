from typing import List
from models.Dataclasses import SubtitleItem, ScenarioBlock
from ai_services.ConnectorAi import ConnectorAi


class SyncNotFoundError(Exception):
    """AI не зміг знайти відповідність."""
    pass


class Connector:
    def __init__(self, scenario: List[ScenarioBlock], subtitles: List[SubtitleItem], ai: ConnectorAi):
        self.scenario = scenario
        self.subtitles = subtitles
        self.ai = ai

        self.current_scenario_pointer = 0
        self.current_subtitles_pointer = 0

        self.subtitles_window_size = 50  # Скільки сабів кидаємо в AI
        self.max_scene_slide = 5  # Глибина пошуку сусідніх сцен

    def is_finished(self):
        return self.current_scenario_pointer >= len(self.scenario)

    def get_progress(self):
        return self.current_scenario_pointer, self.current_subtitles_pointer

    def set_pointers(self, scen_idx: int, sub_idx: int):
        self.current_scenario_pointer = scen_idx
        self.current_subtitles_pointer = sub_idx

    def _get_subs_chunk(self):
        start = self.current_subtitles_pointer
        end = min(start + self.subtitles_window_size, len(self.subtitles))
        return self.subtitles[start:end]

    def _try_sync_sliding(self, subs_chunk):
        """Шукає сцену попереду або позаду, якщо поточна не підходить"""
        base_ptr = self.current_scenario_pointer

        # Шукаємо вперед і назад
        for offset in range(1, self.max_scene_slide + 1):
            for direction in [1, -1]:
                idx = base_ptr + (offset * direction)
                if 0 <= idx < len(self.scenario):
                    rest, _, merged = self.ai.connect(subs_chunk, self.scenario[idx])
                    if merged:
                        self.current_scenario_pointer = idx
                        return rest, merged
        return None, None

    def process_next(self):
        if self.is_finished(): return None

        subs_chunk = self._get_subs_chunk()
        current_scene = self.scenario[self.current_scenario_pointer]

        # 1. Спроба прямого з'єднання
        rest, _, merged = self.ai.connect(subs_chunk, current_scene)

        # 2. Якщо провал - шукаємо сусідів
        if not merged:
            rest, merged = self._try_sync_sliding(subs_chunk)

        # 3. Якщо все ще провал - кидаємо помилку для UI
        if not merged:
            raise SyncNotFoundError(f"Failed to sync scene {self.current_scenario_pointer}")

        # 4. Успіх - рухаємо поінтери
        used_count = len(subs_chunk) - len(rest)
        self.current_subtitles_pointer += used_count
        self.current_scenario_pointer += 1

        return merged