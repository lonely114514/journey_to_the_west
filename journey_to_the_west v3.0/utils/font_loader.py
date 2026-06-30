import pygame


def load_font(filename, size):
    try:
        font = pygame.font.Font(filename, size)
        return font
    except pygame.error as e:
        print(f"无法加载字体: {filename}")
        print(e)
        return pygame.font.Font(None, size)
