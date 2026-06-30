import pygame
import json
import os
from config import SAVE_FILE


class SaveManager:
    def __init__(self):
        self.save_path = SAVE_FILE

    def save_game(self, scene_manager):
        player = scene_manager.current_scene.player if scene_manager.current_scene else None
        if not player:
            return False
        data = {
            "scene": scene_manager.current_scene_name,
            "hp": player.hp,
            "max_hp": player.max_hp,
            "mp": player.mp,
            "max_mp": player.max_mp,
            "attack": player.attack,
            "level": player.level,
            "exp": player.exp,
            "position": [player.position.x, player.position.y],
            "gold": player.gold,
            "hp_potion": player.hp_potion,
            "mp_potion": player.mp_potion
        }
        try:
            with open(self.save_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存游戏失败: {e}")
            return False

    def load_game(self, scene_manager):
        if not os.path.exists(self.save_path):
            return None
        try:
            with open(self.save_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data
        except Exception as e:
            print(f"读取存档失败: {e}")
            return None

    def has_save(self):
        return os.path.exists(self.save_path)

    def apply_save_data(self, scene_manager, data):
        scene_name = data.get("scene", "village")
        scene_manager.change_scene(scene_name)
        player = scene_manager.current_scene.player if scene_manager.current_scene else None
        if player:
            player.max_hp = data.get("max_hp", player.max_hp)
            player.max_mp = data.get("max_mp", player.max_mp)
            player.hp = data.get("hp", player.max_hp)
            player.mp = data.get("mp", player.max_mp)
            player.attack = data.get("attack", player.attack)
            player.level = data.get("level", 1)
            player.exp = data.get("exp", 0)
            player.gold = data.get("gold", 0)
            player.hp_potion = data.get("hp_potion", 0)
            player.mp_potion = data.get("mp_potion", 0)
            pos = data.get("position", None)
            if pos:
                player.position = pygame.math.Vector2(pos[0], pos[1])
                player.rect.center = player.position
                player.hit_rect.center = player.position
