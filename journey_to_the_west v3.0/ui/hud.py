import pygame
import os
from config import FONT_DIR, GRAY
from utils import load_font


class HUD:
    def __init__(self):
        self.font = None
        self.small_font = None
        self.load_fonts()

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.font = load_font(font_path, 20)
        self.small_font = load_font(font_path, 16)

    def draw(self, surface, player, current_scene=""):
        self.draw_player_status(surface, player)
        self.draw_scene_info(surface, current_scene)
        self.draw_controls_hint(surface, current_scene)

    def draw_player_status(self, surface, player):
        x, y = 10, 10
        status_text = player.get_status_text()
        text_surface = self.font.render(status_text, True, (255, 255, 255))
        bg = pygame.Surface((text_surface.get_width() + 20, text_surface.get_height() + 10), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 150))
        surface.blit(bg, (x - 5, y - 2))
        surface.blit(text_surface, (x, y))
        
        item_text = f"金币:{player.gold} 回血丹:{player.hp_potion} 回蓝丹:{player.mp_potion}"
        item_surface = self.font.render(item_text, True, (255, 215, 0))
        item_bg = pygame.Surface((item_surface.get_width() + 20, item_surface.get_height() + 10), pygame.SRCALPHA)
        item_bg.fill((0, 0, 0, 150))
        surface.blit(item_bg, (x - 5, y + 28))
        surface.blit(item_surface, (x, y + 30))

    def draw_scene_info(self, surface, current_scene):
        scene_names = {
            "village": "长安城外",
            "temple": "雷音寺"
        }
        name = scene_names.get(current_scene, current_scene)
        text_surface = self.font.render(f"当前场景: {name}", True, (255, 255, 255))
        x = surface.get_width() - text_surface.get_width() - 10
        bg = pygame.Surface((text_surface.get_width() + 20, text_surface.get_height() + 10), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 150))
        surface.blit(bg, (x - 5, 8))
        surface.blit(text_surface, (x, 10))

    def draw_controls_hint(self, surface, current_scene=""):
        if current_scene == "village":
            hints = ["方向键/WASD: 移动", "E: 交互", "P: 切换场景", "ESC: 暂停"]
        elif current_scene == "temple":
            hints = ["方向键/WASD: 移动", "E: 交互", "P: 切换场景", "ESC: 暂停", "接近敌人自动战斗"]
        else:
            hints = ["方向键/WASD: 移动", "E: 交互", "P: 切换场景", "ESC: 暂停"]
        
        y = surface.get_height() - 30
        for i, hint in enumerate(hints):
            text_surface = self.small_font.render(hint, True, GRAY)
            x = 10 + i * 130
            surface.blit(text_surface, (x, y))
