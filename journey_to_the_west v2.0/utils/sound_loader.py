import pygame


def load_sound(filename):
    try:
        sound = pygame.mixer.Sound(filename)
        return sound
    except pygame.error as e:
        print(f"无法加载音效: {filename}")
        print(e)
        return None
