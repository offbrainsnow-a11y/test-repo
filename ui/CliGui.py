from core.Connector import Connector, SyncNotFoundError
from core.Saver import Saver


class CliGui:
    def __init__(self, connector: Connector, saver: Saver):
        self.connector = connector
        self.saver = saver
        self.processed_scenes = []

    def run(self):
        print("Starting Processing...")

        while not self.connector.is_finished():
            try:
                # Основний крок
                result = self.connector.process_next()

                if result:
                    self.processed_scenes.append(result)
                    scen_ptr, sub_ptr = self.connector.get_progress()
                    print(f"✅ Synced Scene {result.scenario_block_id}. Next Sub: {sub_ptr}")

                    # Автозбереження
                    self.saver.save(scen_ptr, sub_ptr, self.processed_scenes)

            except SyncNotFoundError:
                self._handle_manual_intervention()
            except KeyboardInterrupt:
                print("\nPaused by user.")
                break

        print("Done.")

    def _handle_manual_intervention(self):
        print("\n⚠️ SYNC ERROR! AI cannot match current scene.")
        print(f"Current Scenario Index: {self.connector.current_scenario_pointer}")
        print(f"Current Subtitle Index: {self.connector.current_subtitles_pointer}")

        choice = input("Enter new Subtitle ID to force sync (or 'q' to quit): ")
        if choice.lower() == 'q':
            exit()

        try:
            new_sub_idx = int(choice)
            # Примусово оновлюємо поінтер сабів, але сцену лишаємо ту саму
            scen_ptr, _ = self.connector.get_progress()
            self.connector.set_pointers(scen_ptr, new_sub_idx)
            print("Pointer updated. Retrying...")
        except ValueError:
            print("Invalid input.")