import pygame


def draw_text(surface, text, x, y, font, color=(255, 255, 255)):
    text_surface = font.render(text, True, color)
    surface.blit(text_surface, (x, y))


def draw_text_with_shadow(surface, text, x, y, font, color=(255, 255, 255), shadow_color=(0, 0, 0)):
    shadow_surface = font.render(text, True, shadow_color)
    surface.blit(shadow_surface, (x + 2, y + 2))
    text_surface = font.render(text, True, color)
    surface.blit(text_surface, (x, y))


def create_solid_color_image(width, height, color):
    image = pygame.Surface((width, height))
    image.fill(color)
    return image


def create_transparent_image(width, height):
    image = pygame.Surface((width, height), pygame.SRCALPHA)
    return image
