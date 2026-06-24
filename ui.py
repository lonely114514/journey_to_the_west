import pygame
import os
from settings import *
from utils import load_font


class DialogBox:
    def __init__(self):
        self.is_visible = False
        self.texts = []
        self.current_text_index = 0
        self.font = None
        self.box_height = DIALOG_HEIGHT
        self.padding = DIALOG_PADDING
        self.dialog_bg = None
        self.name_font = None
        self.on_close = None
        self.load_fonts()

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.font = load_font(font_path, 24)
        self.name_font = load_font(font_path, 28)

    def show(self, texts, speaker="", on_close=None):
        self.texts = texts
        self.current_text_index = 0
        self.is_visible = True
        self.speaker = speaker
        self.on_close = on_close

    def hide(self):
        if self.on_close:
            callback = self.on_close
            self.is_visible = False
            self.texts = []
            self.current_text_index = 0
            self.on_close = None
            callback()
        else:
            self.is_visible = False
            self.texts = []
            self.current_text_index = 0

    def next_text(self):
        if self.current_text_index < len(self.texts) - 1:
            self.current_text_index += 1
            return True
        else:
            self.hide()
            return False

    def handle_input(self, event):
        if not self.is_visible:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                self.next_text()
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.next_text()
                return True
        return False

    def draw(self, surface):
        if not self.is_visible or not self.texts:
            return

        screen_width = surface.get_width()
        screen_height = surface.get_height()

        box_rect = pygame.Rect(0, screen_height - self.box_height, screen_width, self.box_height)

        bg_surface = pygame.Surface((screen_width, self.box_height), pygame.SRCALPHA)
        bg_surface.fill((0, 0, 0, 200))
        surface.blit(bg_surface, box_rect.topleft)

        border_rect = pygame.Rect(box_rect.x + 5, box_rect.y + 5,
                                  box_rect.width - 10, box_rect.height - 10)
        pygame.draw.rect(surface, (200, 200, 200), border_rect, 2)

        if hasattr(self, 'speaker') and self.speaker:
            name_surface = self.name_font.render(self.speaker, True, YELLOW)
            surface.blit(name_surface, (box_rect.x + self.padding, box_rect.y + self.padding))

        current_text = self.texts[self.current_text_index]
        text_x = box_rect.x + self.padding
        text_y = box_rect.y + self.padding + 35
        max_width = screen_width - self.padding * 2

        words = current_text
        lines = []
        current_line = ""
        for char in words:
            test_line = current_line + char
            if self.font.size(test_line)[0] > max_width:
                lines.append(current_line)
                current_line = char
            else:
                current_line = test_line
        if current_line:
            lines.append(current_line)

        for i, line in enumerate(lines):
            text_surface = self.font.render(line, True, WHITE)
            surface.blit(text_surface, (text_x, text_y + i * 30))

        hint_text = "按回车键继续..."
        hint_surface = self.font.render(hint_text, True, GRAY)
        hint_x = screen_width - self.padding - hint_surface.get_width()
        hint_y = box_rect.bottom - self.padding - 20
        surface.blit(hint_surface, (hint_x, hint_y))


class BattleUI:
    def __init__(self):
        self.font = None
        self.small_font = None
        self.load_fonts()

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.font = load_font(font_path, 24)
        self.small_font = load_font(font_path, 18)

    def draw_hp_bar(self, surface, x, y, current_hp, max_hp, width=200, height=20, color=GREEN, bg_color=RED):
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, bg_color, bg_rect)

        hp_width = int((current_hp / max_hp) * width)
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

        self.draw_hp_bar(surface, 50, 30, player.hp, PLAYER_HP, 250, 25, GREEN)
        self.draw_hp_bar(surface, screen_width - 300, 30, enemy.hp, ENEMY_HP, 250, 25, RED)

        player_name = "孙悟空"
        name_surface = self.font.render(player_name, True, WHITE)
        surface.blit(name_surface, (50, 10))

        enemy_name = "敌人"
        name_surface = self.font.render(enemy_name, True, WHITE)
        surface.blit(name_surface, (screen_width - 300, 10))

    def draw_battle_menu(self, surface, selected_index=0):
        screen_width = surface.get_width()
        screen_height = surface.get_height()

        menu_items = ["攻击", "法术", "物品", "逃跑"]
        menu_y = screen_height - 120

        for i, item in enumerate(menu_items):
            color = YELLOW if i == selected_index else WHITE
            text_surface = self.font.render(item, True, color)
            x = screen_width // 4 + (i % 2) * 150
            y = menu_y + (i // 2) * 40
            surface.blit(text_surface, (x, y))

    def draw_battle_text(self, surface, text):
        screen_width = surface.get_width()
        screen_height = surface.get_height()

        text_surface = self.font.render(text, True, WHITE)
        text_x = (screen_width - text_surface.get_width()) // 2
        text_y = 80
        surface.blit(text_surface, (text_x, text_y))


class MenuButton:
    def __init__(self, x, y, text, width=200, height=50):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.is_hovered = False
        self.font = None
        self.load_font()

    def load_font(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.font = load_font(font_path, 28)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.is_hovered:
                return True
        return False

    def draw(self, surface):
        color = (80, 80, 80) if self.is_hovered else (40, 40, 40)
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, YELLOW if self.is_hovered else WHITE, self.rect, 3)

        text_surface = self.font.render(self.text, True, WHITE)
        text_x = self.rect.centerx - text_surface.get_width() // 2
        text_y = self.rect.centery - text_surface.get_height() // 2
        surface.blit(text_surface, (text_x, text_y))


class GameMenu:
    def __init__(self):
        screen_width = SCREEN_WIDTH
        screen_height = SCREEN_HEIGHT

        self.title_font = None
        self.load_fonts()

        btn_x = screen_width // 2 - 100
        btn_y_start = screen_height // 2
        self.start_button = MenuButton(btn_x, btn_y_start, "开始游戏")
        self.continue_button = MenuButton(btn_x, btn_y_start + 70, "继续游戏")
        self.quit_button = MenuButton(btn_x, btn_y_start + 140, "退出游戏")

        self.buttons = [self.start_button, self.continue_button, self.quit_button]
        self.selected_index = 0

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.title_font = load_font(font_path, 64)

    def handle_event(self, event):
        for i, button in enumerate(self.buttons):
            if button.handle_event(event):
                return i
        return -1

    def draw(self, surface):
        surface.fill((0, 0, 0))

        title_text = "西 游 记"
        title_surface = self.title_font.render(title_text, True, YELLOW)
        title_x = surface.get_width() // 2 - title_surface.get_width() // 2
        surface.blit(title_surface, (title_x, 150))

        subtitle_text = "踏上西天取经之路"
        subtitle_font = load_font(os.path.join(FONT_DIR, "newfont.TTF"), 24)
        subtitle_surface = subtitle_font.render(subtitle_text, True, WHITE)
        subtitle_x = surface.get_width() // 2 - subtitle_surface.get_width() // 2
        surface.blit(subtitle_surface, (subtitle_x, 240))

        for button in self.buttons:
            button.draw(surface)


class PauseMenu:
    def __init__(self):
        self.is_visible = False
        self.font = None
        self.load_fonts()

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.font = load_font(font_path, 28)

    def show(self):
        self.is_visible = True

    def hide(self):
        self.is_visible = False

    def draw(self, surface):
        if not self.is_visible:
            return

        screen_width = surface.get_width()
        screen_height = surface.get_height()

        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        menu_items = ["继续游戏", "保存游戏", "返回主菜单", "退出游戏"]
        for i, item in enumerate(menu_items):
            color = YELLOW if i == 0 else WHITE
            text_surface = self.font.render(item, True, color)
            text_x = screen_width // 2 - text_surface.get_width() // 2
            text_y = 200 + i * 60
            surface.blit(text_surface, (text_x, text_y))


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
        self.draw_controls_hint(surface)

    def draw_player_status(self, surface, player):
        x, y = 10, 10
        status_text = player.get_status_text()
        text_surface = self.font.render(status_text, True, WHITE)
        bg = pygame.Surface((text_surface.get_width() + 20, text_surface.get_height() + 10), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 150))
        surface.blit(bg, (x - 5, y - 2))
        surface.blit(text_surface, (x, y))

    def draw_scene_info(self, surface, current_scene):
        scene_names = {
            "village": "长安城外",
            "temple": "雷音寺"
        }
        name = scene_names.get(current_scene, current_scene)
        text_surface = self.font.render(f"当前场景: {name}", True, WHITE)
        x = surface.get_width() - text_surface.get_width() - 10
        bg = pygame.Surface((text_surface.get_width() + 20, text_surface.get_height() + 10), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 150))
        surface.blit(bg, (x - 5, 8))
        surface.blit(text_surface, (x, 10))

    def draw_controls_hint(self, surface):
        hints = ["方向键/WASD: 移动", "E: 交互/战斗", "P: 切换场景", "ESC: 暂停"]
        y = surface.get_height() - 30
        for i, hint in enumerate(hints):
            text_surface = self.small_font.render(hint, True, GRAY)
            x = 10 + i * 180
            surface.blit(text_surface, (x, y))
