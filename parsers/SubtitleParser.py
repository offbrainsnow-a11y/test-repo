import re
import os
from typing import List
from models.Dataclasses import SubtitleItem


class SubtitleParser:
    """
    Парсер для файлів субтитрів (.srt).
    Використовує regex для надійної екстракції блоків навіть при поганому форматуванні.
    """

    # Regex патерн для стандартного SRT блоку:
    # 1 (Index)
    # 00:00:01,000 --> 00:00:04,000 (Time)
    # Text line 1 (Text)
    # Text line 2
    _SRT_PATTERN = re.compile(
        r'(\d+)\n(\d{2}:\d{2}:\d{2}[,.]\d{3}) --> (\d{2}:\d{2}:\d{2}[,.]\d{3})\n((?:(?!\n\n).)*)',
        re.DOTALL
    )

    def parse(self, filepath: str) -> List[SubtitleItem]:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Subtitle file not found: {filepath}")

        # Спроба читати з різними кодуваннями (часта проблема субтитрів)
        content = self._read_file_safe(filepath)

        # Нормалізація закінчень рядків
        content = content.replace('\r\n', '\n').replace('\r', '\n')

        subtitles = []

        # Знаходимо всі збіги
        matches = self._SRT_PATTERN.findall(content + "\n\n")  # \n\n щоб захопити останній блок

        for match in matches:
            index, start, end, text = match

            # Очищення тексту від HTML тегів (наприклад, <i>text</i>)
            clean_text = re.sub(r'<[^>]+>', '', text).strip()

            subtitles.append(SubtitleItem(
                index=int(index),
                start_time=start.replace(',', '.'),  # Уніфікація розділювача
                end_time=end.replace(',', '.'),
                text=clean_text
            ))

        print(f"[SubtitleParser] Parsed {len(subtitles)} items from {os.path.basename(filepath)}")
        return subtitles

    def _read_file_safe(self, filepath: str) -> str:
        encodings = ['utf-8', 'utf-8-sig', 'cp1251', 'windows-1252']
        for enc in encodings:
            try:
                with open(filepath, 'r', encoding=enc) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        raise ValueError(f"Could not decode file {filepath} with supported encodings.")