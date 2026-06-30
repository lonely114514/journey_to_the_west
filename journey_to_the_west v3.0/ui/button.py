import pygame
import os
from config import FONT_DIR, YELLOW, WHITE
from utils import load_font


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
