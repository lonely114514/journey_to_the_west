import pygame
import os
from config import FONT_DIR, SCREEN_WIDTH, SCREEN_HEIGHT, YELLOW, WHITE, GREEN
from utils import load_font
from ui.button import MenuButton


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
        self.hint_text = ""
        self.hint_timer = 0

    def load_fonts(self):
        font_path = os.path.join(FONT_DIR, "newfont.TTF")
        self.title_font = load_font(font_path, 64)

    def show_no_save_hint(self):
        self.hint_text = "没有找到存档！"
        self.hint_timer = 2.0

    def show_save_hint(self):
        self.hint_text = "存档成功！"
        self.hint_timer = 2.0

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

        if self.hint_timer > 0:
            hint_font = load_font(os.path.join(FONT_DIR, "newfont.TTF"), 24)
            hint_surface = hint_font.render(self.hint_text, True, GREEN)
            hint_x = surface.get_width() // 2 - hint_surface.get_width() // 2
            hint_y = surface.get_height() - 80
            surface.blit(hint_surface, (hint_x, hint_y))
