# ... (клас SceneSplitterAi, __init__, _heuristic_split залишаються без змін) ...

from ai_services.GeminiClient import GeminiClient
import re
from typing import List


class SceneSplitterAi:
    # ... (незмінні частини) ...

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = GeminiClient(api_key=api_key)  # Додаємо клієнт
        self._SCENE_HEADER_PATTERN = re.compile(
            r'(?m)^[\s\t]*(?:INT\.|EXT\.|INT/EXT|I/E\.|INT-|EXT-).*?$',
            re.IGNORECASE
        )

    # ... (метод split та _heuristic_split залишаються без змін) ...

    def _ai_split(self, text: str) -> List[str]:
        """
        Фолбек метод, використовує Gemini для вставки роздільника ###SCENE###.
        """
        # Увага: для довгих текстів тут має бути логіка ЧАНКІНГУ!

        print("   [Warning] AI Split logic is invoked. Sending text to Gemini...")

        system_instruction = "You are a script formatter. Your task is to analyze the text and insert the separator '###SCENE###' immediately before the start of every new logical scene, based on location or time shifts. Return ONLY the modified text."

        prompt = f"Insert the separator '###SCENE###' into the following unformatted script text:\n---\n{text}"

        try:
            # Використовуємо звичайний generate_content, оскільки нам потрібен модифікований текст, а не JSON
            response = self.client.client.models.generate_content(
                model=self.client.model,
                contents=[prompt],
                config=types.GenerateContentConfig(system_instruction=system_instruction)
            )

            # Розділяємо за новим маркером
            modified_text = response.text.strip()
            scenes = modified_text.split('###SCENE###')

            # Фільтруємо пусті рядки
            return [s.strip() for s in scenes if s.strip()]

        except Exception as e:
            print(f"   [Splitter ERROR] Gemini split failed: {e}. Falling back to rough paragraph split.")
            # Повертаємо стару заглушку, якщо Gemini не спрацював
            rough_split = text.split('\n\n\n')
            return [s.strip() for s in rough_split if s.strip()]