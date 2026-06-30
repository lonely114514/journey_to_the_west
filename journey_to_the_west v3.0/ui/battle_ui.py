import pygame
import os
from config import IMG_DIR, FONT_DIR, SCREEN_WIDTH, SCREEN_HEIGHT, GREEN, RED, WHITE, GRAY, PLAYER_HP, ENEMY_HP
from utils import load_font


class BattleUI:
    def __init__(self):
        self.font = None
        self.small_font = None
        self.battle_bg = None
        self.death_bg = None
        self.appear_frames = []
        self.disappear_frames = []
        self.active_effects = []
        self.load_fonts()
        self.load_bg()
        self.load_death_bg()
        self.load_effects()

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.font = load_font(font_path, 24)
        self.small_font = load_font(font_path, 18)

    def load_bg(self):
        bg_path = os.path.join(IMG_DIR, "战斗场景.jpg")
        if os.path.exists(bg_path):
            self.battle_bg = pygame.image.load(bg_path).convert()
            self.battle_bg = pygame.transform.scale(self.battle_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def load_death_bg(self):
        bg_path = os.path.join(IMG_DIR, "fail.jpg")
        if os.path.exists(bg_path):
            self.death_bg = pygame.image.load(bg_path).convert()
            self.death_bg = pygame.transform.scale(self.death_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))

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
        effect_speed = 0.02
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
        
    def draw_realtime_battle(self, surface, player, enemy, player_pos, enemy_pos, attack_cooldown, skill_cooldown, skill_cooldown_max):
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
            
        battle_area = pygame.Rect(50, 50, screen_width - 100, screen_height - 100)
        pygame.draw.rect(surface, (100, 100, 100), battle_area, 2)
        
        player_x, player_y = int(player_pos.x), int(player_pos.y)
        if player.image:
            player_img = pygame.transform.scale(player.image, (64, 64))
            surface.blit(player_img, (player_x - 32, player_y - 32))
            
        enemy_x, enemy_y = int(enemy_pos.x), int(enemy_pos.y)
        if hasattr(enemy, 'image') and enemy.image:
            enemy_img = pygame.transform.scale(enemy.image, (64, 64))
            surface.blit(enemy_img, (enemy_x - 32, enemy_y - 32))
            
        self.draw_hp_bar(surface, 50, 20, player.hp, getattr(player, 'max_hp', PLAYER_HP), 200, 20, GREEN)
        self.draw_hp_bar(surface, screen_width - 250, 20, enemy.hp, getattr(enemy, 'max_hp', ENEMY_HP), 200, 20, RED, GRAY)
        
        mp_width = 150
        mp_height = 15
        mp_x = 50
        mp_y = 50
        mp_bg_rect = pygame.Rect(mp_x, mp_y, mp_width, mp_height)
        pygame.draw.rect(surface, (50, 50, 50), mp_bg_rect)
        
        current_mp = getattr(player, 'mp', 0)
        max_mp = getattr(player, 'max_mp', 50)
        mp_fill_width = int((current_mp / max_mp) * mp_width) if max_mp > 0 else 0
        mp_rect = pygame.Rect(mp_x, mp_y, mp_fill_width, mp_height)
        pygame.draw.rect(surface, (100, 100, 255), mp_rect)
        
        pygame.draw.rect(surface, WHITE, mp_bg_rect, 1)
        
        player_name = "孙悟空"
        name_surface = self.font.render(player_name, True, WHITE)
        surface.blit(name_surface, (50, 75))
        
        enemy_name = getattr(enemy, 'name', '敌人')
        name_surface = self.font.render(enemy_name, True, WHITE)
        surface.blit(name_surface, (screen_width - 250, 75))
        
        if skill_cooldown > 0:
            skill_text = f"技能冷却: {skill_cooldown:.1f}s"
            skill_surface = self.small_font.render(skill_text, True, (255, 200, 0))
            surface.blit(skill_surface, (50, 100))
        else:
            skill_text = "技能就绪 (K键)"
            skill_surface = self.small_font.render(skill_text, True, (0, 255, 0))
            surface.blit(skill_surface, (50, 100))
            
        if attack_cooldown > 0:
            attack_text = f"攻击冷却: {attack_cooldown:.1f}s"
            attack_surface = self.small_font.render(attack_text, True, (255, 200, 0))
            surface.blit(attack_surface, (50, 125))
        else:
            attack_text = "攻击就绪 (J键)"
            attack_surface = self.small_font.render(attack_text, True, (0, 255, 0))
            surface.blit(attack_surface, (50, 125))
            
        controls = [
            "WASD/方向键: 移动",
            "J键: 攻击",
            "K键: 法术",
            "R键: 回血丹",
            "Q键: 回蓝丹",
            "ESC: 逃跑"
        ]
        
        for i, control in enumerate(controls):
            control_surface = self.small_font.render(control, True, (200, 200, 200))
            surface.blit(control_surface, (screen_width - 200, screen_height - 120 + i * 20))
            
        self.update_effect(0.016)
        for effect in self.active_effects:
            frame = effect["frames"][effect["frame"] % len(effect["frames"])]
            if effect["target"] == "player":
                effect_x = player_x - 64
                effect_y = player_y - 64
            else:
                effect_x = enemy_x - 64
                effect_y = enemy_y - 64
            surface.blit(frame, (effect_x, effect_y))

    def draw_death_screen(self, surface, timer, duration):
        screen_width = surface.get_width()
        screen_height = surface.get_height()
        
        if self.death_bg:
            surface.blit(self.death_bg, (0, 0))
            overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            surface.blit(overlay, (0, 0))
        else:
            bg = pygame.Surface((screen_width, screen_height))
            bg.fill((20, 0, 0))
            bg.set_alpha(200)
            surface.blit(bg, (0, 0))
        
        progress = timer / duration
        
        game_over_text = "战斗失败"
        game_over_surface = self.font.render(game_over_text, True, (200, 0, 0))
        game_over_x = (screen_width - game_over_surface.get_width()) // 2
        game_over_y = screen_height // 2 - 60
        surface.blit(game_over_surface, (game_over_x, game_over_y))
        
        death_text = "你被击败了！"
        death_surface = self.font.render(death_text, True, (255, 100, 100))
        death_x = (screen_width - death_surface.get_width()) // 2
        death_y = screen_height // 2
        surface.blit(death_surface, (death_x, death_y))
        
        remaining = max(0, duration - timer)
        hint_text = f"即将返回村庄... {remaining:.1f}s"
        hint_surface = self.small_font.render(hint_text, True, (150, 150, 150))
        hint_x = (screen_width - hint_surface.get_width()) // 2
        hint_y = screen_height // 2 + 60
        surface.blit(hint_surface, (hint_x, hint_y))
        
        bar_width = 200
        bar_height = 8
        bar_x = (screen_width - bar_width) // 2
        bar_y = screen_height // 2 + 100
        pygame.draw.rect(surface, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        fill_width = int(progress * bar_width)
        pygame.draw.rect(surface, (200, 0, 0), (bar_x, bar_y, fill_width, bar_height))
