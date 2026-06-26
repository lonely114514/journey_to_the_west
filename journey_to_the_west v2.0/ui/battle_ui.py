import pygame
import os
from config import IMG_DIR, FONT_DIR, SCREEN_WIDTH, SCREEN_HEIGHT, GREEN, RED, WHITE, GRAY, PLAYER_HP, ENEMY_HP
from utils import load_font


class BattleUI:
    def __init__(self):
        self.font = None
        self.small_font = None
        self.battle_bg = None
        self.appear_frames = []
        self.disappear_frames = []
        self.active_effects = []
        self.load_fonts()
        self.load_bg()
        self.load_effects()

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.font = load_font(font_path, 24)
        self.small_font = load_font(font_path, 18)

    def load_bg(self):
        bg_path = os.path.join(IMG_DIR, "郊外.jpg")
        if os.path.exists(bg_path):
            self.battle_bg = pygame.image.load(bg_path).convert()
            self.battle_bg = pygame.transform.scale(self.battle_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def load_effect_frames(self, directory):
        frames = []
        if not os.path.exists(directory):
            return frames
        files = sorted(os.listdir(directory))
        for filename in files:
            if filename.endswith('.tga'):
                filepath = os.path.join(directory, filename)
                try:
                    image = pygame.image.load(filepath).convert_alpha()
                    r, g, b, a = image.get_at((0, 0))
                    if a == 255:
                        image.set_colorkey((r, g, b))
                    image = pygame.transform.scale(image, (128, 128))
                    frames.append(image)
                except pygame.error:
                    pass
        return frames

    def load_effects(self):
        appear_dir = os.path.join(IMG_DIR, "magic", "appear")
        disappear_dir = os.path.join(IMG_DIR, "magic", "disappear")
        self.appear_frames = self.load_effect_frames(appear_dir)
        self.disappear_frames = self.load_effect_frames(disappear_dir)

    def play_effect(self, effect_type, target):
        frames = None
        if effect_type == "appear" and self.appear_frames:
            frames = self.appear_frames
        elif effect_type == "disappear" and self.disappear_frames:
            frames = self.disappear_frames
        if frames:
            self.active_effects.append({
                "frames": frames,
                "target": target,
                "frame": 0,
                "timer": 0
            })

    def update_effect(self, dt):
        effect_speed = 0.05
        finished = []
        for effect in self.active_effects:
            effect["timer"] += dt
            if effect["timer"] >= effect_speed:
                effect["timer"] = 0
                effect["frame"] += 1
                if effect["frame"] >= len(effect["frames"]):
                    finished.append(effect)
        for e in finished:
            self.active_effects.remove(e)

    def draw_hp_bar(self, surface, x, y, current_hp, max_hp, width=200, height=20, color=GREEN, bg_color=RED):
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, bg_color, bg_rect)

        hp_width = int((current_hp / max_hp) * width) if max_hp > 0 else 0
        hp_rect = pygame.Rect(x, y, hp_width, height)
        pygame.draw.rect(surface, color, hp_rect)

        border_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, WHITE, border_rect, 2)

        hp_text = f"{current_hp}/{max_hp}"
        text_surface = self.small_font.render(hp_text, True, WHITE)
        text_x = x + (width - text_surface.get_width()) // 2
        text_y = y + (height - text_surface.get_height()) // 2
        surface.blit(text_surface, (text_x, text_y))

    def draw_battle_scene(self, surface, player, enemy):
        screen_width = surface.get_width()
        screen_height = surface.get_height()

        if self.battle_bg:
            surface.blit(self.battle_bg, (0, 0))
            overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 80))
            surface.blit(overlay, (0, 0))
        else:
            bg = pygame.Surface((screen_width, screen_height))
            bg.fill((20, 30, 50))
            surface.blit(bg, (0, 0))

        player_x = screen_width // 4
        player_y = screen_height // 2
        if player.image:
            player_img = pygame.transform.scale(player.image, (128, 128))
            surface.blit(player_img, (player_x - 64, player_y - 64))

        enemy_x = screen_width * 3 // 4
        enemy_y = screen_height // 2
        if hasattr(enemy, 'image') and enemy.image:
            enemy_img = pygame.transform.scale(enemy.image, (128, 128))
            surface.blit(enemy_img, (enemy_x - 64, enemy_y - 64))

        self.draw_hp_bar(surface, 50, 30, player.hp, getattr(player, 'max_hp', PLAYER_HP), 250, 25, GREEN)
        self.draw_hp_bar(surface, screen_width - 300, 30, enemy.hp, getattr(enemy, 'max_hp', ENEMY_HP), 250, 25, RED, GRAY)

        player_name = "孙悟空"
        name_surface = self.font.render(player_name, True, WHITE)
        surface.blit(name_surface, (50, 10))

        enemy_name = "敌人"
        name_surface = self.font.render(enemy_name, True, WHITE)
        surface.blit(name_surface, (screen_width - 300, 10))

        for effect in self.active_effects:
            frame = effect["frames"][effect["frame"] % len(effect["frames"])]
            if effect["target"] == "player":
                effect_x = player_x - 64
                effect_y = player_y - 64
            else:
                effect_x = enemy_x - 64
                effect_y = enemy_y - 64
            surface.blit(frame, (effect_x, effect_y))

    def draw_battle_menu(self, surface, selected_index=0):
        screen_width = surface.get_width()
        screen_height = surface.get_height()

        menu_items = ["攻击", "法术", "物品", "逃跑"]
        menu_y = screen_height - 120

        for i, item in enumerate(menu_items):
            color = (255, 255, 0) if i == selected_index else (255, 255, 255)
            text_surface = self.font.render(item, True, color)
            x = screen_width // 4 + (i % 2) * 150
            y = menu_y + (i // 2) * 40
            surface.blit(text_surface, (x, y))

    def draw_battle_text(self, surface, text):
        screen_width = surface.get_width()

        text_surface = self.font.render(text, True, WHITE)
        text_x = (screen_width - text_surface.get_width()) // 2
        text_y = 80
        surface.blit(text_surface, (text_x, text_y))
