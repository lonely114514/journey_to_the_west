import pygame
import os
from config import FONT_DIR, YELLOW, WHITE, GREEN
from utils import load_font


class PauseMenu:
    def __init__(self):
        self.is_visible = False
        self.font = None
        self.selected_index = 0
        self.load_fonts()
        self.hint_text = ""
        self.hint_timer = 0
        self.menu_rects = []

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.font = load_font(font_path, 28)

    def show(self):
        self.is_visible = True
        self.selected_index = 0

    def hide(self):
        self.is_visible = False

    def show_hint(self, text):
        self.hint_text = text
        self.hint_timer = 2.0

    def handle_event(self, event):
        if not self.is_visible:
            return None
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.hide()
                return "resume"
            elif event.key == pygame.K_UP:
                self.selected_index = (self.selected_index - 1) % 4
            elif event.key == pygame.K_DOWN:
                self.selected_index = (self.selected_index + 1) % 4
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.execute_selection()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.menu_rects):
                if rect.collidepoint(event.pos):
                    self.selected_index = i
                    return self.execute_selection()
        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.menu_rects):
                if rect.collidepoint(event.pos):
                    self.selected_index = i
        return None

    def execute_selection(self):
        actions = ["resume", "save", "main_menu", "quit"]
        return actions[self.selected_index]

    def draw(self, surface):
        if not self.is_visible:
            return

        screen_width = surface.get_width()
        screen_height = surface.get_height()

        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        menu_items = ["继续游戏", "保存游戏", "返回主菜单", "退出游戏"]
        self.menu_rects = []
        for i, item in enumerate(menu_items):
            color = YELLOW if i == self.selected_index else WHITE
            text_surface = self.font.render(item, True, color)
            text_x = screen_width // 2 - text_surface.get_width() // 2
            text_y = 200 + i * 60
            surface.blit(text_surface, (text_x, text_y))
            click_rect = pygame.Rect(text_x - 20, text_y - 5, text_surface.get_width() + 40, text_surface.get_height() + 10)
            self.menu_rects.append(click_rect)

        if self.hint_timer > 0:
            hint_surface = self.font.render(self.hint_text, True, GREEN)
            hint_x = screen_width // 2 - hint_surface.get_width() // 2
            hint_y = 460
            surface.blit(hint_surface, (hint_x, hint_y))
