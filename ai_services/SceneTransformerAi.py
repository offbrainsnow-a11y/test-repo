from models.Dataclasses import ScenarioBlock
from ai_services.GeminiClient import GeminiClient  # Припустимо, ми створили GeminiClient
import json
from typing import Dict, Any, List


class SceneTransformerAi:
    def __init__(self, api_key: str):
        self.client = GeminiClient(api_key=api_key)

    def _get_schema(self) -> Dict[str, Any]:
        """Визначає JSON-схему для SceneBlock."""
        return {
            "type": "object",
            "properties": {
                "description": {
                    "type": "array", 
                    "description": "Описи сцени у вигляді текстових рядків.",
                },

                "characters": {
                    "type": "array", 
                    "description": "Список персонажів, що з'являються у сцені.",
                    "items": {"type": "string"}
                },

                "locations": {
                    "type": "array", 
                    "description": "Конкретні локації/предмети, згадані у сцені.",
                    "items": {"type": "string"}
                },
                
                "phrases": {
                    "type": "array",
                    "description": "Список діалогів у форматі [Персонаж]: [Репліка]",
                    "items": {
                        "type": "object",
                        "properties": {
                            "char": {"type": "string", "description": "Ім'я персонажа, який говорить."},
                            "text": {"type": "string", "description": "Точний текст діалогу або екшн-рядка."}
                        },
                        "required": ["char", "text"]
                    }
                }
            },
            "required": ["description", "characters", "phrases"]
        }

    def transform(self, block_id: int, raw_text: str) -> ScenarioBlock:
        system_instruction = "You are a specialized script parser. Analyze the raw text and structure it into JSON format."

        prompt = f"Analyze the following raw scenario text and extract the structured data:\n---\n{raw_text}\n---"

        try:
            json_data = self.client.generate_json(
                system_instruction=system_instruction,
                prompt=prompt,
                schema=self._get_schema()
            )

            # Перетворюємо згенерований JSON на ScenarioBlock
            return ScenarioBlock(
                id=block_id,
                raw_text=raw_text,
                description=json_data.get('description', ''),
                locations=json_data.get('locations', []),
                characters=json_data.get('characters', []),
                phrases=json_data.get('phrases', [])
            )
        except Exception as e:
            print(f"[Transformer ERROR] Gemini failed to transform block {block_id}: {e}")
            # Повертаємо заглушку при помилці, щоб не ламати конвеєр
            return ScenarioBlock(id=block_id, raw_text=raw_text, description="Transformation failed", phrases=[])