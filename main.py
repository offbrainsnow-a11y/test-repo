import os
from typing import List
import sys  # Додаємо sys для коректного виходу

# ІМПОРТИ З МОДУЛІВ СИСТЕМИ
# -----------------------------------------------
# 1. Моделі (Dataclasses)
from models.Dataclasses import SubtitleItem, ScenarioBlock, MergedScene

# 2. Парсери
from parsers.SubtitleParser import SubtitleParser
from parsers.ScenarioParser import ScenarioParser

# 3. Сервіси AI
from ai_services.ConnectorAi import ConnectorAi
from ai_services.SceneSplitterAi import SceneSplitterAi
from ai_services.SceneTransformerAi import SceneTransformerAi

# 4. Основна Логіка
from core.Connector import Connector
from core.Saver import Saver

# 5. Інтерфейс
from ui.CliGui import CliGui

# --- КОНСТАНТИ ---
# Встановіть свій ключ API та файл збереження
API_KEY = os.getenv("OPENAI_API_KEY", "YOUR_DUMMY_API_KEY")
SAVE_FILE = "savepoint.json"


# -----------------------------------------------

def run_preprocessing(api_key: str, raw_scenario: str) -> List[ScenarioBlock]:
    """
    Виконує кроки 1-3: Розбиття сирого сценарію на структуровані блоки за допомогою AI.
    """
    print("\n--- 1. PREPROCESSING STAGE (AI SPLITTING & STRUCTURING) ---")

    # 1. Розбиття на сирі сцени
    splitter = SceneSplitterAi(api_key=api_key)
    raw_scenes: List[str] = splitter.split(raw_scenario)

    print(f"   [Splitter] Scenario successfully split into {len(raw_scenes)} raw scenes.")

    # 2. Перетворення сирих сцен на структуровані блоки
    transformer = SceneTransformerAi(api_key=api_key)
    scenario_blocks: List[ScenarioBlock] = []

    for i, raw_text in enumerate(raw_scenes):
        print(f"   [Transformer] Processing scene {i + 1}/{len(raw_scenes)}...")
        try:
            # Тут ScenarioConvertorAi перетворює текст сцени у ScenarioBlock (персонажі, фрази тощо)
            block = transformer.transform(block_id=i, raw_text=raw_text)
            scenario_blocks.append(block)
        except Exception as e:
            print(f"   [ERROR] Failed to transform scene {i}: {e}. Skipping.")
            # Тут можна додати блок з помилковими даними, щоб не ламався потік

    print(f"   [Preprocessing] Finished. {len(scenario_blocks)} structured blocks ready.")
    return scenario_blocks


def main():
    """
    Головна функція програми: ініціалізація, завантаження, запуск.
    """
    print("🎬 Starting Subtitle-Scenario Sync Project...")

    # --- ІНТЕРАКТИВНИЙ ВВІД ШЛЯХІВ ДО ФАЙЛІВ ---
    print("\n--- ВВЕДЕННЯ ШЛЯХІВ ДО ФАЙЛІВ ---")

    # Використовуємо input() для отримання шляхів від користувача
    subtitles_file = input("Введіть шлях до файлу субтитрів (.srt, .vtt) [Приклад: materials/subs.srt]: ").strip()
    scenario_file = input("Введіть шлях до файлу сценарію (.txt, .docx) [Приклад: materials/script.txt]: ").strip()

    if not subtitles_file or not scenario_file:
        print("\nFATAL ERROR: Не вказано обидва шляхи до файлів. Завершення роботи.")
        sys.exit(1)

    print("-" * 35)

    # --- 1. DATA LOADING ---
    try:
        # Парсинг субтитрів
        subs_parser = SubtitleParser()
        subtitles: List[SubtitleItem] = subs_parser.parse(subtitles_file)  # Використовуємо змінну

        # Парсинг сценарію (сирий текст)
        scenario_parser = ScenarioParser()
        raw_scenario: str = scenario_parser.read(scenario_file)  # Використовуємо змінну

    except (FileNotFoundError, ValueError, ImportError) as e:
        print(f"\nFATAL ERROR during data loading: {e}")
        print("Перевірте, чи правильно вказано шляхи та чи існують файли.")
        return

    # --- 2. PREPROCESSING & AI SETUP ---
    # Перетворюємо сирий текст на структуровані блоки, готові до конектору
    scenario_blocks = run_preprocessing(API_KEY, raw_scenario)

    # --- 3. CORE SERVICE INITIALIZATION ---
    connector_ai = ConnectorAi(api_key=API_KEY)
    connector = Connector(scenario=scenario_blocks, subtitles=subtitles, ai=connector_ai)
    saver = Saver(filepath=SAVE_FILE)

    # --- 4. STATE RESTORATION ---
    saved_data = saver.load()
    if saved_data:
        print(f"\n✅ Found saved state. Resuming from Scenario Index {saved_data['scenario_pointer']} "
              f"and Subtitle Index {saved_data['subtitles_pointer']}.")

        # Відновлюємо поінтери
        connector.set_pointers(
            scen_idx=saved_data['scenario_pointer'],
            sub_idx=saved_data['subtitles_pointer']
        )
    else:
        print("\n⏳ Starting synchronization from the beginning (Index 0).")

    # --- 5. RUN APPLICATION ---
    app = CliGui(connector, saver)
    app.run()


if __name__ == "__main__":
    main()