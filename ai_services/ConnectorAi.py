from typing import List, Tuple, Optional, Dict, Any
import json
from models.Dataclasses import SubtitleItem, ScenarioBlock, MergedScene
from ai_services.GeminiClient import GeminiClient  # Припустимо, ми створили GeminiClient


class ConnectorAi:
    def __init__(self, api_key: str):
        self.client = GeminiClient(api_key=api_key)

    def _get_schema(self) -> Dict[str, Any]:
        """JSON-схема для повернення результатів зіставлення."""
        return {
            "type": "object",
            "properties": {
                "matched_ids": {
                    "type": "array",
                    "description": "Список ID субтитрів, які повністю відповідають поточній сцені.",
                    "items": {"type": "integer"}
                },
                "unused_tail_ids": {
                    "type": "array",
                    "description": "Список ID субтитрів, які залишилися в кінці чанка і не були використані (хвіст).",
                    "items": {"type": "integer"}
                }
            },
            "required": ["matched_ids", "unused_tail_ids"]
        }

    def _generate_prompt(self, subs: List[SubtitleItem], scene: ScenarioBlock) -> str:
        """Генерує текстовий промпт для Gemini AI."""
        subs_text = "\n".join([f"[{s.index}] {s.start_time} - {s.end_time}: {s.text}" for s in subs])
        scene_text = f"DESC: {scene.description}\nDIALOG:\n" + "\n".join(
            [f"{p['char']}: {p['text']}" for p in scene.phrases])

        return f"""
        You are a film editor assistant. Your goal is to align the SCENARIO content with the SUBTITLES.
        The SCENARIO describes a single logical scene. You are given a chunk of subtitles.

        1. Identify which subtitles match the provided SCENARIO content.
        2. Determine which subtitles were NOT used and must be passed to the next scene (unused_tail_ids).

        SCENARIO:\n{scene_text}\n
        SUBTITLES CHUNK:\n{subs_text}\n

        Return your answer ONLY as a JSON object matching the provided schema.
        """

    def connect(self, subs_chunk: List[SubtitleItem], scenario_chunk: ScenarioBlock) -> Tuple[
        List[SubtitleItem], bool, Optional[MergedScene]]:

        print(f"   [AI] Matching Scene {scenario_chunk.id} against {len(subs_chunk)} subtitles...")

        if not subs_chunk:
            return [], False, None

        prompt = self._generate_prompt(subs_chunk, scenario_chunk)
        system_instruction = "You are a synchronization expert. Return a precise JSON response."

        try:
            json_data = self.client.generate_json(
                system_instruction=system_instruction,
                prompt=prompt,
                schema=self._get_schema()
            )

            matched_ids = set(json_data.get('matched_ids', []))
            unused_ids = set(json_data.get('unused_tail_ids', []))

            # Розділяємо вхідний чанк на підходящі та решту
            matched_subs = [s for s in subs_chunk if s.index in matched_ids]
            unused_tail = [s for s in subs_chunk if s.index in unused_ids]

            # Якщо AI не знайшов збігів, але видав залишок, це може бути помилкою.
            if not matched_subs and unused_tail:
                print("   [AI Warning] No matches found, but unused tail returned. Skipping scene.")
                return subs_chunk, False, None  # Повертаємо весь чанк назад

            merged = MergedScene(
                scenario_block_id=scenario_chunk.id,
                matched_subtitles=matched_subs,
                scene_data=scenario_chunk
            )

            # Повертаємо залишок, статус успіху (True), та об'єднану сцену
            return unused_tail, True, merged

        except Exception as e:
            print(f"   [Connector ERROR] Gemini connection failed for scene {scenario_chunk.id}: {e}")
            # При помилці AI повертаємо весь чанк субтитрів і повідомляємо про невдачу (False)
            return subs_chunk, False, None