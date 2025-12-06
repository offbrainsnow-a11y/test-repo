# ai_services/GeminiClient.py (Новий файл, якщо хочете)
# Або можна імпортувати google-genai напряму в потрібних файлах.

from google import genai
from google.genai import types
from typing import Dict, Any, List


class GeminiClient:
    """Обгортка для клієнта Gemini API з логікою JSON-виводу."""

    def __init__(self, api_key: str, model: str = 'gemini-2.5-flash'):
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def generate_json(self, system_instruction: str, prompt: str, schema: Dict) -> Dict[str, Any]:
        """Відправляє запит до Gemini з вимогою повернути JSON за заданою схемою."""

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=types.Schema(**schema)
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=[prompt],
            config=config
        )

        # Оскільки Gemini повертає JSON-рядок, ми його парсимо
        return json.loads(response.text)