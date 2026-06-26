import pygame
import os
from config import IMG_DIR, FONT_DIR, DIALOG_HEIGHT, DIALOG_PADDING, YELLOW, WHITE, GRAY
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
        self.choices = None
        self.selected_choice = 0
        self.on_choice = None
        self.speaker = ""
        self.load_fonts()
        self.load_bg()

    def load_bg(self):
        bg_path = os.path.join(IMG_DIR, "dialog", "dialog.png")
        if os.path.exists(bg_path):
            self.dialog_bg = pygame.image.load(bg_path).convert_alpha()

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
        self.choices = None
        self.selected_choice = 0
        self.on_choice = None

    def show_choice(self, texts, speaker, choices, on_choice):
        self.texts = texts
        self.current_text_index = 0
        self.is_visible = True
        self.speaker = speaker
        self.on_close = None
        self.choices = choices
        self.selected_choice = 0
        self.on_choice = on_choice

    def hide(self):
        if self.on_close:
            callback = self.on_close
            self.is_visible = False
            self.texts = []
            self.current_text_index = 0
            self.on_close = None
            self.choices = None
            self.on_choice = None
            callback()
        else:
            self.is_visible = False
            self.texts = []
            self.current_text_index = 0
            self.choices = None
            self.on_choice = None

    def confirm_choice(self):
        if self.on_choice and self.choices:
            choice_index = self.selected_choice
            callback = self.on_choice
            self.is_visible = False
            self.texts = []
            self.current_text_index = 0
            self.choices = None
            self.on_choice = None
            callback(choice_index)

    def next_text(self):
        if self.current_text_index < len(self.texts) - 1:
            self.current_text_index += 1
            return True
        else:
            if self.choices:
                return False
            self.hide()
            return False

    def handle_input(self, event):
        if not self.is_visible:
            return False

        if self.choices and self.current_text_index >= len(self.texts) - 1:
            return self._handle_choice_input(event)

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                self.next_text()
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.next_text()
                return True
        return False

    def _handle_choice_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_choice = (self.selected_choice - 1) % len(self.choices)
                return True
            elif event.key == pygame.K_DOWN:
                self.selected_choice = (self.selected_choice + 1) % len(self.choices)
                return True
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.confirm_choice()
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_x, mouse_y = event.pos
            screen_w = pygame.display.get_surface().get_width()
            choice_start_y = 420
            for i in range(len(self.choices)):
                rect = pygame.Rect(screen_w // 2 - 100, choice_start_y + i * 35, 200, 30)
                if rect.collidepoint(mouse_x, mouse_y):
                    self.selected_choice = i
                    self.confirm_choice()
                    return True
        elif event.type == pygame.MOUSEMOTION:
            mouse_x, mouse_y = event.pos
            screen_w = pygame.display.get_surface().get_width()
            choice_start_y = 420
            for i in range(len(self.choices)):
                rect = pygame.Rect(screen_w // 2 - 100, choice_start_y + i * 35, 200, 30)
                if rect.collidepoint(mouse_x, mouse_y):
                    self.selected_choice = i
        return False

    def draw(self, surface):
        if not self.is_visible or not self.texts:
            return

        screen_width = surface.get_width()
        screen_height = surface.get_height()

        box_rect = pygame.Rect(0, screen_height - self.box_height, screen_width, self.box_height)

        if self.dialog_bg:
            bg_scaled = pygame.transform.scale(self.dialog_bg, (screen_width, self.box_height))
            surface.blit(bg_scaled, box_rect.topleft)
        else:
            bg_surface = pygame.Surface((screen_width, self.box_height), pygame.SRCALPHA)
            bg_surface.fill((0, 0, 0, 200))
            surface.blit(bg_surface, box_rect.topleft)

        border_rect = pygame.Rect(box_rect.x + 5, box_rect.y + 5,
                                  box_rect.width - 10, box_rect.height - 10)
        pygame.draw.rect(surface, (200, 200, 200), border_rect, 2)

        if self.speaker:
            name_surface = self.name_font.render(self.speaker, True, YELLOW)
            surface.blit(name_surface, (box_rect.x + self.padding, box_rect.y + self.padding))

        current_text = self.texts[self.current_text_index]
        text_x = box_rect.x + self.padding
        text_y = box_rect.y + self.padding + 35
        max_width = screen_width - self.padding * 2

        lines = self._wrap_text(current_text, max_width)

        for i, line in enumerate(lines):
            text_surface = self.font.render(line, True, WHITE)
            surface.blit(text_surface, (text_x, text_y + i * 30))

        hint_text = "按回车键继续..."
        hint_surface = self.font.render(hint_text, True, GRAY)
        hint_x = screen_width - self.padding - hint_surface.get_width()
        hint_y = box_rect.bottom - self.padding - 20
        surface.blit(hint_surface, (hint_x, hint_y))

        if self.choices and self.current_text_index >= len(self.texts) - 1:
            self._draw_choices(surface, screen_width)

    def _wrap_text(self, text, max_width):
        lines = []
        current_line = ""
        for char in text:
            test_line = current_line + char
            if self.font.size(test_line)[0] > max_width:
                lines.append(current_line)
                current_line = char
            else:
                current_line = test_line
        if current_line:
            lines.append(current_line)
        return lines

    def _draw_choices(self, surface, screen_width):
        choice_start_y = 420
        for i, choice in enumerate(self.choices):
            color = YELLOW if i == self.selected_choice else WHITE
            choice_surface = self.font.render(choice, True, color)
            cx = screen_width // 2 - choice_surface.get_width() // 2
            cy = choice_start_y + i * 35
            surface.blit(choice_surface, (cx, cy))
            if i == self.selected_choice:
                arrow = self.font.render(">", True, YELLOW)
                surface.blit(arrow, (cx - 25, cy))
