import json
import os
from datetime import datetime


SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saves")


class SaveSystem:
    def __init__(self):
        os.makedirs(SAVE_DIR, exist_ok=True)

    def _slot_path(self, slot):
        return os.path.join(SAVE_DIR, f"slot_{slot}.json")

    def _hall_path(self):
        return os.path.join(SAVE_DIR, "hall_of_fame.json")

    def has_save(self, slot):
        return os.path.exists(self._slot_path(slot))

    def has_any_save(self):
        return any(self.has_save(i) for i in range(1, 4))

    def get_slot_info(self, slot):
        path = self._slot_path(slot)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return {
                "character_type": data.get("character_type", "?"),
                "difficulty": data.get("difficulty_key", "?"),
                "level": data.get("level", 0),
                "wave": data.get("wave", 0),
                "total_time": data.get("total_time", 0),
                "kills": data.get("kills", 0),
                "date": data.get("date", ""),
            }
        except (json.JSONDecodeError, IOError):
            return None

    def save_game(self, slot, game_state):
        game_state["date"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        path = self._slot_path(slot)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(game_state, f, ensure_ascii=False, indent=2)
        return True

    def load_game(self, slot):
        path = self._slot_path(slot)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None

    def delete_save(self, slot):
        path = self._slot_path(slot)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False

    def record_run(self, run_data):
        hall = self.get_hall_of_fame()
        run_data["date"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        hall.append(run_data)
        hall.sort(key=lambda x: (-x.get("wave", 0), -x.get("kills", 0)))
        hall = hall[:20]
        with open(self._hall_path(), "w", encoding="utf-8") as f:
            json.dump(hall, f, ensure_ascii=False, indent=2)

    def get_hall_of_fame(self):
        path = self._hall_path()
        if not os.path.exists(path):
            return []
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
